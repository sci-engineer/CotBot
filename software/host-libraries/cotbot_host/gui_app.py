# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
"""Lightweight cross-platform Python Desktop GUI for CotBot Head (`cotbot-gui`).

Built on Tkinter + Pillow (+ optional OpenCV RTSP & sounddevice live mic) for low-RAM
performance on Raspberry Pi 5, Arduino VENTUNO Q, NVIDIA Jetson, Linux, macOS & Windows.
"""

from __future__ import annotations

import argparse
import io
import os
import threading
from pathlib import Path
from typing import Any

from .audio import AudioStreamIO
from .session import CotBotHead
from .video import VideoStreamReader


def tof_mm_to_hex_color(dist_mm: int, *, min_mm: int = 150, max_mm: int = 2500) -> str:
    """Map a ToF range reading in mm to a high-contrast heatmap color (red=close, blue=far)."""
    norm = max(0.0, min(1.0, (dist_mm - min_mm) / max(1.0, float(max_mm - min_mm))))
    r = int(255 * (1.0 - norm))
    g = int(180 * (1.0 - abs(2.0 * norm - 1.0)))
    b = int(255 * norm)
    return f"#{r:02x}{g:02x}{b:02x}"


def format_imu_summary(imu_dict: dict[str, Any] | None) -> str:
    """Format a self-describing IMU reading highlighting raw vs. processed provenance."""
    if not imu_dict:
        return "IMU: waiting for data..."
    src = imu_dict.get("processing_source", "none")
    badge = {
        "imu_onchip": "HW-FUSED (On-Chip)",
        "firmware_sw": "SW-FUSED (Firmware)",
        "none": "RAW ONLY (No Fusion)",
    }.get(src, src)
    lines = [
        f"Model: {imu_dict.get('model')} | Source: {badge} | Mode: {imu_dict.get('data_mode')}",
    ]
    if imu_dict.get("has_raw") and imu_dict.get("raw"):
        r = imu_dict["raw"]
        a = r.get("accel_m_s2", [0, 0, 0])
        g = r.get("gyro_rad_s", [0, 0, 0])
        lines.append(f"RAW  Acc: [{a[0]:+.2f}, {a[1]:+.2f}, {a[2]:+.2f}] m/s² | Gyro: [{g[0]:+.2f}, {g[1]:+.2f}, {g[2]:+.2f}]")
    if imu_dict.get("has_processed") and imu_dict.get("processed"):
        p = imu_dict["processed"]
        q = p.get("quat_xyzw", [0, 0, 0, 1])
        e = p.get("euler_deg", [0, 0, 0])
        lines.append(f"PROC Quat: [{q[0]:+.3f}, {q[1]:+.3f}, {q[2]:+.3f}, {q[3]:+.3f}] | Euler: {e} | Cal: {p.get('cal_accuracy')}")
    return "\n".join(lines)


