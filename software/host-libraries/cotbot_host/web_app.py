# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
"""Zero-dependency Cross-Platform Browser Web Console for CotBot Head (`cotbot-web`).

Exposes every CotBot Head capability (live MJPEG camera stream, pan/tilt, 8x8 ToF heatmap,
raw vs. processed IMU toggle, LCD face/text/image/animation/camera preview, browser mic &
WAV audio playback, file storage CRUD, and firmware self-test) in any modern web browser.
Runs on pure Python 3 stdlib `asyncio` — fast and lightweight on RPi 5, VENTUNO Q & Jetson.
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import json
import os
import signal
from typing import Any
from urllib.parse import parse_qs, urlsplit

from .audio import AudioStreamIO
from .session import CotBotHead

_INDEX_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>CotBot Head Web Console</title>
<style>
  :root { --bg:#0b1120; --card:#111827; --border:#1f2937; --fg:#f1f5f9; --muted:#94a3b8; --accent:#38bdf8; --ok:#22c55e; --warn:#f59e0b; --err:#ef4444; }
  * { box-sizing:border-box; }
  body { margin:0; font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif; background:var(--bg); color:var(--fg); }
  header { display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:10px; padding:12px 18px; background:#0f172a; border-bottom:1px solid var(--border); }
  header h1 { margin:0; font-size:1.1rem; letter-spacing:0.02em; }
  .pills { display:flex; flex-wrap:wrap; gap:8px; }
  .pill { font-size:0.78rem; padding:4px 10px; border-radius:999px; background:#1e293b; border:1px solid #334155; color:#cbd5e1; }
  .pill.ok { border-color:var(--ok); color:#86efac; }
  .pill.warn { border-color:var(--warn); color:#fde68a; }
  main { display:grid; grid-template-columns:repeat(auto-fit,minmax(340px,1fr)); gap:14px; padding:14px; max-width:1600px; margin:0 auto; }
  .card { background:var(--card); border:1px solid var(--border); border-radius:12px; padding:14px; display:flex; flex-direction:column; gap:10px; }
  .card h2 { margin:0; font-size:0.95rem; color:var(--accent); text-transform:uppercase; letter-spacing:0.06em; }
  .row { display:flex; flex-wrap:wrap; gap:8px; align-items:center; }
  button { background:#1e293b; color:var(--fg); border:1px solid #334155; border-radius:8px; padding:6px 12px; cursor:pointer; font-size:0.85rem; }
  button:hover { border-color:var(--accent); }
  button.primary { background:#0284c7; border-color:#0284c7; }
  button.danger { background:#b91c1c; border-color:#b91c1c; }
  input[type=text], select { background:#0f172a; color:var(--fg); border:1px solid #334155; border-radius:8px; padding:6px 10px; font-size:0.85rem; flex:1; }
  input[type=range] { width:100%; }
  #camImg { width:100%; max-height:280px; object-fit:contain; background:#020617; border-radius:8px; border:1px solid var(--border); }
  canvas#tof { width:192px; height:192px; border-radius:8px; border:1px solid var(--border); background:#020617; image-rendering:pixelated; }
  pre { margin:0; padding:10px; border-radius:8px; background:#020617; border:1px solid var(--border); font-size:0.78rem; color:#cbd5e1; overflow:auto; max-height:200px; }
  .toast { position:fixed; bottom:16px; right:16px; background:#0f172a; border:1px solid var(--accent); color:var(--fg); padding:8px 14px; border-radius:8px; font-size:0.85rem; display:none; }
</style>
</head>
<body>
<header>
  <h1>CotBot Head Web Console</h1>
  <div class="pills">
    <span id="pVariant" class="pill">Connecting...</span>
    <span id="pRole" class="pill">role: -</span>
    <span id="pImu" class="pill">IMU: -</span>
    <span id="pCaps" class="pill">caps: -</span>
  </div>
</header>
<main>
  <section class="card">
    <h2>Live Camera Stream</h2>
    <img id="camImg" src="/api/stream.mjpeg?cam=cam0" alt="CotBot camera stream"/>
    <div class="row">
      <select id="camSel" onchange="switchCam()">
        <option value="cam0">cam0 (Primary / Left)</option>
        <option value="cam1">cam1 (Right Stereo)</option>
        <option value="stereo_sbs">stereo_sbs (Side-by-Side)</option>
      </select>
      <button onclick="api('/api/display/camera',{source:camSel.value,mirror:true})">Show on Head LCD</button>
      <a id="snapLink" href="/api/snapshot?cam=cam0" download="cotbot_snapshot.jpg"><button type="button">Snapshot</button></a>
    </div>
    <div class="row">
      <select id="resSel">
        <option value="640x480@60">640×480 @ 60 fps</option>
        <option value="1280x720@30" selected>1280×720 @ 30 fps</option>
        <option value="1920x1080@30">1920×1080 @ 30 fps</option>
      </select>
      <button class="primary" onclick="applyCamCfg()">Apply Video Preset</button>
    </div>
  </section>

  <section class="card">
    <h2>Pan / Tilt &amp; Choreography</h2>
    <label>Pan: <strong id="panVal">0</strong>°</label>
    <input id="panRange" type="range" min="-168" max="168" value="0" oninput="panVal.textContent=this.value" onchange="sendPose()"/>
    <label>Tilt: <strong id="tiltVal">0</strong>°</label>
    <input id="tiltRange" type="range" min="-60" max="35" value="0" oninput="tiltVal.textContent=this.value" onchange="sendPose()"/>
    <div class="row">
      <button onclick="api('/api/motion/mode',{mode:'park'})">Park (0,0)</button>
      <button onclick="api('/api/motion/mode',{mode:'compliant'})">Compliant</button>
      <button onclick="api('/api/motion/mode',{mode:'torque_off'})">Torque Off</button>
      <button class="primary" onclick="playQuickNod()">Play Nod</button>
      <button class="danger" onclick="api('/api/motion/stop',{})">STOP</button>
    </div>
    <pre id="motionOut">{}</pre>
  </section>

  <section class="card">
    <h2>DSI LCD Display</h2>
    <div class="row">
      <button onclick="api('/api/display/face',{expression:'neutral'})">Neutral</button>
      <button onclick="api('/api/display/face',{expression:'happy'})">Happy</button>
      <button onclick="api('/api/display/face',{expression:'curious'})">Curious</button>
      <button onclick="api('/api/display/face',{expression:'listening'})">Listening</button>
      <button onclick="api('/api/display/face',{expression:'thinking'})">Thinking</button>
      <button onclick="api('/api/display/face',{expression:'sleeping'})">Sleep</button>
    </div>
    <div class="row">
      <input id="lcdText" type="text" value="Hello from CotBot Web Console!"/>
      <button class="primary" onclick="api('/api/display/text',{title:'CotBot',body:lcdText.value})">Send Text</button>
    </div>
    <div class="row">
      <label style="font-size:0.8rem;color:var(--muted)">Image:<input type="file" accept="image/*" onchange="uploadDisplay(this,'image')"/></label>
      <label style="font-size:0.8rem;color:var(--muted)">Anim:<input type="file" accept=".json,.gif,.apng,.mp4" onchange="uploadDisplay(this,'animation')"/></label>
    </div>
    <div class="row">
      <label style="font-size:0.8rem">Brightness:</label>
      <input type="range" min="0" max="100" value="85" style="max-width:160px" onchange="api('/api/display/hud',{brightness_pct:+this.value})"/>
    </div>
  </section>

  <section class="card">
    <h2>Sensors: Abstract IMU &amp; 8×8 ToF</h2>
    <div class="row">
      <canvas id="tof" width="192" height="192"></canvas>
      <div style="flex:1;min-width:180px;display:flex;flex-direction:column;gap:8px">
        <div class="row">
          <button onclick="api('/api/sensors/imu-mode',{imu_mode:'raw'})">Raw</button>
          <button onclick="api('/api/sensors/imu-mode',{imu_mode:'processed'})">Processed</button>
          <button onclick="api('/api/sensors/imu-mode',{imu_mode:'both'})">Both</button>
        </div>
        <pre id="imuOut">waiting...</pre>
        <pre id="radarOut">radar...</pre>
      </div>
    </div>
  </section>

  <section class="card">
    <h2>Audio (Speaker &amp; Browser Mic)</h2>
    <div class="row">
      <button class="primary" onclick="api('/api/audio/chime',{})">Play Test Chime</button>
      <button id="micBtn" onclick="recordBrowserMic()">Record Browser Mic (2s) → Head</button>
      <button class="danger" onclick="api('/api/audio/stop',{})">Stop Audio</button>
    </div>
    <div class="row">
      <label style="font-size:0.8rem;color:var(--muted)">Send WAV:<input type="file" accept=".wav,audio/wav" onchange="uploadAudio(this)"/></label>
    </div>
    <pre id="audioOut">{}</pre>
  </section>

  <section class="card">
    <h2>Storage &amp; Firmware Diagnostics</h2>
    <div class="row">
      <select id="nsSel" onchange="refreshFiles()">
        <option value="images">images</option>
        <option value="animations">animations</option>
        <option value="audio">audio</option>
        <option value="motions">motions</option>
        <option value="calibration">calibration</option>
      </select>
      <button onclick="refreshFiles()">Refresh</button>
      <button class="primary" onclick="runSelfTest()">Run Firmware Self-Test</button>
    </div>
    <pre id="filesOut">[]</pre>
    <pre id="testOut">Click "Run Firmware Self-Test" to verify head subsystems.</pre>
  </section>
</main>
<div id="toast" class="toast"></div>
<script>
function notify(msg){const t=document.getElementById('toast');t.textContent=msg;t.style.display='block';setTimeout(()=>t.style.display='none',2600);}
async function api(url, body){
  const r = await fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
  const j = await r.json();
  if(!r.ok){notify('Error: '+(j.message||r.status));} else {notify('OK: '+url);}
  return j;
}
function switchCam(){
  const c = camSel.value;
  camImg.src = '/api/stream.mjpeg?cam='+encodeURIComponent(c)+'&t='+Date.now();
  snapLink.href = '/api/snapshot?cam='+encodeURIComponent(c);
}
function applyCamCfg(){
  const [wh,fps] = resSel.value.split('@');
  const [w,h] = wh.split('x').map(Number);
  api('/api/camera/config',{camera:camSel.value,width:w,height:h,fps:Number(fps)});
}
function sendPose(){ api('/api/motion/target',{pan_deg:+panRange.value,tilt_deg:+tiltRange.value}); }
function playQuickNod(){
  api('/api/motion/play',{keyframes:[
    {t_ms:0,pan_deg:0,tilt_deg:-12,expression:'happy'},
    {t_ms:260,pan_deg:0,tilt_deg:6},
    {t_ms:520,pan_deg:0,tilt_deg:0,expression:'neutral'}
  ]});
}
function fileToB64(file){return new Promise((res,rej)=>{const r=new FileReader();r.onload=()=>res(r.result.split(',')[1]);r.onerror=rej;r.readAsDataURL(file);});}
async function uploadDisplay(inp, kind){
  const f = inp.files[0]; if(!f) return;
  const b64 = await fileToB64(f);
  await api(kind==='image'?'/api/display/upload-image':'/api/display/upload-animation',{name:f.name,data_b64:b64});
  refreshFiles();
}
async function uploadAudio(inp){
  const f = inp.files[0]; if(!f) return;
  const b64 = await fileToB64(f);
  await api('/api/audio/upload-play',{name:f.name,data_b64:b64});
  refreshFiles();
}
async function recordBrowserMic(){
  if(!navigator.mediaDevices){notify('Mic API unavailable in insecure context');return;}
  try{
    const stream = await navigator.mediaDevices.getUserMedia({audio:true});
    const ctx = new (window.AudioContext||window.webkitAudioContext)({sampleRate:16000});
    const src = ctx.createMediaStreamSource(stream);
    const proc = ctx.createScriptProcessor(4096,1,1);
    const chunks=[];
    proc.onaudioprocess = e => chunks.push(new Float32Array(e.inputBuffer.getChannelData(0)));
    src.connect(proc); proc.connect(ctx.destination);
    micBtn.textContent='Recording 2s...';
    await new Promise(r=>setTimeout(r,2000));
    proc.disconnect(); src.disconnect(); stream.getTracks().forEach(t=>t.stop()); ctx.close();
    micBtn.textContent='Record Browser Mic (2s) → Head';
    const total = chunks.reduce((s,c)=>s+c.length,0);
    const buf = new ArrayBuffer(44+total*2), v = new DataView(buf);
    const ws=(o,s)=>{for(let i=0;i<s.length;i++)v.setUint8(o+i,s.charCodeAt(i));};
    ws(0,'RIFF');v.setUint32(4,36+total*2,true);ws(8,'WAVEfmt ');v.setUint32(16,16,true);
    v.setUint16(20,1,true);v.setUint16(22,1,true);v.setUint32(24,16000,true);v.setUint32(28,32000,true);
    v.setUint16(32,2,true);v.setUint16(34,16,true);ws(36,'data');v.setUint32(40,total*2,true);
    let off=44; for(const c of chunks){for(let i=0;i<c.length;i++){const s=Math.max(-1,Math.min(1,c[i]));v.setInt16(off,s*32767,true);off+=2;}}
    const b64 = btoa(String.fromCharCode(...new Uint8Array(buf)));
    await api('/api/audio/upload-play',{name:'browser_mic.wav',data_b64:b64});
  }catch(e){notify('Mic error: '+e);}
}
function drawTof(dists){
  const ctx = tof.getContext('2d');
  if(!dists || dists.length!==64) return;
  for(let i=0;i<64;i++){
    const r=Math.floor(i/8), c=i%8;
    const n=Math.max(0,Math.min(1,(dists[i]-150)/2350));
    ctx.fillStyle=`rgb(${Math.round(255*(1-n))},${Math.round(180*(1-Math.abs(2*n-1)))},${Math.round(255*n)})`;
    ctx.fillRect(c*24,r*24,23,23);
  }
}
async function pollState(){
  try{
    const r = await fetch('/api/state');
    if(!r.ok) return;
    const s = await r.json();
    pVariant.textContent = (s.head_variant||'head') + (s.connected?' (ONLINE)':' (OFFLINE)');
    pVariant.className = 'pill ' + (s.connected?'ok':'warn');
    pRole.textContent = 'role: ' + (s.role||'-');
    const ic = (s.capabilities && s.capabilities.sensors && s.capabilities.sensors.imu) || {};
    pImu.textContent = 'IMU: ' + (ic.model||'-') + ' [' + (ic.processing_source||'none') + ']';
    pImu.className = 'pill ' + (ic.processing_source==='none'?'warn':'ok');
    const st = s.capabilities && s.capabilities.stereo && s.capabilities.stereo.supported;
    const can = s.capabilities && s.capabilities.sensors && s.capabilities.sensors.can_fd;
    pCaps.textContent = (st?'Stereo':'Single-Cam') + (can?' + CAN-FD':'');
    motionOut.textContent = JSON.stringify(s.motion||{}, null, 2);
    imuOut.textContent = JSON.stringify(s.imu||{}, null, 2);
    radarOut.textContent = JSON.stringify({radar:s.radar, audio_doa:s.audio_telemetry}, null, 2);
    audioOut.textContent = JSON.stringify(s.audio||{}, null, 2);
    if(s.tof && s.tof.distance_mm) drawTof(s.tof.distance_mm);
  }catch(_){}
}
async function refreshFiles(){
  const r = await fetch('/api/storage/'+nsSel.value);
  filesOut.textContent = JSON.stringify(await r.json(), null, 2);
}
async function runSelfTest(){
  testOut.textContent = 'Running firmware feature self-test...';
  const r = await fetch('/api/selftest',{method:'POST'});
  testOut.textContent = JSON.stringify(await r.json(), null, 2);
}
setInterval(pollState, 600);
pollState(); refreshFiles();
</script>
</body>
</html>
"""


