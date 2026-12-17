# `>♪ SoundCode.dev|` · Diretrizes Operacionais dos Agentes (AGENTS.md)

Este arquivo define as regras inegociáveis para qualquer agente ou automação atuando no projeto **SoundCode.dev** (`D:\Documents\Canal\soundcode-dev\`).

## 1. 🖥️ Regra de Ouro — 100% Dentro da IDE (Engine v4)
- **É TERMINANTEMENTE PROIBIDO** colocar alertas, barras de carregamento, medidores de voz ou gráficos flutuando fora do plano 3D do VS Code (`#camera-rig`).
- Todo elemento visual (`BUILD · COMPILING`, `WARNING`, `PERFORMANCE | LIVE`, `Peek Definition`, `WATCH`, `F12`, `ts(2540)` e `TERMINAL | OUTPUT | PROBLEMS`) DEVE existir dentro de `#editor-surface` / `#code-scroll` / `#terminal-drawer`, herdando a inclinação 3D, o zoom, o movimento handheld e o impacto das batidas.

## 2. 🎵 Letra Literal em Código JavaScript
- O código exibido na tela DEVE traduzir **literalmente** a letra cantada no trecho escolhido, palavra por palavra, usando sintaxe JS expressiva e encadeada (`indent_guide: true`) + comentários brilhantes (`//`).
- **Nunca** usar resumos genéricos desconectados do que está sendo cantado no segundo exato.
- Antes de fechar o `spec.json`, é obrigatório **ouvir o recorte real (`clip.mp3`)** ou validar via `lyrics.lrc` + `clip.mp3` para cravar os timestamps no milissegundo da voz e dos pratos/bateria.

## 3. 🏷️ Identidade da Aba & Encerramento CRT
- A segunda aba da IDE DEVE sempre exibir o emblema original **`{ ılılı } SoundCode[.dev]`** (chaves de código ciano `#00D9FF` + equalizador laranja/ouro `#FF7A00→#FFD166` + pill `.dev`). Nunca usar nomes ou ícones de canais de referência (`>♪ lyrics.env|`).
- Todo vídeo DEVE encerrar com o efeito **CRT Monitor Power-Off** (`"power_off_duration": 0.65` no `spec.json`).

## 4. 🔊 Download Seguro de Áudio (YouTube)
- Para baixar áudio via `yt-dlp`, usar **cliente padrão** (`format='bestaudio/best'`, sem forçar `android_vr`/`tv_simply`) priorizando o **Official Music Video** (evitar faixas auto-geradas `Topic` que retornam HTTP 403 sem PO Token).

## 5. 👁️ Auditoria Visual Obrigatória (Zero Ship Sem QA)
- Nenhum vídeo ou thumbnail pode ser entregue ao usuário sem antes gerar uma prancha de auditoria visual (`audit_v4_in_ide.jpg` / `brand_showcase_sheet.jpg`) e inspecioná-la diretamente via `read_file` para confirmar:
  - Zero textos cortados nas bordas.
  - Todos os widgets alinhados dentro da IDE 3D.
  - Waveform do `PERFORMANCE | LIVE` vazando intencionalmente apenas pela borda direita no clímax (`∞`) **durante o vídeo animado**; já nas **thumbnails/capas estáticas** (`thumb_9x16` / `thumb_16x9`), ondas e barras devem ficar **100% contidas dentro do card 3D da IDE** (sem vazar pela borda).
  - `TERMINAL` com `PROBLEMS (1)` e waveform vocal visíveis acima da área de legenda do Shorts/Reels.

## 6. 📦 Entrega Padrão de Cada Música
Cada pasta `songs/<slug>/` finalizada deve conter:
1. `spec.json` (Engine v4)
2. `lyrics.lrc` e `clip.mp3` / `clip.wav`
3. `<slug>_code_9x16.mp4` (`1080x1920 @ 30fps`, `crf 16`, `aac 256k`)
4. `audit_v4_in_ide.jpg` (prancha de QA)
5. `thumb_9x16_<slug>.jpg` (Capa oficial Reels/Shorts)
6. `thumb_16x9_<slug>.jpg` (Thumbnail horizontal YouTube)

## 7. 🔒 Isolamento de Workspace
- Este projeto é independente de `fora-do-roteiro` e `codice-corporativo`. Nunca alterar filas, tokens OAuth ou arquivos de outros canais durante produções do `SoundCode.dev`.
