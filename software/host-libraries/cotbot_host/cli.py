# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
"""Small Python CLI test apps & firmware diagnostic/OTA tools (`cotbot-ctl`)."""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from .audio import AudioStreamIO
from .ota import apply_firmware_update, plan_firmware_update
from .session import CotBotHead


def run_firmware_selftest(head: CotBotHead) -> dict[str, Any]:
    """Run an automated firmware feature verification suite against any connected CotBot Head."""
    checks: list[dict[str, Any]] = []

    def _run(name: str, fn: Any) -> None:
        t0 = time.monotonic()
        try:
            detail = fn()
            checks.append({"name": name, "passed": True, "ms": round((time.monotonic() - t0) * 1000, 1), "detail": detail})
        except Exception as exc:
            checks.append({"name": name, "passed": False, "ms": round((time.monotonic() - t0) * 1000, 1), "error": str(exc)})

    _run("auth_and_identity", lambda: head.summary())
    _run("health", lambda: head.client.health())
    _run("imu_abstraction", lambda: {
        "caps": head.state.imu_capabilities,
        "sample_has_raw": head.get_imu(refresh=True).has_raw if head.get_imu(refresh=True) else None,
        "sample_has_processed": head.get_imu().has_processed if head.get_imu() else None,
        "processing_source": head.get_imu().processing_source if head.get_imu() else None,
    })

    def _test_camera() -> dict[str, Any]:
        jpg = head.capture_jpeg("cam0")
        if not isinstance(jpg, bytes) or not (jpg.startswith(b"\xff\xd8") and jpg.endswith(b"\xff\xd9")):
            raise ValueError("Invalid JPEG snapshot bytes")
        res: dict[str, Any] = {"cam0_jpeg_bytes": len(jpg)}
        if head.state.has_stereo:
            stereo = head.capture_jpeg("stereo")
            assert isinstance(stereo, dict) and stereo.get("baseline_mm")
            res["stereo_baseline_mm"] = stereo["baseline_mm"]
        return res

    _run("camera_snapshot", _test_camera)

    def _test_display() -> dict[str, Any]:
        head.show_face("happy", gaze_x=0.2)
        head.show_text("Self-test OK", title="CotBot")
        st = head.show_face("neutral")
        return {"final_mode": st["mode"]}

    _run("display_modes", _test_display)

    def _test_motion() -> dict[str, Any]:
        st = head.look_at(pan_deg=15.0, tilt_deg=8.0)
        head.park()
        return {"clamped_target": [st["target_pan_deg"], st["target_tilt_deg"]]}

    _run("motion_control", _test_motion)

    def _test_storage_and_audio() -> dict[str, Any]:
        if not head.state.storage_available:
            return {"skipped": "storage unavailable"}
        wav = AudioStreamIO.generate_test_tone_wav(duration_s=0.15)
        head.upload_file("audio", "_selftest.wav", wav)
        head.client.play_audio("_selftest.wav")
        head.stop_audio()
        head.delete_file("audio", "_selftest.wav")
        return {"wav_bytes": len(wav), "cleaned_up": True}

    _run("storage_and_audio", _test_storage_and_audio)

    if head.state.has_can_fd:
        _run("can_fd_tx", lambda: head.send_can(0x101, "CAFE"))

    passed = all(c["passed"] for c in checks)
    return {"ok": passed, "passed_count": sum(1 for c in checks if c["passed"]), "total": len(checks), "checks": checks}


