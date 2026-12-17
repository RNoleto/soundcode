# `{ ılılı } SoundCode.dev`

> **Lyrics compiled to live code.**  
> Estúdio autônomo de vídeos verticais (`1080x1920 @ 30fps`) para YouTube Shorts e Instagram Reels que traduz músicas de Rock, Metal e Clássicos em código JavaScript vivo dentro de uma IDE VS Code 3D/CRT (Engine v4).

## Estrutura do Projeto
- `AGENTS.md` — Regras operacionais obrigatórias do canal
- `brand/` — Identidade visual completa para YouTube e Instagram (`BRAND_GUIDE.md`, Avatar, Banner 2560x1440, 5 Destaques IG, Showcase)
- `engine/` — Motor audiovisual v4 (`extract_audio_features.py`, `renderer.html`, `render_video.py`, `render_assets.py`, `sync_drive.py`)
- `songs/` — Músicas produzidas (código `spec.json`, `lyrics.lrc`, auditoria visual e thumbnails no GitHub; MP4 9:16 e áudio no Google Drive)
- `.agents/` — Skills, Workflows e Squad de Agentes (`Maestro`, `LyricCoder`, `IDEDirector`, `BrandPackager`)

## Comandos Rápidos
```powershell
# Renderizar uma música (MP4 9:16 + preview)
python -u "D:\Documents\Canal\soundcode-dev\engine\render_video.py" "D:\Documents\Canal\soundcode-dev\songs\<slug>"

# Gerar thumbnails 9:16 (Reels/Shorts) + 16:9 (YouTube) de uma música
python -u "D:\Documents\Canal\soundcode-dev\engine\render_assets.py" thumb "D:\Documents\Canal\soundcode-dev\songs\<slug>"

# Regenerar o kit de identidade visual (Avatar + Banner + Highlights)
python -u "D:\Documents\Canal\soundcode-dev\engine\render_assets.py" brand

# Sincronizar entregáveis finais (MP4, thumbs, identidade e configs) com o Google Drive
python -u "D:\Documents\Canal\soundcode-dev\engine\sync_drive.py"

# Autenticar canal YouTube SoundCode.dev (OAuth isolado)
python -u "D:\Documents\Canal\soundcode-dev\engine\auth_youtube.py"

# Subir, agendar ou auditar bloqueios regionais (Content ID) no YouTube
python -u "D:\Documents\Canal\soundcode-dev\engine\upload_youtube.py" --song <slug> --privacy private
python -u "D:\Documents\Canal\soundcode-dev\engine\upload_youtube.py" --song <slug> --schedule "YYYY-MM-DD HH:MM"
python -u "D:\Documents\Canal\soundcode-dev\engine\upload_youtube.py" --check

# Gerar pacotes prontos ou publicar Reels no Instagram (@soundcode.dev — 100% gratuito)
python -u "D:\Documents\Canal\soundcode-dev\engine\upload_instagram.py" --pack
python -u "D:\Documents\Canal\soundcode-dev\engine\upload_instagram.py" --song <slug>
```
