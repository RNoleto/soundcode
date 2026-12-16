# Workflow: Empacotamento & Publicação Multiplataforma (YouTube Shorts + Instagram Reels)

**Trigger:** Quando o vídeo e as thumbnails de uma música estiverem aprovados pelo usuário.

## Checklist de Saída
Para cada música aprovada em `songs\<slug>\`, gerar `publish_pack.md` contendo:

1. **YouTube Shorts**
   - **Arquivo:** `<slug>_code_9x16.mp4`
   - **Capa/Thumb:** `thumb_9x16_<slug>.jpg` (Shorts) e `thumb_16x9_<slug>.jpg` (Playlist/Desktop)
   - **3 opções de Título** (< 70 caracteres, gancho de código + música + `#Shorts`)
   - **Descrição SEO** com comando `> node <arquivo>.js`, créditos do artista/música e CTA `> request("Artista - Música");`
   - **Tags** (15 tags misturando rock/metal + dev/coding/javascript)

2. **Instagram Reels (Padrão Minimalista Global — Alta Conversão de Comentários)**
   - **Arquivo:** `<slug>_code_9x16.mp4`
   - **Capa do Reel:** `thumb_9x16_<slug>.jpg` (otimizada para o grid 1:1 do perfil!)
   - **Legenda em inglês minimalista (sem excesso de emojis):**
     ```text
     [00X] Song — Artist
     $ node <arquivo>.js

     <1–2 linhas de micro-desafio / pergunta específica sobre a música>

     #Artist #Song #Subgenre #JavaScript #SoundCodeDev
     ```
   - **Comentário Fixado (Pinned Comment):** piada curta "dev-native" conectada ao `Error` ou momento marcante do vídeo + gancho de resposta imediata.
   - **Regra de Hashtags:** estritamente **4 a 5 hashtags cirúrgicas** (`#Banda`, `#Musica`, `#Subgenero`, `#JavaScript`, `#SoundCodeDev`). Nunca usar blocos de 15–30 hashtags genéricas.
