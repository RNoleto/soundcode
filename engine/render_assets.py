"""Gerador oficial da Identidade Visual ORIGINAL SoundCode.dev (YouTube + Instagram) e Thumbnails (9:16 + 16:9).
Conceito: Studio Synth / Audio Plugin encontra IDE Moderna — Emblema { ılılı } (Chaves de Código Ciano + Equalizador Analógico Laranja/Âmbar).
"""

import base64
import html as html_lib
import json
import math
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path
from PIL import Image, ImageDraw

ENGINE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = ENGINE_DIR.parent
sys.path.insert(0, str(ENGINE_DIR))
from render_video import CHROME, MiniCDP, find_free_port  # noqa: E402


def render_html_to_image(html_content: str, width: int, height: int, out_path: Path, fmt: str = "png", quality: int = 94):
    """Renderiza HTML/SVG em nitidez nativa via Chrome Headless CDP."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    port = find_free_port()
    with tempfile.TemporaryDirectory() as tmp:
        html_file = Path(tmp) / "asset.html"
        html_file.write_text(html_content, encoding="utf-8")
        user_data = Path(tmp) / "profile"
        cmd = [
            CHROME,
            "--headless=new",
            "--disable-gpu-sandbox",
            "--no-sandbox",
            "--hide-scrollbars",
            f"--window-size={width},{height}",
            "--force-device-scale-factor=1",
            f"--remote-debugging-port={port}",
            f"--user-data-dir={user_data}",
            "about:blank",
        ]
        proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        cdp = None
        try:
            ws_url = None
            for _ in range(80):
                try:
                    with urllib.request.urlopen(f"http://127.0.0.1:{port}/json/list", timeout=1) as r:
                        tabs = json.loads(r.read().decode("utf-8"))
                        if tabs and "webSocketDebuggerUrl" in tabs[0]:
                            ws_url = tabs[0]["webSocketDebuggerUrl"]
                            break
                except Exception:
                    time.sleep(0.1)
            if not ws_url:
                raise RuntimeError("Chrome Headless não respondeu no CDP")

            cdp = MiniCDP(ws_url)
            cdp.call("Page.enable")
            cdp.call("Emulation.setDeviceMetricsOverride", {
                "width": width, "height": height, "deviceScaleFactor": 1, "mobile": False,
            })
            cdp.call("Page.navigate", {"url": html_file.resolve().as_uri()})
            time.sleep(0.55)
            cdp.call("Runtime.evaluate", {"expression": "document.fonts ? document.fonts.ready : Promise.resolve()", "awaitPromise": True})
            time.sleep(0.15)

            cap_params = {"format": "jpeg" if fmt == "jpeg" else "png", "fromSurface": True}
            if fmt == "jpeg":
                cap_params["quality"] = quality
            res = cdp.call("Page.captureScreenshot", cap_params)
            out_path.write_bytes(base64.b64decode(res["data"]))
        finally:
            if cdp:
                cdp.close()
            proc.terminate()
            try:
                proc.wait(timeout=3)
            except Exception:
                proc.kill()
    print(f"[OK] {out_path} ({width}x{height})")


# ==============================================================================
# EMBLEMA VETORIAL ORIGINAL: { ılılı } — Código (Ciano Elétrico) + Som (Laranja/Ouro Analógico)
# ==============================================================================
def svg_logo_mark(size_w: int = 340, size_h: int = 240, uid: str = "lg") -> str:
    return f"""<svg width="{size_w}" height="{size_h}" viewBox="0 0 340 240" fill="none" xmlns="http://www.w3.org/2000/svg" style="overflow:visible">
  <defs>
    <linearGradient id="{uid}_cyan" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#67F5FF"/>
      <stop offset="55%" stop-color="#00D9FF"/>
      <stop offset="100%" stop-color="#0095D9"/>
    </linearGradient>
    <linearGradient id="{uid}_sound" x1="0" y1="1" x2="1" y2="0">
      <stop offset="0%" stop-color="#FF5400"/>
      <stop offset="55%" stop-color="#FF8800"/>
      <stop offset="100%" stop-color="#FFD166"/>
    </linearGradient>
    <filter id="{uid}_glowC" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="8" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <filter id="{uid}_glowS" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="9" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>

  <!-- Left Code Curly Brace -->
  <path d="M88 26 C60 26 52 40 52 64 L52 88 C52 106 42 116 24 120 C42 124 52 134 52 152 L52 176 C52 200 60 214 88 214"
        stroke="url(#{uid}_cyan)" stroke-width="18" stroke-linecap="round" stroke-linejoin="round" filter="url(#{uid}_glowC)"/>

  <!-- Right Code Curly Brace -->
  <path d="M252 26 C280 26 288 40 288 64 L288 88 C288 106 298 116 316 120 C298 124 288 134 288 152 L288 176 C288 200 280 214 252 214"
        stroke="url(#{uid}_cyan)" stroke-width="18" stroke-linecap="round" stroke-linejoin="round" filter="url(#{uid}_glowC)"/>

  <!-- Center Studio Equalizer / Soundwave (5 precision rounded bars forming an acoustic pulse) -->
  <g filter="url(#{uid}_glowS)">
    <rect x="104" y="88"  width="18" height="64"  rx="9" fill="url(#{uid}_sound)"/>
    <rect x="132" y="54"  width="18" height="132" rx="9" fill="url(#{uid}_sound)"/>
    <rect x="161" y="28"  width="18" height="184" rx="9" fill="url(#{uid}_sound)"/>
    <rect x="190" y="64"  width="18" height="112" rx="9" fill="url(#{uid}_sound)"/>
    <rect x="218" y="96"  width="18" height="48"  rx="9" fill="url(#{uid}_sound)"/>
  </g>