def _wiring_hints(variant: str) -> dict[str, str]:
    if variant == "mcu-mod":
        return {
            "i2c": "Check PU pull-up cuts on VL53L5CX/BNO085 and P1-1 (+3V3), P1-9 (GND), P1-3 (GPIO7 SDA), P1-5 (GPIO8 SCL).",
            "radar": "Check HLK-LD2420 J2 -> P1-17 (+3V3), P1-20 (GND), P1-18 (GPIO24 RX), P1-19 (GPIO25 TX), P1-21 (GPIO26 IO) and disable USB_SERIAL_JTAG.",
            "display": "Check J1 15-pin 1.0 mm DSI FFC orientation/latch and +5V power on P1-2/4 & P2-1/3.",
            "camera": "Check J3 15-pin CSI FFC orientation/latch and confirm Lego privacy shutter is removed.",
            "audio": "Check 2-pin MX1.25 speaker plug on H4 and GPIO53 PA_CTRL enable.",
            "motion": "Check U3 mode jumper=MCU-UART, Tilt servo ID=2, TXS0102 VCCA/OE=3.3V, VCCB=5V, P1-12(GPIO4)->A1/B1->RX, P1-11(GPIO5)<-A2/B2<-TX.",
            "can_fd": "CAN-FD is optional/not present on default mcu-mod.",
        }
    return {
        "i2c": "Check PU pull-up cuts on VL53L5CX/BNO085 and UNO Q QWIIC (I2C4) daisy-chain cables.",
        "radar": "Check HLK-LD2420 J2 -> J14-13 (+3V3), J14-11 (GND), J15-17 (PD9 RX), J15-21 (PD8 TX), J15-12 (PE7 IO).",
        "display": "Check Media Carrier DSI0 22-pin FFC, separate 2-pin 5V Power JST on 5-DSI-TOUCH-A, and `arduino-linux-config hw enable media-carrier display=5-dsi-touch-a`.",
        "camera": "Check Media Carrier CSI0 (Left) & CSI1 (Right) 22-pin FFCs, `/dev/video*`, and confirm twin Lego shutters are open.",
        "audio": "Check Breakout J14-27/29/31 -> PAM8403/LM4871 amp (+5V + 100uF cap) -> top-of-head 8R 2W speaker (OUT- never grounded).",
        "motion": "Check U3 mode jumper=MCU-UART, Tilt servo ID=2, TXS0102 VCCA/OE=3.3V, VCCB=5V, D1(PB6)->A1/B1->RX, D0(PB7)<-A2/B2<-TX.",
        "can_fd": "Check UNO Q D4(PA12)->TXD, D5(PA11)<-RXD, VIO=J14-13 (+3V3), VDD=+5V, STBY=GND, 120 Ohm termination.",
    }


