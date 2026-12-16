# Workflow: Produzir Nova Música (`SoundCode.dev` Engine v4)

**Trigger:** Sempre que o usuário pedir um novo vídeo de música para o canal `SoundCode.dev`.

## Etapas Obrigatórias
1. **Criar diretório:** `D:\Documents\Canal\soundcode-dev\songs\<artista_musica>\`
2. **Baixar áudio oficial:**
   - Buscar Official Music Video no YouTube via `yt-dlp` (cliente padrão, `bestaudio/best`, sem forçar `android_vr`).
   - Converter para `full_track.wav` via FFmpeg (`imageio_ffmpeg`).
3. **Baixar letra sincronizada:**
   - Consultar `https://lrclib.net/api/search?q=<artista+musica>` e salvar `lyrics.lrc`.
4. **Selecionar trecho e validar no ouvido:**
   - Escolher 35–48s contendo pré-refrão + refrão + ponte/clímax.
   - Recortar `clip.mp3` com FFmpeg e **ouvir via `read_file`** para anotar o timestamp exato de cada frase cantada e de cada explosão de bateria/vocal.
5. **Escrever `spec.json` (Engine v4):**
   - Seguir rigorosamente `AGENTS.md` e `soundcode-producao/SKILL.md`:
     - `inactive_tab: "SoundCode.dev"`, `power_off_duration: 0.65`.
     - Letra 100% literal com `indent_guide: true`.
     - Todos os widgets 100% dentro da IDE (`inline_loading`, `inline_diagnostics`, `perf_live_panels`, `peek_definition`, `watch_panels`, `terminal` com `problems_count: 1` + waveform + loop).
6. **Renderizar vídeo:**
   ```powershell
   python -u "D:\Documents\Canal\soundcode-dev\engine\render_video.py" "D:\Documents\Canal\soundcode-dev\songs\<slug>"
   ```
7. **Gerar thumbnails (9:16 + 16:9):**
   ```powershell
   python -u "D:\Documents\Canal\soundcode-dev\engine\render_assets.py" thumb "D:\Documents\Canal\soundcode-dev\songs\<slug>"
   ```
8. **QA Visual Obrigatório:**
   - Extrair prancha de 10 frames (`audit_v4_in_ide.jpg`) cobrindo cada widget + CRT Power-Off.
   - Inspecionar `audit_v4_in_ide.jpg`, `thumb_9x16_<slug>.jpg` e `thumb_16x9_<slug>.jpg` via `read_file`.
   - Corrigir qualquer corte/sobreposição antes de apresentar ao usuário.
9. **Entregar pacote completo** com links clicáveis `file:///` + sugestões de título/legenda/hashtags (YT Shorts + IG Reels).