def launch_gui(head_url: str, token: str | None = None) -> None:
    try:
        import tkinter as tk
        from tkinter import filedialog, messagebox, ttk
    except ImportError as exc:
        raise SystemExit(
            "Tkinter is not installed on this system.\n"
            "  Debian/Ubuntu/RPi/Jetson: sudo apt install python3-tk\n"
            "  Alternative (zero deps):  python3 -m cotbot_host.web_app --head " + head_url
        ) from exc

    pil_image_mod = None
    pil_tk_mod = None
    try:
        from PIL import Image, ImageTk  # type: ignore
        pil_image_mod, pil_tk_mod = Image, ImageTk
    except ImportError:
        pass

    class CotBotDesktopApp:
        def __init__(self, root: tk.Tk) -> None:
            self.root = root
            self.root.title("CotBot Head Studio — Cross-Platform Desktop Control")
            self.root.geometry("1220x760")
            self.root.configure(bg="#0f172a")

            self.head: CotBotHead | None = None
            self.video_reader: VideoStreamReader | None = None
            self._photo_ref: Any = None
            self._running = True

            self.url_var = tk.StringVar(value=head_url)
            self.tok_var = tk.StringVar(value=token or "")
            self.cam_var = tk.StringVar(value="cam0")
            self.status_var = tk.StringVar(value="Disconnected")
            self.pan_var = tk.DoubleVar(value=0.0)
            self.tilt_var = tk.DoubleVar(value=0.0)
            self.text_var = tk.StringVar(value="Hello from CotBot!")
            self.imu_mode_var = tk.StringVar(value="both")

            self._build_ui()
            self.root.protocol("WM_DELETE_WINDOW", self._on_close)
            self.root.after(100, self._ui_poll)

        def _build_ui(self) -> None:
            style = ttk.Style()
            try:
                style.theme_use("clam")
            except Exception:
                pass

            # --- Top Connection Bar ---
            top = tk.Frame(self.root, bg="#1e293b", padx=10, pady=8)
            top.pack(fill=tk.X)
            tk.Label(top, text="Head URL:", fg="#e2e8f0", bg="#1e293b").pack(side=tk.LEFT)
            tk.Entry(top, textvariable=self.url_var, width=28).pack(side=tk.LEFT, padx=4)
            tk.Label(top, text="Token:", fg="#e2e8f0", bg="#1e293b").pack(side=tk.LEFT, padx=(8, 0))
            tk.Entry(top, textvariable=self.tok_var, width=24, show="*").pack(side=tk.LEFT, padx=4)
            tk.Button(top, text="Connect", bg="#0284c7", fg="white", command=self._connect).pack(side=tk.LEFT, padx=4)
            tk.Button(top, text="Disconnect", bg="#475569", fg="white", command=self._disconnect).pack(side=tk.LEFT, padx=4)
            tk.Label(top, textvariable=self.status_var, fg="#38bdf8", bg="#1e293b").pack(side=tk.RIGHT, padx=6)

            # --- Main 3-Column Body ---
            body = tk.Frame(self.root, bg="#0f172a", padx=10, pady=8)
            body.pack(fill=tk.BOTH, expand=True)

            # Left: Camera Feed
            left = tk.LabelFrame(body, text="Live Camera Stream", fg="#f8fafc", bg="#1e293b", padx=8, pady=8)
            left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 8))
            self.cam_canvas = tk.Canvas(left, width=440, height=300, bg="#020617", highlightthickness=0)
            self.cam_canvas.pack(fill=tk.BOTH, expand=True)
            cam_bar = tk.Frame(left, bg="#1e293b", pady=6)
            cam_bar.pack(fill=tk.X)
            for cid in ("cam0", "cam1", "stereo_sbs"):
                tk.Radiobutton(
                    cam_bar, text=cid, variable=self.cam_var, value=cid,
                    fg="#e2e8f0", bg="#1e293b", selectcolor="#0f172a", command=self._restart_video
                ).pack(side=tk.LEFT)
            tk.Button(cam_bar, text="Save Snapshot", command=self._save_snapshot).pack(side=tk.RIGHT, padx=4)
            tk.Button(cam_bar, text="Mirror on LCD", command=self._mirror_on_lcd).pack(side=tk.RIGHT, padx=4)

            # Center: Motion, Display & Audio Tabs
            mid = ttk.Notebook(body)
            mid.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 8))

            # Tab 1: Motion
            t_mot = tk.Frame(mid, bg="#1e293b", padx=10, pady=10)
            mid.add(t_mot, text="Pan / Tilt")
            tk.Label(t_mot, text="Pan (-168° .. +168°)", fg="#e2e8f0", bg="#1e293b").pack(anchor=tk.W)
            tk.Scale(t_mot, from_=-168, to=168, orient=tk.HORIZONTAL, variable=self.pan_var, command=lambda _: self._send_pose()).pack(fill=tk.X)
            tk.Label(t_mot, text="Tilt (-60° down .. +35° up)", fg="#e2e8f0", bg="#1e293b").pack(anchor=tk.W, pady=(8, 0))
            tk.Scale(t_mot, from_=-60, to=35, orient=tk.HORIZONTAL, variable=self.tilt_var, command=lambda _: self._send_pose()).pack(fill=tk.X)
            mbtns = tk.Frame(t_mot, bg="#1e293b", pady=10)
            mbtns.pack(fill=tk.X)
            tk.Button(mbtns, text="Park (0,0)", command=lambda: self._safe_call(lambda h: h.park())).pack(side=tk.LEFT, padx=3)
            tk.Button(mbtns, text="Compliant", command=lambda: self._safe_call(lambda h: h.set_motion_mode("compliant"))).pack(side=tk.LEFT, padx=3)
            tk.Button(mbtns, text="Torque Off", command=lambda: self._safe_call(lambda h: h.set_motion_mode("torque_off"))).pack(side=tk.LEFT, padx=3)
            tk.Button(mbtns, text="STOP", bg="#dc2626", fg="white", command=lambda: self._safe_call(lambda h: h.stop_motion())).pack(side=tk.RIGHT, padx=3)

            # Tab 2: Display (Face / Text / Image / Animation)
            t_disp = tk.Frame(mid, bg="#1e293b", padx=10, pady=10)
            mid.add(t_disp, text="LCD Display")
            tk.Label(t_disp, text="Face Expression:", fg="#e2e8f0", bg="#1e293b").pack(anchor=tk.W)
            ef = tk.Frame(t_disp, bg="#1e293b", pady=4)
            ef.pack(fill=tk.X)
            for expr in ("neutral", "happy", "curious", "listening", "thinking", "sleeping"):
                tk.Button(ef, text=expr, command=lambda e=expr: self._safe_call(lambda h: h.show_face(e))).pack(side=tk.LEFT, padx=2)
            tk.Label(t_disp, text="Display Text:", fg="#e2e8f0", bg="#1e293b").pack(anchor=tk.W, pady=(10, 0))
            tk.Entry(t_disp, textvariable=self.text_var).pack(fill=tk.X, pady=4)
            tk.Button(t_disp, text="Send Text to LCD", command=lambda: self._safe_call(lambda h: h.show_text(self.text_var.get(), title="CotBot"))).pack(anchor=tk.W)
            tk.Button(t_disp, text="Upload & Display Image...", command=self._upload_image).pack(anchor=tk.W, pady=(10, 2))
            tk.Button(t_disp, text="Upload & Play Animation...", command=self._upload_animation).pack(anchor=tk.W, pady=2)

            # Tab 3: Audio
            t_aud = tk.Frame(mid, bg="#1e293b", padx=10, pady=10)
            mid.add(t_aud, text="Audio")
            tk.Button(t_aud, text="Send & Play Test Chime", command=self._send_chime).pack(anchor=tk.W, pady=4)
            tk.Button(t_aud, text="Send & Play WAV File...", command=self._send_wav_file).pack(anchor=tk.W, pady=4)
            tk.Button(t_aud, text="Record Host Mic (3s) -> Head Speaker", command=self._record_and_send_mic).pack(anchor=tk.W, pady=4)
            tk.Button(t_aud, text="Stop Head Audio", command=lambda: self._safe_call(lambda h: h.stop_audio())).pack(anchor=tk.W, pady=8)

            # Right: Sensors (8x8 ToF Heatmap + Abstract IMU + Radar)
            right = tk.LabelFrame(body, text="Head Sensors (IMU / 8x8 ToF / Radar)", fg="#f8fafc", bg="#1e293b", padx=8, pady=8)
            right.pack(side=tk.LEFT, fill=tk.BOTH)
            self.tof_canvas = tk.Canvas(right, width=192, height=192, bg="#020617", highlightthickness=0)
            self.tof_canvas.pack(pady=4)
            imu_bar = tk.Frame(right, bg="#1e293b")
            imu_bar.pack(fill=tk.X, pady=4)
            tk.Label(imu_bar, text="IMU Mode:", fg="#e2e8f0", bg="#1e293b").pack(side=tk.LEFT)
            for m in ("raw", "processed", "both"):
                tk.Radiobutton(
                    imu_bar, text=m, variable=self.imu_mode_var, value=m,
                    fg="#e2e8f0", bg="#1e293b", selectcolor="#0f172a",
                    command=lambda mode=m: self._safe_call(lambda h: h.set_imu_mode(mode))
                ).pack(side=tk.LEFT)
            self.sensor_lbl = tk.Label(right, text="Not connected", fg="#cbd5e1", bg="#0f172a", justify=tk.LEFT, anchor="nw", width=44, height=10, padx=6, pady=6)
            self.sensor_lbl.pack(fill=tk.BOTH, expand=True, pady=4)

        def _safe_call(self, fn: Any) -> None:
            if self.head is None:
                return
            try:
                fn(self.head)
            except Exception as exc:
                messagebox.showerror("CotBot Command Error", str(exc))

        def _connect(self) -> None:
            self._disconnect()
            try:
                h = CotBotHead(self.url_var.get().strip(), token=self.tok_var.get().strip())
                h.connect(start_telemetry=True)
                self.head = h
                s = h.summary()
                self.status_var.set(f"{s['head_variant']} | role={s['role']} | IMU={s['imu_model']} ({s['imu_processing_source']})")
                self._restart_video()
            except Exception as exc:
                messagebox.showerror("Connection Failed", str(exc))

        def _disconnect(self) -> None:
            if self.video_reader is not None:
                self.video_reader.stop()
                self.video_reader = None
            if self.head is not None:
                self.head.close()
                self.head = None
            self.status_var.set("Disconnected")

        def _restart_video(self) -> None:
            if self.video_reader is not None:
                self.video_reader.stop()
                self.video_reader = None
            if self.head is not None:
                self.video_reader = self.head.open_video_stream(self.cam_var.get(), target_fps=12.0).start()

        def _send_pose(self) -> None:
            if self.head is not None:
                try:
                    self.head.look_at(pan_deg=self.pan_var.get(), tilt_deg=self.tilt_var.get())
                except Exception:
                    pass

        def _mirror_on_lcd(self) -> None:
            self._safe_call(lambda h: h.show_camera(self.cam_var.get(), mirror=True))

        def _save_snapshot(self) -> None:
            if self.head is None:
                return
            path = filedialog.asksaveasfilename(defaultextension=".jpg", filetypes=[("JPEG", "*.jpg")])
            if not path:
                return
            raw = self.head.capture_jpeg(self.cam_var.get() if self.cam_var.get() != "stereo_sbs" else "cam0")
            if isinstance(raw, bytes):
                Path(path).write_bytes(raw)

        def _upload_image(self) -> None:
            path = filedialog.askopenfilename(filetypes=[("Images", "*.png *.jpg *.jpeg *.webp")])
            if path:
                self._safe_call(lambda h: h.show_image_file(path))

        def _upload_animation(self) -> None:
            path = filedialog.askopenfilename(filetypes=[("Animations", "*.json *.gif *.apng *.mp4")])
            if path:
                self._safe_call(lambda h: h.play_animation_file(path))

        def _send_chime(self) -> None:
            if self.head is None:
                return
            wav = AudioStreamIO.generate_test_tone_wav(freq_hz=587.3, duration_s=0.4)
            self._safe_call(lambda h: (h.upload_file("audio", "gui_chime.wav", wav), h.client.play_audio("gui_chime.wav")))

        def _send_wav_file(self) -> None:
            path = filedialog.askopenfilename(filetypes=[("WAV Audio", "*.wav")])
            if path:
                self._safe_call(lambda h: h.play_audio_file(path))

        def _record_and_send_mic(self) -> None:
            if self.head is None:
                return
            def _worker() -> None:
                try:
                    wav = AudioStreamIO.record_mic_to_wav_bytes(duration_s=3.0)
                    assert self.head is not None
                    self.head.upload_file("audio", "host_mic.wav", wav)
                    self.head.client.play_audio("host_mic.wav")
                except Exception as exc:
                    self.root.after(0, lambda: messagebox.showerror("Mic Error", str(exc)))
            threading.Thread(target=_worker, daemon=True).start()

        def _ui_poll(self) -> None:
            if not self._running:
                return
            if self.head is not None:
                snap = self.head.state.to_dict()
                # Render ToF 8x8 heatmap
                dists = snap.get("tof", {}).get("distance_mm", [])
                if len(dists) == 64:
                    self.tof_canvas.delete("all")
                    for idx, mm in enumerate(dists):
                        r, c = divmod(idx, 8)
                        color = tof_mm_to_hex_color(int(mm))
                        self.tof_canvas.create_rectangle(c * 24, r * 24, (c + 1) * 24, (r + 1) * 24, fill=color, outline="#0f172a")
                mot = snap.get("motion", {})
                rad = snap.get("radar", {})
                aud = snap.get("audio_telemetry", {})
                txt = (
                    f"{format_imu_summary(snap.get('imu'))}\n\n"
                    f"Motion: pan={mot.get('pan_deg', 0):.1f}° tilt={mot.get('tilt_deg', 0):.1f}° ({mot.get('mode')})\n"
                    f"Radar:  present={rad.get('present')} dist={rad.get('distance_cm')} cm\n"
                    f"Audio:  DOA={aud.get('doa_azimuth_deg')}° | VAD={aud.get('vad_active')} | {aud.get('rms_dbfs')} dBFS"
                )
                self.sensor_lbl.configure(text=txt)

            if self.video_reader is not None and pil_image_mod is not None and pil_tk_mod is not None:
                vf = self.video_reader.read(timeout_s=0.01)
                if vf is not None:
                    pil_img = None
                    if vf.image is not None:
                        pil_img = pil_image_mod.fromarray(vf.image[:, :, ::-1])
                    elif vf.jpeg_bytes:
                        pil_img = pil_image_mod.open(io.BytesIO(vf.jpeg_bytes))
                    if pil_img is not None:
                        pil_img = pil_img.resize((440, 300))
                        self._photo_ref = pil_tk_mod.PhotoImage(pil_img)
                        self.cam_canvas.create_image(0, 0, anchor=tk.NW, image=self._photo_ref)
            self.root.after(80, self._ui_poll)

        def _on_close(self) -> None:
            self._running = False
            self._disconnect()
            self.root.destroy()

    root = tk.Tk()
    CotBotDesktopApp(root)
    root.mainloop()


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="CotBot Cross-Platform Desktop GUI")
    parser.add_argument("--head", default=os.environ.get("COTBOT_HEAD_URL", "http://10.42.0.2:8080"))
    parser.add_argument("--token", default=os.environ.get("COTBOT_API_TOKEN"))
    args = parser.parse_args(argv)
    launch_gui(args.head, args.token)


if __name__ == "__main__":
    main()
