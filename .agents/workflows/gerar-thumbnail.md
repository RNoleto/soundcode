# Workflow: Gerar Thumbnails & Capas (`9:16` + `16:9`)

**Trigger:** Ao finalizar um vídeo ou quando o usuário solicitar capa/thumbnail para uma música do `SoundCode.dev`.

## Passos
1. Verificar `songs\<slug>\spec.json` (opcionalmente definir `"thumb": {"code_lines": [...]}` com as 3 linhas mais impactantes da letra).
2. Executar:
   ```powershell
   python -u "D:\Documents\Canal\soundcode-dev\engine\render_assets.py" thumb "D:\Documents\Canal\soundcode-dev\songs\<slug>"
   ```
3. Conferir visualmente via `read_file`:
   - `thumb_9x16_<slug>.jpg` (`1080x1920`): checar se título, `SoundCode.dev` e card 3D cabem confortavelmente no quadrado central do feed do Instagram.
   - `thumb_16x9_<slug>.jpg` (`1280x720`): checar contraste, legibilidade em tamanho pequeno (mobile YouTube) e alinhamento da janela 3D.
4. Entregar ambos os arquivos com links clicáveis `file:///`.
