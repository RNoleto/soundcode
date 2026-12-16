"""Renderizador 9:16 (1080x1920 @ 30fps) via Chrome Headless CDP + FFmpeg (zero dependências externas)."""

import base64
import hashlib
import json
import os
import socket
import struct
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path
from PIL import Image

sys.path.insert(0, r"D:\Documents\DevNoleto-YouTube-Studio\_studio\scripts")
from studio_env import find_browser_executable, get_ffmpeg  # noqa: E402

FFMPEG = get_ffmpeg()
CHROME = find_browser_executable()
ENGINE_DIR = Path(__file__).resolve().parent


class MiniCDP:
    """Cliente WebSocket RFC 6455 mínimo para Chrome DevTools Protocol sobre 127.0.0.1."""

    def __init__(self, ws_url: str):
        assert ws_url.startswith("ws://")
        rest = ws_url[5:]
        host_port, path = rest.split("/", 1)
        host, port = host_port.split(":")
        self.sock = socket.create_connection((host, int(port)), timeout=30)
        self.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        key = base64.b64encode(os.urandom(16)).decode("ascii")
        req = (
            f"GET /{path} HTTP/1.1\r\n"
            f"Host: {host_port}\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            "Sec-WebSocket-Version: 13\r\n\r\n"
        )
        self.sock.sendall(req.encode("ascii"))
        buf = b""
        while b"\r\n\r\n" not in buf:
            buf += self.sock.recv(4096)
        self._buf = buf.split(b"\r\n\r\n", 1)[1]
        self._id = 0

    def _read_exact(self, n: int) -> bytes:
        while len(self._buf) < n:
            chunk = self.sock.recv(65536)
            if not chunk:
                raise ConnectionError("WebSocket fechado pelo Chrome")
            self._buf += chunk
        out = self._buf[:n]
        self._buf = self._buf[n:]
        return out

    def _send_text(self, text: str):
        payload = text.encode("utf-8")
        mask = os.urandom(4)
        n = len(payload)
        header = bytearray([0x81])
        if n < 126:
            header.append(0x80 | n)
        elif n < 65536:
            header.append(0x80 | 126)
            header.extend(struct.pack("!H", n))
        else:
            header.append(0x80 | 127)
            header.extend(struct.pack("!Q", n))
        header.extend(mask)
        masked = bytes(b ^ mask[i & 3] for i, b in enumerate(payload))
        self.sock.sendall(bytes(header) + masked)

    def _recv_msg(self) -> str:
        while True:
            b1, b2 = self._read_exact(2)
            opcode = b1 & 0x0F
            length = b2 & 0x7F
            if length == 126:
                length = struct.unpack("!H", self._read_exact(2))[0]
            elif length == 127:
                length = struct.unpack("!Q", self._read_exact(8))[0]
            data = self._read_exact(length)
            if opcode == 0x8:
                raise ConnectionError("WebSocket close")
            if opcode == 0x9:
                # pong
                continue
            if opcode == 0x1:
                return data.decode("utf-8")

    def call(self, method: str, params: dict | None = None) -> dict:
        self._id += 1
        cid = self._id
        self._send_text(json.dumps({"id": cid, "method": method, "params": params or {}}))
        while True:
            msg = json.loads(self._recv_msg())
            if msg.get("id") == cid:
                if "error" in msg:
                    raise RuntimeError(f"CDP error {method}: {msg['error']}")
                return msg.get("result", {})

    def close(self):
        try:
            self.sock.close()
        except Exception:
            pass


