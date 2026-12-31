// SPDX-License-Identifier: Apache-2.0
// Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
/* Zero-dependency PKZIP 2.0 (Store method 0 + IEEE 802.3 CRC-32 + UTF-8 flag) writer.
 * Runs 100% client-side in any modern browser (file:// or HTTP) with zero external libraries.
 */
(function (global) {
  "use strict";

  const CRC_TABLE = new Uint32Array(256);
  for (let i = 0; i < 256; i++) {
    let c = i;
    for (let k = 0; k < 8; k++) {
      c = (c & 1) ? (0xedb88320 ^ (c >>> 1)) : (c >>> 1);
    }
    CRC_TABLE[i] = c >>> 0;
  }

  function crc32(bytes) {
    let crc = 0xffffffff;
    for (let i = 0; i < bytes.length; i++) {
      crc = CRC_TABLE[(crc ^ bytes[i]) & 0xff] ^ (crc >>> 8);
    }
    return (crc ^ 0xffffffff) >>> 0;
  }

  function getDosDateTime(date) {
    const d = date || new Date();
    const year = Math.max(1980, Math.min(2107, d.getFullYear()));
    const month = d.getMonth() + 1;
    const day = d.getDate();
    const hours = d.getHours();
    const minutes = d.getMinutes();
    const seconds = Math.floor(d.getSeconds() / 2);
    const dosTime = ((hours & 0x1f) << 11) | ((minutes & 0x3f) << 5) | (seconds & 0x1f);
    const dosDate = (((year - 1980) & 0x7f) << 9) | ((month & 0x0f) << 5) | (day & 0x1f);
    return { dosTime, dosDate };
  }

  function toUint8Array(data) {
    if (data instanceof Uint8Array) return data;
    if (typeof data === "string") return new TextEncoder().encode(data);
    throw new TypeError("ZIP entry data must be a string or Uint8Array.");
  }

  /**
   * Build a standard ZIP archive Uint8Array from an array of { name, data } entries.
   * @param {Array<{name: string, data: string|Uint8Array}>} entries
   * @param {Date} [timestamp]
   * @returns {Uint8Array}
   */
  function createZipUint8Array(entries, timestamp) {
    const encoder = new TextEncoder();
    const { dosTime, dosDate } = getDosDateTime(timestamp);
    const prepared = [];
    let localTotal = 0;
    let centralTotal = 0;

    for (const entry of entries) {
      const nameBytes = encoder.encode(String(entry.name));
      const dataBytes = toUint8Array(entry.data);
      const crc = crc32(dataBytes);
      const offset = localTotal;
      prepared.push({ nameBytes, dataBytes, crc, offset });
      localTotal += 30 + nameBytes.length + dataBytes.length;
      centralTotal += 46 + nameBytes.length;
    }

    const totalSize = localTotal + centralTotal + 22;
    const out = new Uint8Array(totalSize);
    const view = new DataView(out.buffer);
    let pos = 0;

    // 1. Local file headers + file data
    for (const item of prepared) {
      view.setUint32(pos, 0x04034b50, true);      // Local file header signature
      view.setUint16(pos + 4, 20, true);          // Version needed to extract (2.0)
      view.setUint16(pos + 6, 0x0800, true);      // General purpose flag: UTF-8
      view.setUint16(pos + 8, 0, true);           // Compression method: 0 (store)
      view.setUint16(pos + 10, dosTime, true);    // Last mod file time
      view.setUint16(pos + 12, dosDate, true);    // Last mod file date
      view.setUint32(pos + 14, item.crc, true);   // CRC-32
      view.setUint32(pos + 18, item.dataBytes.length, true); // Compressed size
      view.setUint32(pos + 22, item.dataBytes.length, true); // Uncompressed size
      view.setUint16(pos + 26, item.nameBytes.length, true); // File name length
      view.setUint16(pos + 28, 0, true);          // Extra field length
      pos += 30;
      out.set(item.nameBytes, pos);
      pos += item.nameBytes.length;
      out.set(item.dataBytes, pos);
      pos += item.dataBytes.length;
    }

    // 2. Central directory headers
    const centralOffset = pos;
    for (const item of prepared) {
      view.setUint32(pos, 0x02014b50, true);      // Central file header signature
      view.setUint16(pos + 4, 20, true);          // Version made by
      view.setUint16(pos + 6, 20, true);          // Version needed to extract
      view.setUint16(pos + 8, 0x0800, true);      // General purpose flag: UTF-8
      view.setUint16(pos + 10, 0, true);          // Compression method: 0 (store)
      view.setUint16(pos + 12, dosTime, true);    // Last mod file time
      view.setUint16(pos + 14, dosDate, true);    // Last mod file date
      view.setUint32(pos + 16, item.crc, true);   // CRC-32
      view.setUint32(pos + 20, item.dataBytes.length, true); // Compressed size
      view.setUint32(pos + 24, item.dataBytes.length, true); // Uncompressed size
      view.setUint16(pos + 28, item.nameBytes.length, true); // File name length
      view.setUint16(pos + 30, 0, true);          // Extra field length
      view.setUint16(pos + 32, 0, true);          // File comment length
      view.setUint16(pos + 34, 0, true);          // Disk number start
      view.setUint16(pos + 36, 0, true);          // Internal file attributes
      view.setUint32(pos + 38, 0, true);          // External file attributes
      view.setUint32(pos + 42, item.offset, true); // Relative offset of local header
      pos += 46;
      out.set(item.nameBytes, pos);
      pos += item.nameBytes.length;
    }

    // 3. End of central directory record (EOCD)
    view.setUint32(pos, 0x06054b50, true);        // EOCD signature
    view.setUint16(pos + 4, 0, true);             // Disk number
    view.setUint16(pos + 6, 0, true);             // Start disk
    view.setUint16(pos + 8, prepared.length, true);  // Entries on this disk
    view.setUint16(pos + 10, prepared.length, true); // Total entries
    view.setUint32(pos + 12, centralTotal, true); // Size of central directory
    view.setUint32(pos + 16, centralOffset, true); // Offset of central directory
    view.setUint16(pos + 20, 0, true);            // Comment length

    return out;
  }

  function createZipBlob(entries, timestamp) {
    return new Blob([createZipUint8Array(entries, timestamp)], { type: "application/zip" });
  }

  global.CotBotZip = {
    crc32,
    createZipUint8Array,
    createZipBlob,
  };
})(window);