def run_guided_bench_check(
    head: CotBotHead,
    *,
    head_url: str,
    interactive: bool = True,
    save_dir: Path | None = None,
) -> dict[str, Any]:
    """Step-by-step hardware bring-up check mapping any failure to exact head wiring pins."""
    summary = head.summary()
    variant = str(summary.get("head_variant", "ard-mod"))
    hints = _wiring_hints(variant)
    results: list[dict[str, Any]] = []

    def _prompt(msg: str) -> bool:
        if not interactive:
            return True
        ans = input(f"    Confirm [{msg}] (Y/n): ").strip().lower()
        return ans in ("", "y", "yes")

    def _step(num: int, name: str, hint_key: str | None, fn: Any) -> None:
        t0 = time.monotonic()
        try:
            detail = fn()
            results.append({"step": num, "name": name, "passed": True, "ms": round((time.monotonic() - t0) * 1000, 1), "detail": detail})
            print(f"  [PASS] Step {num}: {name} -> {detail}")
        except Exception as exc:
            hint = hints.get(hint_key, "") if hint_key else ""
            results.append({"step": num, "name": name, "passed": False, "ms": round((time.monotonic() - t0) * 1000, 1), "error": str(exc), "wiring_hint": hint})
            print(f"  [FAIL] Step {num}: {name} -> {exc}")
            if hint:
                print(f"         Wiring Hint: {hint}")

    print(f"\n=== CotBot Head Hardware Bench Check ({variant} @ {head_url}) ===")

    def _check_auth_401() -> dict[str, Any]:
        req = urllib.request.Request(f"{head_url.rstrip('/')}/v1/info")
        try:
            with urllib.request.urlopen(req, timeout=3.0) as resp:
                raise RuntimeError(f"Expected HTTP 401 without token, got HTTP {resp.status}")
        except urllib.error.HTTPError as err:
            if err.code != 401:
                raise RuntimeError(f"Expected HTTP 401 without token, got HTTP {err.code}") from err
            return {"unauthenticated_status": 401}

    _step(1, "Auth Guard (401 without token)", None, _check_auth_401)
    _step(2, "Board Identity & Capabilities", None, lambda: summary)

    def _check_i2c_sensors() -> dict[str, Any]:
        snap = head.refresh_sensors()
        imu = snap["imu"]
        tof = snap["tof"]
        dists = tof.get("distance_mm", [])
        if not (imu.get("has_raw") or imu.get("has_processed")):
            raise RuntimeError("IMU returned neither raw nor processed samples")
        if not dists:
            raise RuntimeError("VL53L5CX ToF returned empty distance grid")
        if interactive and not _prompt("Tilt head gently / wave hand in front of ToF — sensor values healthy?"):
            raise RuntimeError("Operator marked I2C sensors failed")
        return {"imu_model": imu.get("model"), "imu_source": imu.get("processing_source"), "tof_min_mm": min(dists)}

    _step(3, "I2C Sensors (IMU + 8x8 ToF)", "i2c", _check_i2c_sensors)

    def _check_radar() -> dict[str, Any]:
        snap = head.refresh_sensors()
        rad = snap["radar"]
        if "present" not in rad:
            raise RuntimeError("Radar snapshot missing 'present' field")
        return {"present": rad["present"], "distance_mm": rad.get("distance_mm")}

    _step(4, "24 GHz Presence Radar (HLK-LD2420)", "radar", _check_radar)

    def _check_display() -> dict[str, Any]:
        head.show_text("CotBot Bench Check OK", title=variant)
        st = head.show_face("happy", gaze_x=0.0)
        if interactive and not _prompt("Display shows crisp face/text with correct landscape orientation?"):
            raise RuntimeError("Operator marked DSI LCD display failed")
        head.show_face("neutral")
        return {"mode": st["mode"]}

    _step(5, "MIPI-DSI Touch Display", "display", _check_display)

    def _check_cameras() -> dict[str, Any]:
        cam0 = head.capture_jpeg("cam0")
        if not isinstance(cam0, bytes) or not (cam0.startswith(b"\xff\xd8") and cam0.endswith(b"\xff\xd9")):
            raise RuntimeError("cam0 did not return valid JPEG bytes")
        out: dict[str, Any] = {"cam0_bytes": len(cam0)}
        if save_dir is not None:
            save_dir.mkdir(parents=True, exist_ok=True)
            (save_dir / "bench_cam0.jpg").write_bytes(cam0)
        if head.state.has_stereo:
            cam1 = head.capture_jpeg("cam1")
            if not isinstance(cam1, bytes) or not (cam1.startswith(b"\xff\xd8") and cam1.endswith(b"\xff\xd9")):
                raise RuntimeError("cam1 (stereo right) did not return valid JPEG bytes")
            out["cam1_bytes"] = len(cam1)
            if save_dir is not None:
                (save_dir / "bench_cam1.jpg").write_bytes(cam1)
        return out

    _step(6, "MIPI-CSI Camera(s)", "camera", _check_cameras)

    def _check_audio() -> dict[str, Any]:
        if not head.state.storage_available:
            return {"skipped": "storage unavailable for chime clip"}
        wav = AudioStreamIO.generate_test_tone_wav(freq_hz=880.0, duration_s=0.25)
        head.upload_file("audio", "_bench_chime.wav", wav)
        head.client.play_audio("_bench_chime.wav")
        if interactive and not _prompt("Heard clear chime from top-of-head speaker?"):
            head.stop_audio()
            head.delete_file("audio", "_bench_chime.wav")
            raise RuntimeError("Operator did not hear speaker chime")
        head.stop_audio()
        head.delete_file("audio", "_bench_chime.wav")
        return {"chime_wav_bytes": len(wav)}

    _step(7, "Speaker Audio Output", "audio", _check_audio)

    def _check_motion() -> dict[str, Any]:
        st1 = head.look_at(pan_deg=15.0, tilt_deg=10.0)
        time.sleep(0.15)
        st2 = head.look_at(pan_deg=-15.0, tilt_deg=-10.0)
        time.sleep(0.15)
        head.park()
        if interactive and not _prompt("Pan & tilt moved smoothly without grinding or wire snagging?"):
            raise RuntimeError("Operator marked pan/tilt motion failed")
        return {"targets_tested": [[st1["target_pan_deg"], st1["target_tilt_deg"]], [st2["target_pan_deg"], st2["target_tilt_deg"]]]}

    _step(8, "Neck Pan/Tilt Servos (ST3215-HS)", "motion", _check_motion)

    if head.state.has_can_fd:
        _step(9, "CAN-FD Fieldbus TX (FDCAN1)", "can_fd", lambda: head.send_can(0x101, "C07B07"))

    passed = all(r["passed"] for r in results)
    report = {
        "ok": passed,
        "variant": variant,
        "passed_count": sum(1 for r in results if r["passed"]),
        "total": len(results),
        "checks": results,
    }
    print(f"=== Bench Check Result: {'ALL PASSED' if passed else 'FAILURES DETECTED'} ({report['passed_count']}/{report['total']}) ===\n")
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="cotbot-ctl", description="CotBot Head CLI Test, Diagnostic & OTA Tool")
    parser.add_argument("--head", default=os.environ.get("COTBOT_HEAD_URL", "http://10.42.0.2:8080"))
    parser.add_argument("--token", default=os.environ.get("COTBOT_API_TOKEN"))
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("probe", help="Authenticate & print head variant, capabilities & IMU processing source")
    sub.add_parser("test-all", help="Run automated firmware feature verification suite")

    p_bench = sub.add_parser("bench-check", help="Guided step-by-step hardware wiring & bring-up verification")
    p_bench.add_argument("--non-interactive", action="store_true", help="Run automatically without operator confirmation prompts")
    p_bench.add_argument("--save-dir", type=Path, default=None, help="Optional directory to save captured bench camera JPEGs")

    p_mon = sub.add_parser("monitor", help="Print live sensor telemetry (IMU, ToF, radar, motion)")
    p_mon.add_argument("--seconds", type=float, default=3.0)

    sub.add_parser("sweep", help="Run a gentle pan/tilt test sweep and return to park")

    p_snap = sub.add_parser("snapshot", help="Capture a camera snapshot to a local file")
    p_snap.add_argument("--camera", default="cam0", choices=("cam0", "cam1", "stereo"))
    p_snap.add_argument("-o", "--output", required=True)

    p_up = sub.add_parser("upload", help="Upload a local file to head storage")
    p_up.add_argument("namespace", choices=("images", "animations", "audio", "motions", "calibration"))
    p_up.add_argument("file")
    p_up.add_argument("--name", default=None)

    p_disp = sub.add_parser("display", help="Control head DSI LCD (face, text, image, animation, camera)")
    p_disp.add_argument("--face", default=None)
    p_disp.add_argument("--text", default=None)
    p_disp.add_argument("--image", default=None)
    p_disp.add_argument("--animation", default=None)
    p_disp.add_argument("--camera", default=None)

    p_aud = sub.add_parser("audio-send", help="Play a chime, WAV file, or live mic clip on head speaker")
    p_aud.add_argument("--wav", default=None)
    p_aud.add_argument("--chime", action="store_true")
    p_aud.add_argument("--mic-seconds", type=float, default=0.0)

    p_ota = sub.add_parser("ota-update", help="Verify firmware bundle & generate/apply OTA update plan")
    p_ota.add_argument("artifact")
    p_ota.add_argument("--sha256", default=None)
    p_ota.add_argument("--port", default="/dev/ttyACM0")
    p_ota.add_argument("--apply", action="store_true", help="Execute flash/deploy command (default is dry-run)")

    args = parser.parse_args(argv)
    head = CotBotHead(args.head, token=args.token)
    head.connect(start_telemetry=(args.cmd == "monitor"))
    try:
        if args.cmd == "probe":
            print(json.dumps(head.summary(), indent=2))
            return 0
        if args.cmd == "test-all":
            rep = run_firmware_selftest(head)
            print(json.dumps(rep, indent=2))
            return 0 if rep["ok"] else 1
        if args.cmd == "bench-check":
            rep = run_guided_bench_check(
                head,
                head_url=args.head,
                interactive=not args.non_interactive,
                save_dir=args.save_dir,
            )
            print(json.dumps(rep, indent=2))
            return 0 if rep["ok"] else 1
        if args.cmd == "monitor":
            end = time.monotonic() + args.seconds
            while time.monotonic() < end:
                snap = head.refresh_sensors()
                imu = snap["imu"]
                dists = snap["tof"].get("distance_mm", [])
                min_mm = min(dists) if dists else -1
                print(
                    f"pan={snap['motion']['pan_deg']:+5.1f} tilt={snap['motion']['tilt_deg']:+5.1f} | "
                    f"IMU={imu['model']}({imu['processing_source']},raw={imu['has_raw']},proc={imu['has_processed']}) | "
                    f"ToF_min={min_mm}mm | radar={snap['radar']['present']}",
                    flush=True,
                )
                time.sleep(0.25)
            return 0
        if args.cmd == "sweep":
            for p, t in [(-25, 0), (25, 0), (0, -15), (0, 15), (0, 0)]:
                head.look_at(pan_deg=p, tilt_deg=t)
                time.sleep(0.3)
            head.park()
            print("Sweep complete.")
            return 0
        if args.cmd == "snapshot":
            out_p = Path(args.output)
            raw = head.capture_jpeg(args.camera)
            if isinstance(raw, bytes):
                out_p.write_bytes(raw)
            else:
                out_p.write_text(json.dumps(raw, indent=2), encoding="utf-8")
            print(f"Saved snapshot to {out_p}")
            return 0
        if args.cmd == "upload":
            src = Path(args.file)
            res = head.upload_file(args.namespace, args.name or src.name, src.read_bytes())
            print(json.dumps(res, indent=2))
            return 0
        if args.cmd == "display":
            if args.face:
                print(json.dumps(head.show_face(args.face), indent=2))
            elif args.text:
                print(json.dumps(head.show_text(args.text, title="CotBot"), indent=2))
            elif args.image:
                print(json.dumps(head.show_image_file(args.image), indent=2))
            elif args.animation:
                print(json.dumps(head.play_animation_file(args.animation), indent=2))
            elif args.camera:
                print(json.dumps(head.show_camera(args.camera), indent=2))
            return 0
        if args.cmd == "audio-send":
            if args.wav:
                res = head.play_audio_file(args.wav)
            elif args.mic_seconds > 0:
                wav = AudioStreamIO.record_mic_to_wav_bytes(duration_s=args.mic_seconds)
                head.upload_file("audio", "cli_mic.wav", wav)
                res = head.client.play_audio("cli_mic.wav")
            else:
                wav = AudioStreamIO.generate_test_tone_wav()
                head.upload_file("audio", "cli_chime.wav", wav)
                res = head.client.play_audio("cli_chime.wav")
            print(json.dumps(res, indent=2))
            return 0
        if args.cmd == "ota-update":
            plan = plan_firmware_update(head, args.artifact, expected_sha256=args.sha256, serial_port=args.port)
            res = apply_firmware_update(plan, head=head, dry_run=not args.apply)
            print(json.dumps({"plan": plan, "result": res}, indent=2))
            return 0
        return 1
    finally:
        head.close()


if __name__ == "__main__":
    sys.exit(main())
