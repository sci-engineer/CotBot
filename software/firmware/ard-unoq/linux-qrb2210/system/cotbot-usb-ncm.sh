#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
# Configure Arduino UNO Q (QRB2210 Linux) USB-C port as a driverless CDC-NCM USB Ethernet Gadget
# (usb0 = 10.42.0.2/24) over the CotBot base USB 3.2 hub (5V-cut adaptor_1).
set -euo pipefail

GADGET="/sys/kernel/config/usb_gadget/cotbot_head"
USB_IP="${COTBOT_USB_HEAD_IP:-10.42.0.2/24}"

modprobe libcomposite || true

if [[ -d "$GADGET" ]]; then
  echo "USB-NCM gadget already configured at $GADGET"
  exit 0
fi

mkdir -p "$GADGET"
cd "$GADGET"

echo 0x1d6b > idVendor   # Linux Foundation
echo 0x0104 > idProduct  # Multifunction Composite Gadget
echo 0x0100 > bcdDevice
echo 0x0200 > bcdUSB

mkdir -p strings/0x409
echo "cotbot-ard-unoq-01" > strings/0x409/serialnumber
echo "CotBot"              > strings/0x409/manufacturer
echo "CotBot Head USB-NCM" > strings/0x409/product

mkdir -p configs/c.1/strings/0x409
echo "USB-NCM Ethernet" > configs/c.1/strings/0x409/configuration
echo 250 > configs/c.1/MaxPower

# CDC-NCM Ethernet function (inbox driver on Linux, macOS, Windows 10/11)
mkdir -p functions/ncm.usb0
echo "02:cb:05:00:00:01" > functions/ncm.usb0/dev_addr
echo "02:cb:05:00:00:02" > functions/ncm.usb0/host_addr
ln -s functions/ncm.usb0 configs/c.1/

UDC="$(ls /sys/class/udc | head -n 1)"
if [[ -z "$UDC" ]]; then
  echo "ERROR: No UDC controller found in /sys/class/udc" >&2
  exit 1
fi
echo "$UDC" > UDC

ip link set usb0 up
ip addr replace "$USB_IP" dev usb0
echo "CotBot USB-NCM Ethernet ready on usb0 ($USB_IP)"
