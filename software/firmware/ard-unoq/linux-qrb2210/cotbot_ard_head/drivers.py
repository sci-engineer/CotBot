# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
"""Pluggable hardware driver abstractions (ABC) so CotBot works with interchangeable sensors & actuators.

Highlights:
- `ImuDriver` cleanly distinguishes raw-only MEMS IMUs (`processing_source="none"`),
  on-chip fused IMUs like BNO085 (`processing_source="imu_onchip"`), and raw IMUs
  augmented by software fusion (`processing_source="firmware_sw"`).
- `ActuatorDriver`, `CameraDriver`, `DisplayDriver`, `AudioDriver`, `RangeDriver`,
  and `PresenceDriver` let users swap hardware without altering the /v1 API.
"""

from __future__ import annotations

import math
import time
from abc import ABC, abstractmethod
from typing import Any

import protocol_constants as PC


class ImuDriver(ABC):
    """Abstract IMU interface exposing raw vs. processed capabilities & self-describing samples."""

    @abstractmethod
    def capabilities(self) -> dict[str, Any]: ...

    @abstractmethod
    def set_mode(self, mode: str) -> None: ...

    @abstractmethod
    def read_sample(self, *, pan_deg: float = 0.0, tilt_deg: float = 0.0) -> dict[str, Any]: ...


class Bno085SimImuDriver(ImuDriver):
    """Reference on-chip fused 9-DOF IMU driver (like BNO085: supports raw, processed, or both)."""

    def __init__(self, *, driver: str = "bno085_i2c", model: str = "BNO085", mode: str = "both"):
        self.driver = driver
        self.model = model
        self._mode = mode

    def capabilities(self) -> dict[str, Any]:
        return {
            "present": True,
            "driver": self.driver,
            "model": self.model,
            "axes": 9,
            "data_modes_supported": ["raw", "processed", "both"],
            "active_data_mode": self._mode,
            "processing_source": "imu_onchip",
            "provides_raw": {"accel": True, "gyro": True, "mag": True, "temp": True},
            "provides_processed": {"quaternion": True, "linear_accel": True, "gravity": True, "euler_deg": True},
            "max_rate_hz": 400,
        }

    def set_mode(self, mode: str) -> None:
        if mode not in ("raw", "processed", "both"):
            raise ValueError(f"Unsupported IMU mode '{mode}' for {self.model}")
        self._mode = mode

    def read_sample(self, *, pan_deg: float = 0.0, tilt_deg: float = 0.0) -> dict[str, Any]:
        pan_rad, tilt_rad = math.radians(pan_deg), math.radians(tilt_deg)
        cy, sy = math.cos(pan_rad * 0.5), math.sin(pan_rad * 0.5)
        cp, sp = math.cos(tilt_rad * 0.5), math.sin(tilt_rad * 0.5)
        has_raw = self._mode in ("raw", "both")
        has_proc = self._mode in ("processed", "both")
        gx = round(-9.81 * math.sin(tilt_rad), 4)
        gz = round(9.81 * math.cos(tilt_rad), 4)
        return {
            "timestamp_us": int(time.time() * 1_000_000),
            "driver": self.driver,
            "model": self.model,
            "data_mode": self._mode,
            "processing_source": "imu_onchip",
            "has_raw": has_raw,
            "has_processed": has_proc,
            "raw": {
                "accel_m_s2": [gx, 0.0, gz],
                "gyro_rad_s": [0.0, 0.0, 0.0],
                "mag_ut": [22.4, -5.1, 41.8],
                "temp_c": 31.2,
            } if has_raw else None,
            "processed": {
                "quat_xyzw": [round(cy * sp, 5), round(sy * sp, 5), round(sy * cp, 5), round(cy * cp, 5)],
                "linear_accel_m_s2": [0.0, 0.0, 0.0],
                "gravity_m_s2": [gx, 0.0, gz],
                "euler_deg": [0.0, round(tilt_deg, 2), round(pan_deg, 2)],
                "cal_accuracy": 3,
            } if has_proc else None,
        }


class RawMemsSimImuDriver(ImuDriver):
    """Reference raw-only 6-DOF MEMS IMU driver (e.g., ICM-42688-P / MPU6050 / BMI270)."""

    def __init__(self, *, driver: str = "icm42688_spi", model: str = "ICM-42688-P", max_rate_hz: int = 1000):
        self.driver = driver
        self.model = model
        self.max_rate_hz = max_rate_hz

    def capabilities(self) -> dict[str, Any]:
        return {
            "present": True,
            "driver": self.driver,
            "model": self.model,
            "axes": 6,
            "data_modes_supported": ["raw"],
            "active_data_mode": "raw",
            "processing_source": "none",
            "provides_raw": {"accel": True, "gyro": True, "mag": False, "temp": True},
            "provides_processed": {"quaternion": False, "linear_accel": False, "gravity": False, "euler_deg": False},
            "max_rate_hz": self.max_rate_hz,
        }

    def set_mode(self, mode: str) -> None:
        if mode != "raw":
            raise ValueError(f"IMU_MODE_UNSUPPORTED: {self.model} is raw-only (processing_source='none')")

    def read_sample(self, *, pan_deg: float = 0.0, tilt_deg: float = 0.0) -> dict[str, Any]:
        tilt_rad = math.radians(tilt_deg)
        return {
            "timestamp_us": int(time.time() * 1_000_000),
            "driver": self.driver,
            "model": self.model,
            "data_mode": "raw",
            "processing_source": "none",
            "has_raw": True,
            "has_processed": False,
            "raw": {
                "accel_m_s2": [round(-9.81 * math.sin(tilt_rad), 4), 0.0, round(9.81 * math.cos(tilt_rad), 4)],
                "gyro_rad_s": [0.0, 0.0, 0.0],
                "mag_ut": None,
                "temp_c": 29.4,
            },
            "processed": None,
        }


