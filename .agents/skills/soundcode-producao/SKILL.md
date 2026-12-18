---
name: soundcode-producao
description: >-
  Esteira técnica da Engine v4 do canal SoundCode.dev: extração de features de áudio,
  schema completo do spec.json 100% in-IDE, renderização Chrome Headless CDP + FFmpeg (1080x1920 @ 30fps)
  e auditoria visual obrigatória de 10 frames.
---

# ⚙️ SoundCode.dev · Skill de Produção Técnica (Engine v4)

## 1. Schema dos Blocos da Engine v4 (`spec.json`)
Todos os widgets abaixo renderizam **100% dentro do plano 3D da IDE (`#camera-rig`)**:

- **`editor`**: `active_tab` (`fire.js`, `mask.js`), `inactive_tab` (`"SoundCode.dev"`), `breadcrumb`, `header_comment`, `func_decl`.
- **`power_off_duration`**: `0.65` (ativa o desligamento CRT em feixe branco horizontal nos últimos 0.65s).
- **`inline_loading`**: barra de compilação/carregamento ancorada dentro de `#code-scroll` (`title`, `label`, `done_label`, `start_at`, `fill_end`, `end_at`).
- **`inline_diagnostics`**: callout de `warning` ou `error` com sublinhado ondulado (`anchor_line_no`, `level`, `squiggly`, `title`, `message`, `code`, `detail`).
- **`perf_live_panels`**: card signature `PERFORMANCE | LIVE` com 3 estágios de escalada (`#ffd166` → `#ff8c42` → `#ff2e55` / `∞`) e waveform ao vivo vazando pela borda direita quando `fill_to > 1.0`.
- **`peek_definition` + `watch_panels`**: `Peek Definition` azul-claro + `WATCH` reativo com `mutate_at` (flash verde ao alterar booleano/valor).
- **`function_jump` + `breadcrumb_changes`**: salto `F12` para segunda função + erro `ts(2540)` com tentativa rejeitada e substituída.
- **`terminal`**: drawer acoplado logo abaixo das últimas linhas de código (`problems_count: 1`, `command`, `error_title`, `error_message`, `wave_start_at`, `loop_at`, `loop_command`, `loop_sub`).
- **Catálogo Modular Opcional (`brand/WIDGET_CATALOG.md` · v4.1):** `telemetry_bar`, `sustain_milestones`, `action_modal`, `muted_gitignore`, `resource_meter`, `pointer_tags` / `autocomplete_popup`, `watch_async_state`, `domain_hud_tracker`. **Regra:** escolher apenas **1 a 3** com sinergia direta à música (nunca usar todos ao mesmo tempo).
- **Regras de Sincronia e Ritmo (obrigatórias em todos os vídeos):**
  1. **Digitação 1:1 com a letra:** usar `type_end` sempre que a linha continuar na tela após o término da frase cantada (ex: durante sustains ou widgets), garantindo que a digitação termine junto com a voz.
  2. **Loading antes do Scream/Drop:** preceder picos de `perf_live_panels` (`OVERLOAD`) com um bloco `inline_loading` de pré-carregamento (`VOCAL_BUFFER · CHARGING_SCREAM`, `color: "#ff2e55"`) sincronizado ao buildup, entrando o card `PROFILER` exatamente no pico real do áudio (`audio_features.json`).
  3. **Movimento contínuo e corte limpo:** nunca iniciar o clipe em intro/estática desconexa do trecho; manter a câmera 3D da IDE em movimento contínuo do início ao fim (`renderer.html`).
  4. **Multi-vocalista:** quando houver mais de 1 vocalista na faixa, alternar `user` e `user_color` por linha para mudar o nome e a cor no cursor do código.

## 4. Diretrizes v4.3 (Variedade, Instrumentais, Efeitos de Letra e Finalização)
- **Variar widgets entre vídeos:** nunca repetir sempre o mesmo combo `BUILD + PROFILER + TERMINAL`. Alternar usando o acervo vivo em `renderer.html`:
  - Abertura: `inline_loading` ou `package_stream` (`$ npm run compile:track`)
  - Meio/Transição: `telemetry_bar`, `git_conflict`, `sustain_milestones`, `action_modal`, `muted_gitignore`, `resource_meter`, `autocomplete_popup`
  - Clímax/Drop: `perf_live_panels` ou `fft_spectrum` (`AudioWorkletNode`)
- **Trechos instrumentais / sem vocal:** nunca deixar a tela parada! Usar `signal_lost_detector` (`⚠ WARN Vocal signal lost. -> Listening... -> Lead guitar/beat detected`) e/ou `guitar_tab` (`solo.tab` com tablatura animada de 6 cordas + técnicas `vibrato()`, `bend()`, `pick()`).
- **Efeitos ligados à letra (`lyric_fx`):** quando a letra citar luz, fogo, escuridão, queda ou troca de clima, aplicar `lyric_fx` na linha para pulsar brilho/tema na IDE.
- **Finalização com CTA (`execution_summary` + `brand_outro_duration`):** encerrar o código com resumo limpo (`✓ Execution completed.`, métricas da faixa, `Exit code 0`) + linha comentada final de engajamento (ex: `// Which song compiles next?`), seguido de `power_off_duration: 0.55` e `brand_outro_duration: 1.80` (animação oficial `outro_1_crt_beam` revelando `{ ılılı } SoundCode.dev` e `$ follow("@soundcode.dev");`).

## 2. Comandos Oficiais
```powershell
# 1. Renderizar vídeo completo (extrai features de áudio automaticamente + gera MP4 + preview)
python -u "D:\Documents\Canal\soundcode-dev\engine\render_video.py" "D:\Documents\Canal\soundcode-dev\songs\<slug>"

# 2. Gerar thumbnails 9:16 (Reels/Shorts) e 16:9 (YouTube)
python -u "D:\Documents\Canal\soundcode-dev\engine\render_assets.py" thumb "D:\Documents\Canal\soundcode-dev\songs\<slug>"
```

## 3. Checklist de QA Visual (10 Frames)
Validar via `read_file` na prancha `audit_v4_in_ide.jpg`:
1. Aba `>♪ SoundCode.dev|` nítida e sem cortes.
2. `BUILD` e `WARNING` totalmente inclinados no plano 3D da IDE.
3. `PERFORMANCE | LIVE` escalando em amarelo → laranja → vermelho/pink com overflow limpo na borda direita.
4. `Peek Definition`, `WATCH` e `ts(2540)` legíveis sem invadir bordas.
5. `TERMINAL | PROBLEMS (1)` enquadrado no centro-inferior (acima da zona de legenda do Reels/Shorts), mostrando `Error`, waveform rosa e `starting loop...`.
6. Feixe branco do **CRT Power-Off** visível nos últimos 0.35s.