def find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def render_song(song_dir: Path):
    # 1. Garantir clip.wav e audio_features.json
    subprocess.run([sys.executable, str(ENGINE_DIR / "extract_audio_features.py"), str(song_dir)], check=True)

    spec = json.loads((song_dir / "spec.json").read_text(encoding="utf-8"))
    audio = json.loads((song_dir / "audio_features.json").read_text(encoding="utf-8"))
    fps = int(spec["fps"])
    n_frames = int(audio["n_frames"])
    slug = spec["slug"]

    # 2. Montar HTML autocontido com dados embutidos
    tpl = (ENGINE_DIR / "renderer.html").read_text(encoding="utf-8")
    compiled_html = song_dir / "_compiled_renderer.html"
    compiled_html.write_text(
        tpl.replace("__SPEC_JSON__", json.dumps(spec, ensure_ascii=False))
           .replace("__AUDIO_JSON__", json.dumps(audio)),
        encoding="utf-8",
    )

    # 3. Subir Chrome headless com DevTools Protocol
    port = find_free_port()
    user_data = Path(tempfile.mkdtemp(prefix="lac_chrome_"))
    chrome_cmd = [
        str(CHROME),
        "--headless=new",
        f"--remote-debugging-port={port}",
        f"--user-data-dir={user_data}",
        "--window-size=1080,1920",
        "--force-device-scale-factor=1",
        "--hide-scrollbars",
        "--disable-gpu-sandbox",
        "--no-first-run",
        "--no-default-browser-check",
        compiled_html.as_uri(),
    ]
    chrome_proc = subprocess.Popen(chrome_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    ws_url = None
    for _ in range(50):
        try:
            tabs = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{port}/json", timeout=1).read().decode("utf-8"))
            for t in tabs:
                if t.get("type") == "page" and "webSocketDebuggerUrl" in t:
                    ws_url = t["webSocketDebuggerUrl"]
                    break
            if ws_url:
                break
        except Exception:
            time.sleep(0.15)
    if not ws_url:
        chrome_proc.kill()
        raise RuntimeError("Não foi possível conectar ao Chrome DevTools Protocol.")

    cdp = MiniCDP(ws_url)
    cdp.call("Emulation.setDeviceMetricsOverride", {
        "width": 1080, "height": 1920, "deviceScaleFactor": 1, "mobile": False
    })
    time.sleep(0.4)

    # 4. Abrir FFmpeg recebendo JPEGs em streaming via stdin + áudio clip.wav
    out_mp4 = song_dir / f"{slug}_code_9x16.mp4"
    clip_wav = song_dir / "clip.wav"
    ff_cmd = [
        FFMPEG, "-y",
        "-f", "image2pipe", "-vcodec", "mjpeg", "-framerate", str(fps), "-i", "-",
        "-i", str(clip_wav),
        "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "256k",
        "-shortest",
        str(out_mp4),
    ]
    ff_proc = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

    preview_indices = {
        int(n_frames * 0.11),
        int(n_frames * 0.27),
        int(n_frames * 0.54),
        int(n_frames * 0.68),
        int(n_frames * 0.84),
        int(n_frames * 0.96),
    }
    saved_previews = []
    t0 = time.time()

    try:
        for f in range(n_frames):
            cdp.call("Runtime.evaluate", {"expression": f"window.renderFrame({f})"})
            shot = cdp.call("Page.captureScreenshot", {"format": "jpeg", "quality": 94})
            jpg = base64.b64decode(shot["data"])
            ff_proc.stdin.write(jpg)
            if f in preview_indices:
                pp = song_dir / f"_prev_{f:04d}.jpg"
                pp.write_bytes(jpg)
                saved_previews.append(pp)
            if f % 150 == 0 or f == n_frames - 1:
                dt = time.time() - t0
                fps_real = (f + 1) / max(0.01, dt)
                print(f"  [RENDER] frame {f + 1}/{n_frames} ({100 * (f + 1) / n_frames:.0f}% | {fps_real:.1f} fps)", flush=True)
    finally:
        ff_proc.stdin.close()
        stderr_out = ff_proc.stderr.read().decode("utf-8", errors="ignore")
        ff_proc.wait()
        cdp.close()
        chrome_proc.terminate()
        try:
            chrome_proc.wait(timeout=5)
        except Exception:
            chrome_proc.kill()

    if ff_proc.returncode != 0:
        raise RuntimeError(f"FFmpeg falhou: {stderr_out[-400:]}")

    # 5. Montar folha de revisão com os 6 frames-chave
    if saved_previews:
        saved_previews.sort()
        pw, ph = 270, 480
        sheet = Image.new("RGB", (len(saved_previews) * pw, ph), (8, 9, 14))
        for i, pp in enumerate(saved_previews):
            sheet.paste(Image.open(pp).convert("RGB").resize((pw, ph), Image.Resampling.BILINEAR), (i * pw, 0))
            pp.unlink(missing_ok=True)
        sheet_p = song_dir / f"preview_6frames_{slug}.jpg"
        sheet.save(sheet_p, "JPEG", quality=92)
        print(f"[OK] Preview 6 frames salvo em: {sheet_p}")

    compiled_html.unlink(missing_ok=True)
    print(f"[CONCLUIDO] {out_mp4} | {spec['duration']:.1f}s @ {fps}fps | {out_mp4.stat().st_size / (1024 * 1024):.1f} MB")


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(r"D:\Documents\Canal\lyrics-as-code\songs\audioslave_original_fire")
    render_song(target)
