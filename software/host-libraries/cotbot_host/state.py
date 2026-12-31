# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
"""Thread-safe reactive state store for CotBot Head identity, capabilities, sensors & status."""

from __future__ import annotations

import copy
import threading
import time
from dataclasses import dataclass, field
from typing import Any, Callable


@dataclass(frozen=True)
class ImuReading:
    """Self-describing IMU reading distinguishing raw MEMS vs. hardware/software processed data."""

    timestamp_us: int
    driver: str
    model: str
    data_mode: str            # "raw" | "processed" | "both"
    processing_source: str    # "none" | "imu_onchip" | "firmware_sw"
    has_raw: bool
    has_processed: bool
    raw: dict[str, Any] | None = None
    processed: dict[str, Any] | None = None

    @property
    def is_raw_only(self) -> bool:
        return self.processing_source == "none"

    @property
    def is_hw_fused(self) -> bool:
        return self.processing_source == "imu_onchip"

    @property
    def is_sw_fused(self) -> bool:
        return self.processing_source == "firmware_sw"

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> "ImuReading":
        return cls(
            timestamp_us=int(d.get("timestamp_us", 0)),
            driver=str(d.get("driver", "unknown")),
            model=str(d.get("model", "unknown")),
            data_mode=str(d.get("data_mode", "raw")),
            processing_source=str(d.get("processing_source", "none")),
            has_raw=bool(d.get("has_raw", False)),
            has_processed=bool(d.get("has_processed", False)),
            raw=copy.deepcopy(d.get("raw")),
            processed=copy.deepcopy(d.get("processed")),
        )


StateListener = Callable[[str, Any], None]


@dataclass
class HeadState:
    """Thread-safe snapshot & event hub updated by REST polls and live WebSocket telemetry."""

    connected: bool = False
    ws_connected: bool = False
    role: str = "none"
    last_update_s: float = 0.0
    info: dict[str, Any] = field(default_factory=dict)
    capabilities: dict[str, Any] = field(default_factory=dict)
    health: dict[str, Any] = field(default_factory=dict)
    motion: dict[str, Any] = field(default_factory=dict)
    display: dict[str, Any] = field(default_factory=dict)
    camera: dict[str, Any] = field(default_factory=dict)
    audio: dict[str, Any] = field(default_factory=dict)
    imu: ImuReading | None = None
    tof: dict[str, Any] = field(default_factory=dict)
    radar: dict[str, Any] = field(default_factory=dict)
    audio_telemetry: dict[str, Any] = field(default_factory=dict)
    last_event: dict[str, Any] | None = None

    def __post_init__(self) -> None:
        self._lock = threading.RLock()
        self._listeners: list[StateListener] = []

    def subscribe(self, fn: StateListener) -> None:
        with self._lock:
            if fn not in self._listeners:
                self._listeners.append(fn)

    def unsubscribe(self, fn: StateListener) -> None:
        with self._lock:
            if fn in self._listeners:
                self._listeners.remove(fn)

    def _emit(self, topic: str, data: Any) -> None:
        with self._lock:
            listeners = list(self._listeners)
        for fn in listeners:
            try:
                fn(topic, data)
            except Exception:
                pass

    def update(self, topic: str, value: Any) -> None:
        with self._lock:
            self.last_update_s = time.monotonic()
            if topic == "imu" and isinstance(value, dict):
                self.imu = ImuReading.from_dict(value)
                emitted: Any = self.imu
            elif hasattr(self, topic):
                setattr(self, topic, copy.deepcopy(value))
                emitted = value
            else:
                self.last_event = {"topic": topic, "data": copy.deepcopy(value)}
                emitted = self.last_event
        self._emit(topic, emitted)

    def apply_sensor_snapshot(self, snap: dict[str, Any]) -> None:
        if "motion" in snap:
            self.update("motion", snap["motion"])
        if "imu" in snap:
            self.update("imu", snap["imu"])
        if "tof" in snap:
            self.update("tof", snap["tof"])
        if "radar" in snap:
            self.update("radar", snap["radar"])
        if "audio" in snap:
            self.update("audio_telemetry", snap["audio"])

    @property
    def head_variant(self) -> str:
        with self._lock:
            return str(self.capabilities.get("head_variant") or self.info.get("head_variant") or "unknown")

    @property
    def has_stereo(self) -> bool:
        with self._lock:
            return bool(self.capabilities.get("stereo", {}).get("supported", False))

    @property
    def has_can_fd(self) -> bool:
        with self._lock:
            return bool(self.capabilities.get("sensors", {}).get("can_fd", False))

    @property
    def storage_available(self) -> bool:
        with self._lock:
            return bool(self.capabilities.get("storage", {}).get("available", False))

    @property
    def imu_capabilities(self) -> dict[str, Any]:
        with self._lock:
            return copy.deepcopy(self.capabilities.get("sensors", {}).get("imu", {}))

    def to_dict(self) -> dict[str, Any]:
        with self._lock:
            imu_dict = None
            if self.imu is not None:
                imu_dict = {
                    "timestamp_us": self.imu.timestamp_us,
                    "driver": self.imu.driver,
                    "model": self.imu.model,
                    "data_mode": self.imu.data_mode,
                    "processing_source": self.imu.processing_source,
                    "has_raw": self.imu.has_raw,
                    "has_processed": self.imu.has_processed,
                    "raw": self.imu.raw,
                    "processed": self.imu.processed,
                }
            return {
                "connected": self.connected,
                "ws_connected": self.ws_connected,
                "role": self.role,
                "head_variant": self.head_variant,
                "info": copy.deepcopy(self.info),
                "capabilities": copy.deepcopy(self.capabilities),
                "health": copy.deepcopy(self.health),
                "motion": copy.deepcopy(self.motion),
                "display": copy.deepcopy(self.display),
                "camera": copy.deepcopy(self.camera),
                "audio": copy.deepcopy(self.audio),
                "imu": imu_dict,
                "tof": copy.deepcopy(self.tof),
                "radar": copy.deepcopy(self.radar),
                "audio_telemetry": copy.deepcopy(self.audio_telemetry),
                "last_event": copy.deepcopy(self.last_event),
            }
