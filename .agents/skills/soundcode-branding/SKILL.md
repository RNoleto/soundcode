---
name: soundcode-branding
description: >-
  Identidade visual, capas de Reels/Shorts (9:16), thumbnails horizontais (16:9),
  assets de YouTube/Instagram e copy de alto CTR para o canal SoundCode.dev.
---

# 🎨 SoundCode.dev · Skill de Branding, Thumbnails & Packaging

## 1. Diretriz Visual Unificada
- **Referência oficial:** `D:\Documents\Canal\soundcode-dev\brand\BRAND_GUIDE.md`.
- **Assinatura:** `{ ılılı } SoundCode[.dev]` (chaves `{ }` em Electric Cyan `#00D9FF`, equalizador e pill `.dev` em Analog Signal Orange `#FF7A00 → #FFD166`, fundo Deep Studio Obsidian `#060911`, fonte `Cascadia Code`).
- **Regra de Grade Instagram (9:16):** toda capa vertical `1080x1920` DEVE concentrar o título da música, a aba `SoundCode.dev` e o mini-card 3D dentro do **quadrado central `1080x1080`** para que o feed do perfil fique alinhado e sem cortes.
- **Regra de Contenção na IDE (Thumbnails `9:16` e `16:9`):** nas capas estáticas, **NUNCA** deixe ondas sonoras, barras de espectro ou elementos visuais vazarem para fora das bordas do card 3D da IDE (`overflow: hidden` no card; sem margem negativa lateral). Use elementos e telemetria com sinergia de programação/compilador/IDE (`COMPILING`, `SIGNAL_BUFFER`, `Exit Code`, `stderr`).
- **Regra YouTube Horizontal (16:9):** composição assimétrica de alto CTR (`1280x720`): título massivo à esquerda + janela 3D inclinada da IDE com telemetria e código à direita.

## 2. Geração Automatizada via `render_assets.py`
```powershell
# Regenerar todo o Brand Kit (Avatar + Banner YT + 5 Highlights IG + Showcase)
python -u "D:\Documents\Canal\soundcode-dev\engine\render_assets.py" brand

# Gerar thumbnails 9:16 + 16:9 para uma música específica
python -u "D:\Documents\Canal\soundcode-dev\engine\render_assets.py" thumb "D:\Documents\Canal\soundcode-dev\songs\<slug>"
```

## 3. Customização Opcional por Música no `spec.json`
Para destacar 3 linhas específicas na capa, adicione ao `spec.json`:
```json
"thumb": {
  "code_lines": [
    "the(originalFire).hasDiedAndGone();",
    "but(the.riotInside).movesOn();",
    "await riot.forever();"
  ]
}
```