class CotBotWebConsoleServer:
    """Asyncio Web Console exposing a full browser UI + MJPEG camera proxy to any CotBot Head."""

    def __init__(self, head: CotBotHead, *, host: str = "0.0.0.0", port: int = 8090):
        self.head = head
        self.host = host
        self.port = port
        self._server: asyncio.AbstractServer | None = None

    async def start(self) -> tuple[str, int]:
        self._server = await asyncio.start_server(self._handle_conn, self.host, self.port)
        sock = self._server.sockets[0].getsockname()
        return str(sock[0]), int(sock[1])

    async def stop(self) -> None:
        if self._server is not None:
            self._server.close()
            await self._server.wait_closed()

    async def _handle_conn(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        try:
            line = await reader.readline()
            if not line:
                return
            parts = line.decode("latin-1").strip().split(" ")
            if len(parts) < 2:
                return
            method, raw_target = parts[0].upper(), parts[1]
            headers: dict[str, str] = {}
            while True:
                hline = await reader.readline()
                if not hline or hline in (b"\r\n", b"\n"):
                    break
                if b":" in hline:
                    k, v = hline.decode("latin-1").split(":", 1)
                    headers[k.strip().lower()] = v.strip()

            parsed = urlsplit(raw_target)
            path = parsed.path
            query = {k: v[-1] for k, v in parse_qs(parsed.query).items()}
            clen = int(headers.get("content-length", "0"))
            body = await reader.readexactly(clen) if clen > 0 else b""

            if method == "GET" and path == "/api/stream.mjpeg":
                await self._stream_mjpeg(writer, query.get("cam", "cam0"))
                return

            status, ctype, payload = await asyncio.to_thread(self._dispatch, method, path, query, body)
            head = (
                f"HTTP/1.1 {status} {'OK' if status < 400 else 'ERROR'}\r\n"
                f"Content-Type: {ctype}\r\n"
                f"Content-Length: {len(payload)}\r\n"
                "Cache-Control: no-store\r\n"
                "Connection: close\r\n\r\n"
            ).encode("ascii")
            writer.write(head + payload)
            await writer.drain()
        except (asyncio.IncompleteReadError, ConnectionError):
            pass
        finally:
            try:
                writer.close()
                await writer.wait_closed()
            except Exception:
                pass

    async def _stream_mjpeg(self, writer: asyncio.StreamWriter, cam_id: str) -> None:
        writer.write(
            b"HTTP/1.1 200 OK\r\n"
            b"Content-Type: multipart/x-mixed-replace; boundary=frame\r\n"
            b"Cache-Control: no-store\r\n\r\n"
        )
        await writer.drain()
        snap_cam = "cam0" if cam_id == "stereo_sbs" else cam_id
        for _ in range(1200):
            try:
                raw = await asyncio.to_thread(self.head.capture_jpeg, snap_cam)
                if isinstance(raw, bytes):
                    part = (
                        b"--frame\r\n"
                        b"Content-Type: image/jpeg\r\n"
                        + f"Content-Length: {len(raw)}\r\n\r\n".encode("ascii")
                        + raw
                        + b"\r\n"
                    )
                    writer.write(part)
                    await writer.drain()
            except Exception:
                break
            await asyncio.sleep(0.1)

    def _json(self, status: int, obj: Any) -> tuple[int, str, bytes]:
        return status, "application/json", json.dumps(obj).encode("utf-8")

    def _dispatch(self, method: str, path: str, query: dict[str, str], body: bytes) -> tuple[int, str, bytes]:
        h = self.head
        try:
            if method == "GET" and path in ("/", "/index.html"):
                return 200, "text/html; charset=utf-8", _INDEX_HTML.encode("utf-8")
            if method == "GET" and path == "/api/state":
                h.refresh_sensors()
                return self._json(200, h.state.to_dict())
            if method == "GET" and path == "/api/snapshot":
                cam = query.get("cam", "cam0")
                raw = h.capture_jpeg("cam0" if cam == "stereo_sbs" else cam)
                if isinstance(raw, bytes):
                    return 200, "image/jpeg", raw
                return self._json(200, raw)
            if method == "POST" and path == "/api/motion/target":
                d = json.loads(body or b"{}")
                return self._json(200, h.look_at(d.get("pan_deg"), d.get("tilt_deg")))
            if method == "POST" and path == "/api/motion/mode":
                d = json.loads(body or b"{}")
                return self._json(200, h.set_motion_mode(d["mode"]))
            if method == "POST" and path == "/api/motion/stop":
                return self._json(200, h.stop_motion())
            if method == "POST" and path == "/api/motion/play":
                d = json.loads(body or b"{}")
                return self._json(200, h.play_motion(asset=d.get("asset"), keyframes=d.get("keyframes"), loop=bool(d.get("loop", False))))
            if method == "POST" and path == "/api/display/face":
                d = json.loads(body or b"{}")
                return self._json(200, h.show_face(d.get("expression", "neutral"), gaze_x=float(d.get("gaze_x", 0.0)), gaze_y=float(d.get("gaze_y", 0.0))))
            if method == "POST" and path == "/api/display/text":
                d = json.loads(body or b"{}")
                return self._json(200, h.show_text(d.get("body", ""), title=d.get("title"), layer=d.get("layer", "base")))
            if method == "POST" and path == "/api/display/camera":
                d = json.loads(body or b"{}")
                return self._json(200, h.show_camera(d.get("source", "cam0"), mirror=bool(d.get("mirror", True))))
            if method == "POST" and path == "/api/display/hud":
                d = json.loads(body or b"{}")
                return self._json(200, h.set_hud(show_hud=d.get("show_hud"), brightness_pct=d.get("brightness_pct"), power_on=d.get("power_on")))
            if method == "POST" and path == "/api/display/upload-image":
                d = json.loads(body or b"{}")
                raw = base64.b64decode(d["data_b64"])
                h.upload_file("images", d["name"], raw)
                return self._json(200, h.client.display_image(asset=d["name"]))
            if method == "POST" and path == "/api/display/upload-animation":
                d = json.loads(body or b"{}")
                raw = base64.b64decode(d["data_b64"])
                h.upload_file("animations", d["name"], raw)
                return self._json(200, h.client.display_animation(d["name"]))
            if method == "POST" and path == "/api/camera/config":
                d = json.loads(body or b"{}")
                return self._json(200, h.configure_camera(**d))
            if method == "POST" and path == "/api/sensors/imu-mode":
                d = json.loads(body or b"{}")
                return self._json(200, h.set_imu_mode(d["imu_mode"]))
            if method == "POST" and path == "/api/audio/chime":
                wav = AudioStreamIO.generate_test_tone_wav()
                h.upload_file("audio", "web_chime.wav", wav)
                return self._json(200, h.client.play_audio("web_chime.wav"))
            if method == "POST" and path == "/api/audio/upload-play":
                d = json.loads(body or b"{}")
                raw = base64.b64decode(d["data_b64"])
                h.upload_file("audio", d["name"], raw)
                return self._json(200, h.client.play_audio(d["name"]))
            if method == "POST" and path == "/api/audio/stop":
                return self._json(200, h.stop_audio())
            if path.startswith("/api/storage/"):
                segs = path[len("/api/storage/"):].split("/")
                if len(segs) == 1 and method == "GET":
                    return self._json(200, {"namespace": segs[0], "files": h.list_files(segs[0])})
                if len(segs) == 2 and method == "PUT":
                    return self._json(201, h.upload_file(segs[0], segs[1], body))
                if len(segs) == 2 and method == "DELETE":
                    return self._json(200, h.delete_file(segs[0], segs[1]))
            if method == "POST" and path == "/api/selftest":
                from .cli import run_firmware_selftest
                return self._json(200, run_firmware_selftest(h))
            return self._json(404, {"ok": False, "message": f"Unknown route {method} {path}"})
        except Exception as exc:
            return self._json(400, {"ok": False, "message": str(exc)})


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="CotBot Browser Web Console")
    parser.add_argument("--head", default=os.environ.get("COTBOT_HEAD_URL", "http://10.42.0.2:8080"))
    parser.add_argument("--token", default=os.environ.get("COTBOT_API_TOKEN"))
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=8090)
    args = parser.parse_args(argv)

    head = CotBotHead(args.head, token=args.token)
    head.connect(start_telemetry=True)
    web = CotBotWebConsoleServer(head, host=args.host, port=args.port)

    async def _run() -> None:
        h, p = await web.start()
        print(f"CotBot Browser Web Console listening on http://{h}:{p} -> head {args.head}", flush=True)
        stop_evt = asyncio.Event()
        loop = asyncio.get_running_loop()
        for sig in (signal.SIGINT, signal.SIGTERM):
            try:
                loop.add_signal_handler(sig, stop_evt.set)
            except NotImplementedError:
                pass
        await stop_evt.wait()
        await web.stop()
        head.close()

    asyncio.run(_run())


if __name__ == "__main__":
    main()