</svg>"""


def svg_wave_gradient(n_bars: int, w: int, h: int, uid: str = "wv", seed: float = 1.2) -> str:
    step = w / n_bars
    bar_w = max(4, step * 0.56)
    rects = []
    for i in range(n_bars):
        p = i / max(1, n_bars - 1)
        env = math.sin(p * math.pi) * 0.55 + 0.45
        wave = 0.36 + 0.64 * abs(math.sin(i * 0.48 + seed) * math.cos(i * 0.21 - seed * 0.6))
        bh = max(h * 0.14, h * 0.94 * env * wave)
        y = (h - bh) / 2
        x = i * step
        rects.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar_w:.1f}" height="{bh:.1f}" rx="3" fill="url(#{uid}_g)"/>')
    return f"""<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" style="overflow:visible;filter:drop-shadow(0 0 12px rgba(255,120,0,0.45))">
  <defs>
    <linearGradient id="{uid}_g" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#00D9FF"/>
      <stop offset="48%" stop-color="#FF6B00"/>
      <stop offset="100%" stop-color="#FFD166"/>
    </linearGradient>
  </defs>
  {"".join(rects)}
</svg>"""


COMMON_CSS = """
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body {
    overflow: hidden;
    background: #060911;
    font-family: "Cascadia Code", "JetBrains Mono", "Consolas", "Courier New", monospace;
    color: #f0f6fc;
    -webkit-font-smoothing: antialiased;
  }
  .dot-matrix {
    position: absolute; inset: 0; pointer-events: none;
    background-image: radial-gradient(rgba(0, 217, 255, 0.14) 1.2px, transparent 1.2px);
    background-size: 32px 32px;
    mask-image: radial-gradient(circle at 50% 50%, rgba(0,0,0,0.85) 0%, rgba(0,0,0,0.18) 78%);
  }
  .vignette {
    position: absolute; inset: 0; pointer-events: none; z-index: 90;
    background:
      repeating-linear-gradient(0deg, rgba(255,255,255,0.014) 0px, rgba(255,255,255,0.014) 1px, transparent 1px, transparent 4px),
      radial-gradient(ellipse at center, transparent 48%, rgba(3, 5, 10, 0.78) 100%);
  }
  .tok-kw { color: #38bdf8; font-weight: 700; }
  .tok-fn { color: #ffd166; font-weight: 700; }
  .tok-str { color: #ff8800; }
  .tok-prop { color: #e2f1ff; }
  .tok-cmt { color: #4ade80; font-weight: 700; }
"""


# ==============================================================================
# 1. AVATAR / FOTO DE PERFIL OFICIAL (1080x1080 — YouTube + Instagram)
# ==============================================================================
def build_avatar_html() -> str:
    emblem = svg_logo_mark(540, 380, uid="av")
    return f"""<!DOCTYPE html><html><head><meta charset="UTF-8"/><style>
{COMMON_CSS}
body {{
  width: 1080px; height: 1080px; position: relative;
  display: flex; align-items: center; justify-content: center;
  background: radial-gradient(circle at 50% 42%, #111c33 0%, #090e1c 52%, #05070e 100%);
}}
.aura-cyan {{
  position: absolute; left: 80px; top: 140px; width: 520px; height: 520px; border-radius: 50%;
  background: radial-gradient(circle, rgba(0, 217, 255, 0.24), transparent 65%); filter: blur(22px);
}}
.aura-orange {{
  position: absolute; right: 110px; bottom: 160px; width: 520px; height: 520px; border-radius: 50%;
  background: radial-gradient(circle, rgba(255, 107, 0, 0.26), transparent 65%); filter: blur(22px);
}}
.ring-chassis {{
  position: absolute; width: 890px; height: 890px; border-radius: 50%;
  border: 3px solid rgba(0, 217, 255, 0.24);
  box-shadow: inset 0 0 80px rgba(0, 217, 255, 0.08), 0 0 90px rgba(255, 107, 0, 0.14);
}}
.ring-ticks {{
  position: absolute; width: 830px; height: 830px; border-radius: 50%;
  border: 2px dashed rgba(255, 136, 0, 0.26);
}}
.stack {{
  position: relative; z-index: 10; display: flex; flex-direction: column; align-items: center; gap: 28px;
  margin-top: 14px;
}}
.wordmark {{
  display: flex; align-items: baseline; font-size: 86px; font-weight: 900; letter-spacing: -2px;
  text-shadow: 0 12px 36px rgba(0,0,0,0.9);
}}
.w-sound {{ color: #ffffff; }}
.w-code {{ color: #00D9FF; text-shadow: 0 0 28px rgba(0, 217, 255, 0.55); }}
.w-dev {{
  font-size: 40px; font-weight: 800; color: #060911; background: linear-gradient(135deg, #FF7A00, #FFD166);
  padding: 5px 14px; border-radius: 10px; margin-left: 10px; letter-spacing: 0px;
  box-shadow: 0 0 28px rgba(255, 136, 0, 0.65); vertical-align: 8px;
}}
.telemetry {{
  font-size: 24px; letter-spacing: 5px; font-weight: 700; color: rgba(186, 214, 240, 0.72);
}}
</style></head><body>
  <div class="dot-matrix"></div>
  <div class="aura-cyan"></div>
  <div class="aura-orange"></div>
  <div class="ring-chassis"></div>
  <div class="ring-ticks"></div>
  <div class="stack">
    {emblem}
    <div class="wordmark"><span class="w-sound">Sound</span><span class="w-code">Code</span><span class="w-dev">.dev</span></div>
    <div class="telemetry">AUDIO // SYNTAX // LIVE</div>
  </div>
  <div class="vignette"></div>
</body></html>"""


# ==============================================================================
# 2. BANNER OFICIAL DO YOUTUBE (2560x1440 | Safe Area Central 1546x423)
# ==============================================================================
def build_yt_banner_html() -> str:
    emblem = svg_logo_mark(200, 142, uid="bn")
    wave = svg_wave_gradient(64, 720, 44, uid="bw", seed=3.1)
    return f"""<!DOCTYPE html><html><head><meta charset="UTF-8"/><style>
{COMMON_CSS}
body {{
  width: 2560px; height: 1440px; position: relative;
  background: radial-gradient(circle at 46% 50%, #101b32 0%, #080d1a 52%, #05070e 100%);
}}
.bg-lines {{
  position: absolute; inset: 0; pointer-events: none;
  background-image:
    linear-gradient(rgba(0, 217, 255, 0.04) 1px, transparent 1px),
    linear-gradient(90deg, rgba(0, 217, 255, 0.04) 1px, transparent 1px);
  background-size: 72px 72px;
}}
.glow-c {{
  position: absolute; left: 260px; top: 320px; width: 980px; height: 800px;
  background: radial-gradient(circle, rgba(0, 217, 255, 0.22), transparent 64%); filter: blur(26px);
}}
.glow-o {{
  position: absolute; right: 240px; top: 340px; width: 960px; height: 780px;
  background: radial-gradient(circle, rgba(255, 107, 0, 0.24), transparent 64%); filter: blur(26px);
}}
/* Strict YouTube Safe Area: 1546x423 centered */
.safe-zone {{
  position: absolute; left: 507px; top: 508px; width: 1546px; height: 423px;
  display: flex; align-items: center; justify-content: space-between; padding: 0 28px; z-index: 10;
}}
.left-col {{ display: flex; flex-direction: column; gap: 18px; }}
.brand-lockup {{ display: flex; align-items: center; gap: 26px; }}
.wm-wrap {{ display: flex; flex-direction: column; gap: 10px; }}
.wordmark {{
  display: flex; align-items: baseline; font-size: 98px; font-weight: 900; letter-spacing: -2.5px; line-height: 0.95;
}}
.w-sound {{ color: #ffffff; }}
.w-code {{ color: #00D9FF; text-shadow: 0 0 32px rgba(0, 217, 255, 0.55); }}
.w-dev {{
  font-size: 42px; font-weight: 900; color: #060911; background: linear-gradient(135deg, #FF7A00, #FFD166);
  padding: 6px 16px; border-radius: 10px; margin-left: 12px; letter-spacing: 0px;
  box-shadow: 0 0 26px rgba(255, 136, 0, 0.65); vertical-align: 10px;
}}
.tagline {{
  font-size: 24px; letter-spacing: 4.2px; color: #b6c8dc; font-weight: 700; white-space: nowrap;
}}
.tagline .hl {{ color: #FFD166; }}

/* Right Hardware Synth-IDE Rack Card */
.synth-card {{
  width: 540px;
  background: linear-gradient(180deg, #101728 0%, #090d18 100%);
  border: 2px solid rgba(0, 217, 255, 0.34);
  border-top: 5px solid #FF7A00;
  border-radius: 16px; overflow: hidden;
  transform: perspective(900px) rotateY(-8deg) rotateZ(1.2deg);
  box-shadow: 0 30px 90px rgba(0,0,0,0.88), 0 0 55px rgba(0, 217, 255, 0.16);
}}
.sc-head {{
  display: flex; align-items: center; justify-content: space-between;
  padding: 13px 22px; background: rgba(0, 217, 255, 0.08);
  border-bottom: 1px solid rgba(0, 217, 255, 0.18);
  font-size: 18px; font-weight: 800; letter-spacing: 1.5px; color: #7ee8ff;
}}
.leds {{ display: flex; gap: 8px; align-items: center; }}
.led {{ width: 11px; height: 11px; border-radius: 50%; }}
.sc-body {{ padding: 20px 24px 18px; font-size: 23px; line-height: 39px; white-space: pre; }}
.sc-foot {{
  display: flex; align-items: center; justify-content: space-between;
  padding: 11px 22px; background: rgba(255, 122, 0, 0.12);
  border-top: 1px solid rgba(255, 122, 0, 0.28);
  font-size: 17px; font-weight: 800; letter-spacing: 1.8px; color: #FFD166;
}}
</style></head><body>
  <div class="bg-lines"></div>
  <div class="dot-matrix"></div>
  <div class="glow-c"></div>
  <div class="glow-o"></div>
  <div class="safe-zone">
    <div class="left-col">
      <div class="brand-lockup">
        {emblem}
        <div class="wm-wrap">
          <div class="wordmark"><span class="w-sound">Sound</span><span class="w-code">Code</span><span class="w-dev">.dev</span></div>
          <div class="tagline">WHERE <span class="hl">MUSIC</span> COMPILES TO <span style="color:#00D9FF">LIVE CODE</span></div>
        </div>
      </div>
      <div style="margin-left:8px">{wave}</div>
    </div>

    <div class="synth-card">
      <div class="sc-head">
        <div class="leds">
          <span class="led" style="background:#FF6B00;box-shadow:0 0 10px #FF6B00"></span>
          <span class="led" style="background:#FFD166"></span>
          <span class="led" style="background:#00D9FF;box-shadow:0 0 10px #00D9FF"></span>
          <span style="margin-left:6px">STUDIO.JS</span>
        </div>
        <span>48kHz · 30FPS</span>
      </div>
      <div class="sc-body"><span class="tok-kw">const</span> <span class="tok-prop">track</span> = <span class="tok-fn">compile</span>(<span class="tok-str">"ROCK_METAL"</span>);
<span class="tok-kw">await</span> <span class="tok-prop">track</span>.<span class="tok-fn">sync</span>({{ <span class="tok-prop">riffs</span>: <span class="tok-str">true</span> }});
<span class="tok-cmt">// lyrics compiled to live code</span>
<span class="tok-kw">export</span> <span class="tok-prop">volume</span> = <span class="tok-fn">Infinity</span>;</div>
      <div class="sc-foot"><span>● SIGNAL LIVE</span><span>YT SHORTS · IG REELS</span></div>
    </div>
  </div>
  <div class="vignette"></div>
</body></html>"""


# ==============================================================================
# 3. CAPAS DE DESTAQUES DO INSTAGRAM (5 Ícones Vetoriais Originais — 1080x1920)
# ==============================================================================
HIGHLIGHT_SVGS = {
    "rock": """<svg width="240" height="190" viewBox="0 0 240 190" fill="none">
      <path d="M58 26 C36 26 30 38 30 58 L30 74 C30 88 22 95 10 98 C22 101 30 108 30 122 L30 138 C30 158 36 170 58 170" stroke="#00D9FF" stroke-width="14" stroke-linecap="round"/>
      <path d="M182 26 C204 26 210 38 210 58 L210 74 C210 88 218 95 230 98 C218 101 210 108 210 122 L210 138 C210 158 204 170 182 170" stroke="#00D9FF" stroke-width="14" stroke-linecap="round"/>
      <path d="M132 24 L86 104 H122 L106 168 L158 84 H120 L132 24 Z" fill="#FF7A00" stroke="#FFD166" stroke-width="4" stroke-linejoin="round"/>
    </svg>""",
    "metal": """<svg width="240" height="190" viewBox="0 0 240 190" fill="none">
      <rect x="26" y="72" width="18" height="46" rx="9" fill="#00D9FF"/>
      <rect x="58" y="42" width="18" height="106" rx="9" fill="#00D9FF"/>
      <rect x="90" y="18" width="18" height="154" rx="9" fill="#FF6B00"/>
      <rect x="122" y="10" width="22" height="170" rx="11" fill="#FFD166"/>
      <rect x="158" y="26" width="18" height="138" rx="9" fill="#FF6B00"/>
      <rect x="190" y="56" width="18" height="78" rx="9" fill="#00D9FF"/>
    </svg>""",
    "code": """<svg width="240" height="190" viewBox="0 0 240 190" fill="none">
      <path d="M84 44 L32 95 L84 146" stroke="#00D9FF" stroke-width="16" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M156 44 L208 95 L156 146" stroke="#00D9FF" stroke-width="16" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M136 28 L104 162" stroke="#FF7A00" stroke-width="16" stroke-linecap="round"/>
    </svg>""",
    "requests": """<svg width="240" height="190" viewBox="0 0 240 190" fill="none">
      <rect x="24" y="28" width="192" height="134" rx="22" stroke="#00D9FF" stroke-width="12"/>
      <path d="M56 76 L88 96 L56 116" stroke="#FFD166" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/>
      <line x1="106" y1="116" x2="174" y2="116" stroke="#FF7A00" stroke-width="14" stroke-linecap="round"/>
    </svg>""",
    "reels": """<svg width="240" height="190" viewBox="0 0 240 190" fill="none">
      <circle cx="120" cy="95" r="76" stroke="#00D9FF" stroke-width="12"/>
      <path d="M100 58 L160 95 L100 132 Z" fill="#FF7A00" stroke="#FFD166" stroke-width="5" stroke-linejoin="round"/>
    </svg>""",
}


def build_highlight_html(key: str, label: str, sub: str, ring_col: str) -> str:
    svg = HIGHLIGHT_SVGS[key]
    return f"""<!DOCTYPE html><html><head><meta charset="UTF-8"/><style>
{COMMON_CSS}
body {{
  width: 1080px; height: 1920px; position: relative;
  display: flex; align-items: center; justify-content: center;
  background: radial-gradient(circle at 50% 50%, #111c33 0%, #080c17 55%, #04060c 100%);
}}
.badge-circle {{
  width: 680px; height: 680px; border-radius: 50%;
  border: 5px solid {ring_col};
  background: radial-gradient(circle at 50% 42%, rgba(0,217,255,0.08), rgba(6,9,17,0.95));
  box-shadow: 0 0 85px {ring_col}55, inset 0 0 65px {ring_col}22;
  display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 22px; z-index: 10;
}}
.svg-wrap {{ filter: drop-shadow(0 0 24px {ring_col}88); }}
.lbl {{ font-size: 62px; font-weight: 900; letter-spacing: 6px; color: #ffffff; }}
.sub {{ font-size: 25px; font-weight: 800; letter-spacing: 3px; color: {ring_col}; }}
</style></head><body>
  <div class="dot-matrix"></div>
  <div class="badge-circle">
    <div class="svg-wrap">{svg}</div>
    <div class="lbl">{html_lib.escape(label)}</div>
    <div class="sub">{html_lib.escape(sub)}</div>
  </div>
  <div class="vignette"></div>
</body></html>"""


# ==============================================================================
# 4. THUMBNAILS OFICIAIS POR MÚSICA (9:16 Reels/Shorts + 16:9 YouTube)
# ==============================================================================
def _extract_thumb_meta(spec: dict) -> dict:
    artist = spec.get("artist", "Artist")
    track = spec.get("track", "Track")
    tab = spec.get("editor", {}).get("active_tab", "track.js")
    lines = spec.get("lines", [])
    if spec.get("thumb") and spec["thumb"].get("code_lines"):
        code_preview = spec["thumb"]["code_lines"]
    else:
        picked = [ln["code"] for ln in lines if not ln["code"].startswith("//")][-4:]
        code_preview = picked[:3] if picked else ["await music.play();"]
    pl = (spec.get("perf_live_panels") or [{}])[0]
    metric_label = pl.get("left_label", "Signal")
    term = spec.get("terminal") or {}
    err_msg = term.get("error_message", f"{track} cannot be stopped.")
    return {
        "artist": artist,
        "track": track,
        "tab": tab,
        "code_lines": code_preview,
        "metric_label": metric_label,
        "err_msg": err_msg,
    }


def build_thumb_9x16_html(meta: dict) -> str:
    mini_logo = svg_logo_mark(70, 50, uid="t9")
    wave = svg_wave_gradient(54, 960, 88, uid="tw9", seed=len(meta["track"]) * 1.9)
    code_rows = "".join(
        f'<div class="c-row"><span class="ln">{14 + i}</span><span class="cd">{html_lib.escape(c)}</span></div>'
        for i, c in enumerate(meta["code_lines"])
    )
    track_size = 114 if len(meta["track"]) <= 8 else 86
    return f"""<!DOCTYPE html><html><head><meta charset="UTF-8"/><style>
{COMMON_CSS}
body {{
  width: 1080px; height: 1920px; position: relative;
  display: flex; align-items: center; justify-content: center;
  background: radial-gradient(circle at 50% 48%, #101d36 0%, #080c17 52%, #04060c 100%);
}}
.aura-c {{
  position: absolute; left: -80px; top: 380px; width: 700px; height: 700px;
  background: radial-gradient(circle, rgba(0,217,255,0.22), transparent 64%); filter: blur(26px);
}}
.aura-o {{
  position: absolute; right: -80px; bottom: 420px; width: 720px; height: 720px;
  background: radial-gradient(circle, rgba(255,107,0,0.26), transparent 64%); filter: blur(26px);
}}
/* Center 1080x1080 Instagram Profile Grid Safe Box */
.grid-focus {{
  position: relative; z-index: 10; width: 960px; display: flex; flex-direction: column; align-items: center; gap: 32px;
}}
.brand-pill {{
  display: inline-flex; align-items: center; gap: 16px;
  padding: 12px 28px; border-radius: 14px;
  background: rgba(11, 17, 30, 0.94);
  border: 2px solid rgba(0, 217, 255, 0.38);
  box-shadow: 0 18px 46px rgba(0,0,0,0.85), 0 0 34px rgba(0, 217, 255, 0.16);
  font-size: 32px; font-weight: 900;
}}
.b-sound {{ color: #ffffff; }}
.b-code {{ color: #00D9FF; }}
.b-dev {{
  font-size: 20px; color: #060911; background: linear-gradient(135deg, #FF7A00, #FFD166);
  padding: 3px 10px; border-radius: 6px; font-weight: 900;
}}

.hero-head {{ text-align: center; display: flex; flex-direction: column; align-items: center; gap: 8px; }}
.artist {{
  font-size: 36px; font-weight: 800; letter-spacing: 6px; text-transform: uppercase;
  color: #00D9FF; text-shadow: 0 0 24px rgba(0, 217, 255, 0.55);
}}
.track {{
  font-size: {track_size}px; font-weight: 900; letter-spacing: -2px; line-height: 0.98;
  color: #ffffff; text-transform: uppercase;
  text-shadow: 0 10px 44px rgba(0,0,0,0.95), 0 0 42px rgba(255, 122, 0, 0.45);
}}

/* Tilted 3D Studio Synth-IDE Card */
.ide-3d {{
  width: 920px; background: linear-gradient(180deg, #10182b 0%, #090d18 100%);
  border: 2px solid rgba(0, 217, 255, 0.34); border-top: 5px solid #FF7A00;
  border-radius: 16px; overflow: hidden;
  transform: perspective(1000px) rotateX(4deg) rotateY(-5deg) rotateZ(-1.5deg);
  box-shadow: 0 42px 110px rgba(0,0,0,0.95), 0 0 68px rgba(0, 217, 255, 0.18);
}}
.ide-top {{
  display: flex; align-items: center; justify-content: space-between;
  padding: 17px 28px; background: rgba(0, 217, 255, 0.08);
  border-bottom: 1px solid rgba(0, 217, 255, 0.18);
  font-size: 24px; letter-spacing: 2px; font-weight: 800;
}}
.js-b {{ background: #FFD166; color: #060911; padding: 3px 10px; border-radius: 6px; font-size: 20px; font-weight: 900; margin-right: 12px; }}
.code-blk {{ padding: 24px 30px 18px; border-bottom: 1px solid rgba(255,255,255,0.08); }}
.c-row {{ display: flex; align-items: center; gap: 22px; font-size: 33px; line-height: 54px; white-space: nowrap; overflow: hidden; }}
.ln {{ color: #4b6282; font-size: 26px; width: 42px; text-align: right; }}
.cd {{ color: #e8f4ff; font-weight: 700; }}
.perf-blk {{ padding: 20px 30px 24px; position: relative; overflow: hidden; }}
.metrics {{ display: flex; align-items: flex-end; justify-content: space-between; margin-bottom: 14px; }}
.m-lbl {{ font-size: 23px; color: #8da9c9; font-weight: 700; }}
.m-val-l {{ font-size: 68px; font-weight: 900; color: #ffffff; line-height: 1; }}
.m-val-r {{ font-size: 96px; font-weight: 400; color: #FF7A00; line-height: 0.78; text-shadow: 0 0 32px rgba(255,122,0,0.85); }}
.wave-overflow {{ margin: 10px 0 14px 0; overflow: hidden; }}
.foot-row {{
  display: flex; justify-content: space-between; padding-top: 14px;
  border-top: 1px solid rgba(255,255,255,0.09); font-size: 27px; font-weight: 800;
}}
.foot-l {{ color: #FFD166; }}
.foot-r {{ color: #00D9FF; }}

.cta-strip {{
  display: flex; align-items: center; gap: 14px; margin-top: 6px;
  font-size: 30px; font-weight: 800; color: #b6c8dc; letter-spacing: 1px;
}}
.cta-cmd {{ color: #4ade80; text-shadow: 0 0 20px rgba(74, 222, 128, 0.45); }}
</style></head><body>
  <div class="dot-matrix"></div>
  <div class="aura-c"></div>
  <div class="aura-o"></div>
  <div class="grid-focus">
    <div class="brand-pill">
      {mini_logo}
      <span><span class="b-sound">Sound</span><span class="b-code">Code</span></span>
      <span class="b-dev">.dev</span>
    </div>

    <div class="hero-head">
      <div class="artist">{html_lib.escape(meta["artist"])}</div>
      <div class="track">{html_lib.escape(meta["track"])}</div>
    </div>

    <div class="ide-3d">
      <div class="ide-top">
        <div><span class="js-b">JS</span>{html_lib.escape(meta["tab"])}</div>
        <div style="color:#FF7A00">● AUDIO OVERLOAD</div>
      </div>
      <div class="code-blk">{code_rows}</div>
      <div class="perf-blk">
        <div class="metrics">
          <div><div class="m-lbl">{html_lib.escape(meta["metric_label"])}</div><div class="m-val-l">9,493%</div></div>
          <div style="text-align:right"><div class="m-lbl">Limit</div><div class="m-val-r">∞</div></div>
        </div>
        <div class="wave-overflow">{wave}</div>
        <div class="foot-row">
          <span class="foot-l">Error: {html_lib.escape(meta["err_msg"])}</span>
          <span class="foot-r">LIVE</span>
        </div>
      </div>
    </div>

    <div class="cta-strip">
      <span>$</span><span class="cta-cmd">node {html_lib.escape(meta["tab"])}</span>
      <span style="color:#FF7A00">█</span>
    </div>
  </div>
  <div class="vignette"></div>
</body></html>"""


def build_thumb_16x9_html(meta: dict) -> str:
    mini_logo = svg_logo_mark(64, 46, uid="t16")
    wave = svg_wave_gradient(42, 620, 72, uid="tw16", seed=len(meta["track"]) * 2.5)
    code_rows = "".join(
        f'<div class="c-row"><span class="ln">{14 + i}</span><span class="cd">{html_lib.escape(c)}</span></div>'
        for i, c in enumerate(meta["code_lines"])
    )
    track_size = 98 if len(meta["track"]) <= 8 else 72
    return f"""<!DOCTYPE html><html><head><meta charset="UTF-8"/><style>
{COMMON_CSS}
body {{
  width: 1280px; height: 720px; position: relative;
  display: flex; align-items: center; justify-content: space-between; padding: 0 56px;
  background: radial-gradient(circle at 60% 50%, #111e38 0%, #080c17 54%, #04060c 100%);
}}
.aura-o {{
  position: absolute; right: 40px; bottom: -120px; width: 660px; height: 660px;
  background: radial-gradient(circle, rgba(255,107,0,0.26), transparent 64%); filter: blur(26px);
}}
.left {{ width: 530px; display: flex; flex-direction: column; gap: 18px; z-index: 10; }}
.brand-row {{
  display: inline-flex; align-items: center; gap: 12px; align-self: flex-start;
  padding: 9px 18px; border-radius: 12px; background: rgba(11,17,30,0.94);
  border: 2px solid rgba(0,217,255,0.36); font-size: 25px; font-weight: 900;
}}
.b-code {{ color: #00D9FF; }}
.b-dev {{
  font-size: 16px; color: #060911; background: linear-gradient(135deg, #FF7A00, #FFD166);
  padding: 2px 8px; border-radius: 5px; font-weight: 900;
}}
.artist {{ font-size: 27px; font-weight: 800; letter-spacing: 4.5px; text-transform: uppercase; color: #00D9FF; margin-top: 4px; }}
.track {{
  font-size: {track_size}px; font-weight: 900; line-height: 0.96; letter-spacing: -2px;
  text-transform: uppercase; color: #ffffff;
  text-shadow: 0 8px 36px rgba(0,0,0,0.95), 0 0 36px rgba(255,122,0,0.45);
}}
.sub-pill {{
  display: inline-flex; align-items: center; gap: 10px; align-self: flex-start;
  padding: 10px 20px; border-radius: 8px; background: rgba(255,122,0,0.16);
  border: 1.5px solid rgba(255,122,0,0.65); font-size: 22px; font-weight: 800; color: #FFD166;
}}
.cmd-foot {{ font-size: 25px; font-weight: 800; color: #4ade80; margin-top: 6px; }}

.ide-right {{
  width: 615px; z-index: 10;
  background: linear-gradient(180deg, #10182b 0%, #090d18 100%);
  border: 2px solid rgba(0,217,255,0.36); border-top: 5px solid #FF7A00;
  border-radius: 16px; overflow: hidden;
  transform: perspective(900px) rotateY(-9deg) rotateZ(1.5deg);
  box-shadow: 0 34px 96px rgba(0,0,0,0.94), 0 0 60px rgba(0,217,255,0.18);
}}
.ide-top {{
  display: flex; align-items: center; justify-content: space-between;
  padding: 14px 22px; background: rgba(0,217,255,0.08);
  border-bottom: 1px solid rgba(0,217,255,0.18); font-size: 20px; font-weight: 800;
}}
.js-b {{ background: #FFD166; color: #060911; padding: 2px 8px; border-radius: 5px; font-size: 16px; font-weight: 900; margin-right: 10px; }}
.code-blk {{ padding: 18px 22px 14px; border-bottom: 1px solid rgba(255,255,255,0.08); }}
.c-row {{ display: flex; align-items: center; gap: 14px; font-size: 24px; line-height: 40px; white-space: nowrap; overflow: hidden; }}
.ln {{ color: #4b6282; font-size: 20px; width: 32px; text-align: right; }}
.cd {{ color: #e8f4ff; font-weight: 700; }}
.perf-blk {{ padding: 16px 22px 20px; overflow: hidden; }}
.metrics {{ display: flex; align-items: flex-end; justify-content: space-between; margin-bottom: 10px; }}
.m-lbl {{ font-size: 18px; color: #8da9c9; font-weight: 700; }}
.m-val-l {{ font-size: 52px; font-weight: 900; color: #ffffff; line-height: 1; }}
.m-val-r {{ font-size: 74px; font-weight: 400; color: #FF7A00; line-height: 0.78; text-shadow: 0 0 26px rgba(255,122,0,0.85); }}
.wave-ov {{ margin: 8px 0 10px 0; overflow: hidden; }}
.err-line {{ font-size: 21px; font-weight: 800; color: #FFD166; padding-top: 10px; border-top: 1px solid rgba(255,255,255,0.08); }}
</style></head><body>
  <div class="dot-matrix"></div>
  <div class="aura-o"></div>
  <div class="left">
    <div class="brand-row">{mini_logo}<span>Sound<span class="b-code">Code</span></span><span class="b-dev">.dev</span></div>
    <div class="artist">{html_lib.escape(meta["artist"])}</div>
    <div class="track">{html_lib.escape(meta["track"])}</div>
    <div class="sub-pill">● AUDIO COMPILED TO CODE</div>
    <div class="cmd-foot">$ node {html_lib.escape(meta["tab"])} █</div>
  </div>

  <div class="ide-right">
    <div class="ide-top">
      <div><span class="js-b">JS</span>{html_lib.escape(meta["tab"])}</div>
      <div style="color:#FF7A00">● OVERLOAD</div>
    </div>
    <div class="code-blk">{code_rows}</div>
    <div class="perf-blk">
      <div class="metrics">
        <div><div class="m-lbl">{html_lib.escape(meta["metric_label"])}</div><div class="m-val-l">9,493%</div></div>
        <div style="text-align:right"><div class="m-lbl">Limit</div><div class="m-val-r">∞</div></div>
      </div>
      <div class="wave-ov">{wave}</div>
      <div class="err-line">Error: {html_lib.escape(meta["err_msg"])}</div>
    </div>
  </div>
  <div class="vignette"></div>
</body></html>"""


def generate_brand_kit():
    brand_dir = PROJECT_DIR / "brand"
    hi_dir = brand_dir / "instagram_highlights"
    hi_dir.mkdir(parents=True, exist_ok=True)

    # 1. Avatar 1080x1080
    avatar_path = brand_dir / "avatar_soundcode_1080x1080.png"
    render_html_to_image(build_avatar_html(), 1080, 1080, avatar_path, fmt="png")

    im = Image.open(avatar_path).convert("RGBA")
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).ellipse((0, 0, im.size[0], im.size[1]), fill=255)
    circ = Image.new("RGBA", im.size, (10, 14, 24, 255))
    circ.paste(im, (0, 0), mask)
    circ.convert("RGB").save(brand_dir / "avatar_soundcode_circle_preview.png")

    # 2. YouTube Banner 2560x1440
    banner_path = brand_dir / "youtube_banner_2560x1440.png"
    render_html_to_image(build_yt_banner_html(), 2560, 1440, banner_path, fmt="png")

    # 3. Instagram Highlight Covers (5 original SVGs)
    highlights = [
        ("highlight_rock.png", "rock", "ROCK", "RIFFS AS CODE", "#FF7A00"),
        ("highlight_metal.png", "metal", "METAL", "OVERLOAD ∞", "#FFD166"),
        ("highlight_code.png", "code", "ENGINE", "V4 · LIVE IDE", "#00D9FF"),
        ("highlight_requests.png", "requests", "PEDIDOS", "QUAL MÚSICA?", "#FF9F1C"),
        ("highlight_reels.png", "reels", "REELS", "TOP CLIPS", "#4ade80"),
    ]
    for fname, key, lbl, sub, col in highlights:
        render_html_to_image(build_highlight_html(key, lbl, sub, col), 1080, 1920, hi_dir / fname, fmt="png")

    # 4. Brand Showcase Audit Sheet
    sheet = Image.new("RGB", (1800, 1180), (6, 9, 17))
    av = Image.open(brand_dir / "avatar_soundcode_circle_preview.png").resize((420, 420), Image.LANCZOS)
    bn = Image.open(banner_path).resize((1280, 720), Image.LANCZOS)
    sheet.paste(av, (40, 40))
    sheet.paste(bn, (490, 40))
    for i, (fname, *_rest) in enumerate(highlights):
        hi = Image.open(hi_dir / fname)
        sq = hi.crop((140, 560, 940, 1360)).resize((310, 310), Image.LANCZOS)
        sheet.paste(sq, (40 + i * 350, 810))
    showcase_path = brand_dir / "brand_showcase_sheet.jpg"
    sheet.save(showcase_path, quality=92)
    print(f"[OK] Brand showcase salvo em: {showcase_path}")


def generate_song_thumbs(song_dir: Path):
    spec = json.loads((song_dir / "spec.json").read_text(encoding="utf-8"))
    meta = _extract_thumb_meta(spec)
    slug = spec["slug"]
    out_9x16 = song_dir / f"thumb_9x16_{slug}.jpg"
    out_16x9 = song_dir / f"thumb_16x9_{slug}.jpg"
    render_html_to_image(build_thumb_9x16_html(meta), 1080, 1920, out_9x16, fmt="jpeg", quality=94)
    render_html_to_image(build_thumb_16x9_html(meta), 1280, 720, out_16x9, fmt="jpeg", quality=94)


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode in ("brand", "all"):
        generate_brand_kit()
    if mode == "thumb" and len(sys.argv) > 2:
        generate_song_thumbs(Path(sys.argv[2]))
    elif mode == "all":
        for sd in sorted((PROJECT_DIR / "songs").iterdir()):
            if sd.is_dir() and (sd / "spec.json").exists():
                generate_song_thumbs(sd)
