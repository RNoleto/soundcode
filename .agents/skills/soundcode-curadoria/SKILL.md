---
name: soundcode-curadoria
description: >-
  Curadoria de músicas virais, seleção de trechos de 35–48s com alto pico dinâmico
  e regras de tradução de letras literais para JavaScript expressivo no canal SoundCode.dev.
---

# 🎸 SoundCode.dev · Skill de Curadoria Musical & Letra em Código

## 1. Critérios para Escolher Músicas de Alto Engajamento
Priorizar faixas com:
1. **Contraste dinâmico forte** (verso calmo → explosão no refrão ou ponte com grito/riff pesado) — isso faz a câmera, o `BUILD · COMPILING` e o `PERFORMANCE | LIVE` explodirem no timing exato.
2. **Versos curtos e icônicos** que viram chamadas JS memoráveis (ex: `you.cantEscape(fate);`, `soon(your.mask).willFall();`, `riot.inside.movesOn();`).
3. **Alternância de vozes ou texturas** (`scream` vermelho `#ff2e55` ↔ `clean` teal `#14d8b4`), ativando os badges de Live Share.
4. **Duração ideal do recorte:** **35s a 48s** (sweet spot de retenção e replay no YouTube Shorts e Instagram Reels).

## 2. Regras de Tradução Letra → JavaScript
- **Fidelidade literal:** cada frase cantada deve aparecer na tela com as palavras reais da letra (camelCase / method chaining).
- **Encadeamento visual:** quebrar versos longos em 2 linhas com `"indent_guide": true` (ex: `i.paint(a.smile)` / `.upon(your.face);`) para manter letras gigantes e fáceis de ler no celular.
- **Comentários brilhantes (`//`):** usar em backings, sussurros ou frases de impacto emocional (renderizam em verde neon `#5ef2a5`).
- **Narrativa via widgets:**
  - Tensão crescente → `BUILD · COMPILING`
  - Pico vocal / dor / voltagem → `WARNING` inline
  - Refrão / sobrecarga emocional → `PERFORMANCE | LIVE` (`100%` → `1,000%` → `9,493% / ∞`)
  - Conceito imutável / destino / máscara → `Peek Definition` (`Object.freeze({...})`) + `WATCH` mutável
  - Tentativa frustrada de mudar a realidade → `F12` + erro `ts(2540)`
  - Clímax final / riff / grito sustentado → `TERMINAL | PROBLEMS (1)` + `Error` + waveform ao vivo + `starting loop...`