class SwFusedSimImuDriver(ImuDriver):
    """Reference raw 6-DOF IMU paired with on-head software fusion (`processing_source='firmware_sw'`)."""

    def __init__(self, *, driver: str = "mpu6050_sw_madgwick", model: str = "MPU6050", mode: str = "both"):
        self.driver = driver
        self.model = model
        self._mode = mode

    def capabilities(self) -> dict[str, Any]:
        return {
            "present": True,
            "driver": self.driver,
            "model": self.model,
            "axes": 6,
            "data_modes_supported": ["raw", "processed", "both"],
            "active_data_mode": self._mode,
            "processing_source": "firmware_sw",
            "provides_raw": {"accel": True, "gyro": True, "mag": False, "temp": True},
            "provides_processed": {"quaternion": True, "linear_accel": True, "gravity": True, "euler_deg": True},
            "max_rate_hz": 200,
        }

    def set_mode(self, mode: str) -> None:
        if mode not in ("raw", "processed", "both"):
            raise ValueError(f"Unsupported IMU mode '{mode}'")
        self._mode = mode

    def read_sample(self, *, pan_deg: float = 0.0, tilt_deg: float = 0.0) -> dict[str, Any]:
        pan_rad, tilt_rad = math.radians(pan_deg), math.radians(tilt_deg)
        cy, sy = math.cos(pan_rad * 0.5), math.sin(pan_rad * 0.5)
        cp, sp = math.cos(tilt_rad * 0.5), math.sin(tilt_rad * 0.5)
        has_raw = self._mode in ("raw", "both")
        has_proc = self._mode in ("processed", "both")
        gx = round(-9.81 * math.sin(tilt_rad), 4)
        gz = round(9.81 * math.cos(tilt_rad), 4)
        return {
            "timestamp_us": int(time.time() * 1_000_000),
            "driver": self.driver,
            "model": self.model,
            "data_mode": self._mode,
            "processing_source": "firmware_sw",
            "has_raw": has_raw,
            "has_processed": has_proc,
            "raw": {
                "accel_m_s2": [gx, 0.0, gz],
                "gyro_rad_s": [0.0, 0.0, 0.0],
                "mag_ut": None,
                "temp_c": 30.1,
            } if has_raw else None,
            "processed": {
                "quat_xyzw": [round(cy * sp, 5), round(sy * sp, 5), round(sy * cp, 5), round(cy * cp, 5)],
                "linear_accel_m_s2": [0.0, 0.0, 0.0],
                "gravity_m_s2": [gx, 0.0, gz],
                "euler_deg": [0.0, round(tilt_deg, 2), round(pan_deg, 2)],
                "cal_accuracy": 2,
            } if has_proc else None,
        }


class ActuatorDriver(ABC):
    @abstractmethod
    def descriptor(self) -> dict[str, Any]: ...


class St3215ActuatorDescriptor(ActuatorDriver):
    def __init__(self, *, driver: str = "st3215_uart", model: str = "Waveshare ST3215-HS"):
        self.driver = driver
        self.model = model

    def descriptor(self) -> dict[str, Any]:
        return {
            "driver": self.driver,
            "model": self.model,
            "axes": ["pan", "tilt"],
            "pan_limits_deg": [PC.PAN_MIN_DEG, PC.PAN_MAX_DEG],
            "tilt_limits_deg": [PC.TILT_MIN_DEG, PC.TILT_MAX_DEG],
            "pan_gear_ratio": PC.PAN_GEAR_RATIO,
            "tilt_gear_ratio": round(PC.TILT_GEAR_RATIO, 4),
            "compliance": True,
            "choreography": True,
        }


class RangeDriver(ABC):
    @abstractmethod
    def descriptor(self) -> dict[str, Any]: ...

    @abstractmethod
    def read_matrix(self) -> dict[str, Any]: ...


class Vl53l5cxSimRangeDriver(RangeDriver):
    def __init__(self, *, driver: str = "vl53l5cx_i2c", model: str = "VL53L5CX", rows: int = 8, cols: int = 8):
        self.driver = driver
        self.model = model
        self.rows = rows
        self.cols = cols

    def descriptor(self) -> dict[str, Any]:
        return {"present": True, "driver": self.driver, "model": self.model, "rows": self.rows, "cols": self.cols}

    def read_matrix(self) -> dict[str, Any]:
        return {
            "rows": self.rows,
            "cols": self.cols,
            "distance_mm": [1150 + (i % self.cols) * 15 for i in range(self.rows * self.cols)],
        }


class PresenceDriver(ABC):
    @abstractmethod
    def descriptor(self) -> dict[str, Any]: ...

    @abstractmethod
    def read_presence(self) -> dict[str, Any]: ...


class HlkLd2420SimPresenceDriver(PresenceDriver):
    def __init__(self, *, driver: str = "hlk_ld2420_uart", model: str = "HLK-LD2420"):
        self.driver = driver
        self.model = model

    def descriptor(self) -> dict[str, Any]:
        return {"present": True, "driver": self.driver, "model": self.model}

    def read_presence(self) -> dict[str, Any]:
        return {"present": True, "distance_cm": 92.5, "energy": 64}
