# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
"""Cross-platform audio framing (`CBA1`), WAV file I/O & optional live mic/speaker streaming."""

from __future__ import annotations

import io
import struct
import time
import wave
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator

import protocol_constants as PC


@dataclass(frozen=True)
class AudioFrame:
    codec: int             # 0 = PCM16LE, 1 = Opus
    channels: int          # 1 = mono, 2 = stereo
    sample_rate_khz: int   # 16 or 48
    seq: int
    ts_ms: int
    payload: bytes


def pack_audio_frame(frame: AudioFrame) -> bytes:
    """Serialize an AudioFrame into the shared 16-byte `CBA1` binary wire format + payload."""
    hdr = struct.pack(
        PC.AUDIO_FRAME_STRUCT,
        PC.AUDIO_FRAME_MAGIC,
        frame.codec,
        frame.channels,
        frame.sample_rate_khz,
        frame.seq,
        frame.ts_ms,
    )
    return hdr + frame.payload


def unpack_audio_frame(raw: bytes) -> AudioFrame:
    if len(raw) < 16:
        raise ValueError("Audio frame shorter than 16-byte CBA1 header")
    magic, codec, channels, sr_khz, seq, ts_ms = struct.unpack(PC.AUDIO_FRAME_STRUCT, raw[:16])
    if magic != PC.AUDIO_FRAME_MAGIC:
        raise ValueError(f"Invalid CBA1 magic: 0x{magic:08X}")
    return AudioFrame(
        codec=codec,
        channels=channels,
        sample_rate_khz=sr_khz,
        seq=seq,
        ts_ms=ts_ms,
        payload=raw[16:],
    )


class AudioStreamIO:
    """Cross-platform WAV chunker, generator & optional live sounddevice mic/speaker bridge."""

    @staticmethod
    def iter_wav_cba1_frames(wav_path_or_bytes: str | Path | bytes, *, frame_ms: int = 20) -> Iterator[bytes]:
        """Yield `CBA1` PCM16 frames from a local WAV file or bytes buffer (20 ms cadence)."""
        src = io.BytesIO(wav_path_or_bytes) if isinstance(wav_path_or_bytes, (bytes, bytearray)) else str(wav_path_or_bytes)
        with wave.open(src, "rb") as wf:
            channels = wf.getnchannels()
            sampwidth = wf.getsampwidth()
            sr_hz = wf.getframerate()
            if sampwidth != 2:
                raise ValueError(f"Expected 16-bit PCM WAV (got {sampwidth * 8}-bit)")
            samples_per_chunk = max(1, int(sr_hz * frame_ms / 1000))
            seq = 0
            while True:
                chunk = wf.readframes(samples_per_chunk)
                if not chunk:
                    break
                seq += 1
                yield pack_audio_frame(
                    AudioFrame(
                        codec=PC.AUDIO_CODEC_PCM16,
                        channels=channels,
                        sample_rate_khz=max(1, sr_hz // 1000),
                        seq=seq,
                        ts_ms=seq * frame_ms,
                        payload=chunk,
                    )
                )

    @staticmethod
    def generate_test_tone_wav(*, freq_hz: float = 440.0, duration_s: float = 0.5, sample_rate_hz: int = 16000) -> bytes:
        """Synthesize a clean 16-bit mono WAV sine chime (zero external dependencies)."""
        import math

        n_samples = int(duration_s * sample_rate_hz)
        buf = io.BytesIO()
        with wave.open(buf, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sample_rate_hz)
            frames = bytearray()
            for i in range(n_samples):
                env = min(1.0, i / 200.0, (n_samples - i) / 200.0)
                sample = int(16000 * env * math.sin(2.0 * math.pi * freq_hz * i / sample_rate_hz))
                frames.extend(struct.pack("<h", sample))
            wf.writeframes(bytes(frames))
        return buf.getvalue()

    @staticmethod
    def record_mic_to_wav_bytes(*, duration_s: float = 3.0, sample_rate_hz: int = 16000) -> bytes:
        """Record live host microphone audio to 16-bit mono WAV (requires `sounddevice`)."""
        try:
            import sounddevice as sd  # type: ignore
        except ImportError as exc:
            raise RuntimeError("Live host mic recording requires `pip install sounddevice numpy`") from exc
        rec = sd.rec(int(duration_s * sample_rate_hz), samplerate=sample_rate_hz, channels=1, dtype="int16")
        sd.wait()
        buf = io.BytesIO()
        with wave.open(buf, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sample_rate_hz)
            wf.writeframes(rec.tobytes())
        return buf.getvalue()

    @staticmethod
    def play_wav_bytes_locally(wav_bytes: bytes) -> None:
        """Play 16-bit WAV audio on the host speakers (requires `sounddevice` + `numpy`)."""
        try:
            import numpy as np  # type: ignore
            import sounddevice as sd  # type: ignore
        except ImportError as exc:
            raise RuntimeError("Host speaker playback requires `pip install sounddevice numpy`") from exc
        with wave.open(io.BytesIO(wav_bytes), "rb") as wf:
            sr = wf.getframerate()
            ch = wf.getnchannels()
            pcm = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16)
            if ch > 1:
                pcm = pcm.reshape(-1, ch)
        sd.play(pcm, sr)
        sd.wait()
