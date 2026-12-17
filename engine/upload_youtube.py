#!/usr/bin/env python3
"""
Uploader & Agendador Automático de YouTube Shorts · SoundCode.dev

Características:
- Isolamento total: usa config/credentials/token_youtube.json e valida channel_id contra canal.json.
- Lê automaticamente songs/<slug>/spec.json + publish_meta.json (ou gera metadados SEO padrão).
- Suporta envio imediato (private/unlisted/public) ou agendamento em horário de Brasília (BRT -03:00).
- Tenta aplicar thumbnail automaticamente (se o canal já tiver verificação por telefone ativa).

Uso:
    python -u engine/upload_youtube.py --verify
    python -u engine/upload_youtube.py --check
    python -u engine/upload_youtube.py --check --song audioslave_original_fire
    python -u engine/upload_youtube.py --song audioslave_original_fire --dry-run
    python -u engine/upload_youtube.py --song audioslave_original_fire --privacy private
    python -u engine/upload_youtube.py --song audioslave_original_fire --schedule "2026-12-17 19:00"
"""

import argparse
import json
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CREDS_DIR = PROJECT_ROOT / "config" / "credentials"
TOKEN_PATH = CREDS_DIR / "token_youtube.json"
CANAL_JSON_PATH = PROJECT_ROOT / "canal.json"

BRT = timezone(timedelta(hours=-3))
SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube",
    "https://www.googleapis.com/auth/youtube.force-ssl",
]


def brt_to_utc_iso(dt_str: str) -> str:
    dt = datetime.strptime(dt_str.strip(), "%Y-%m-%d %H:%M").replace(tzinfo=BRT)
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load_expected_channel_id() -> str:
    if not CANAL_JSON_PATH.exists():
        raise FileNotFoundError(
            f"Arquivo '{CANAL_JSON_PATH}' não encontrado. Execute primeiro:\n"
            "  python -u engine/auth_youtube.py"
        )
    data = json.loads(CANAL_JSON_PATH.read_text(encoding="utf-8"))
    cid = data.get("channel_id", "").strip()
    if not cid:
        raise ValueError("canal.json não contém 'channel_id'. Reexecute engine/auth_youtube.py.")
    return cid


def authenticate():
    expected_cid = load_expected_channel_id()
    if not TOKEN_PATH.exists():
        raise FileNotFoundError(
            f"Token OAuth ausente em '{TOKEN_PATH}'. Execute primeiro:\n"
            "  python -u engine/auth_youtube.py"
        )

    creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), SCOPES)
    if creds.expired and creds.refresh_token:
        print("🔄 Renovando token do YouTube (SoundCode.dev)...", flush=True)
        creds.refresh(Request())
        TOKEN_PATH.write_text(creds.to_json(), encoding="utf-8")

    service = build("youtube", "v3", credentials=creds)
    res = service.channels().list(mine=True, part="snippet,statistics").execute()
    items = res.get("items", [])
    if not items:
        raise RuntimeError("Nenhum canal retornou em mine=True para este token.")

    ch = items[0]
    got_cid = ch["id"]
    if got_cid != expected_cid:
        raise PermissionError(
            f"BLOQUEIO DE SEGURANÇA: token aponta para '{got_cid}' ({ch['snippet'].get('title')}), "
            f"esperado '{expected_cid}' (SoundCode.dev)."
        )
    return service, ch


def build_fallback_metadata(song_dir: Path) -> dict:
    spec = json.loads((song_dir / "spec.json").read_text(encoding="utf-8"))
    artist = spec["artist"]
    track = spec["track"]
    active_tab = spec.get("editor", {}).get("active_tab", f"{spec['slug']}.js")
    err_msg = spec.get("terminal", {}).get("error_message", "Audio overload.")

    title = f"{artist} - {track} compiled to JavaScript #Shorts"
    if len(title) > 95:
        title = f"{artist} - {track} as JS Code #Shorts"

    description = (
        f"$ node {active_tab}\n"
        f"// {artist} — {track}\n"
        f"// Error: {err_msg}\n\n"
        "Where music compiles to live code. Watch with sound ON.\n\n"
        'Drop the next track in the comments:\n$ request("Artist - Song");\n\n'
        f"#{artist.replace(' ', '')} #{track.replace(' ', '')} #JavaScript #Coding #SoundCodeDev #Shorts"
    )
    tags = [
        "SoundCode.dev",
        artist,
        track,
        f"{artist} {track}",
        "JavaScript",
        "VS Code",
        "Coding",
        "Lyrics as Code",
        "Rock",
        "Metal",
        "Programming",
        "Developer",
        "Shorts",
    ]
    return {
        "title": title,
        "description": description,
        "tags": tags,
        "category_id": "10",  # 10 = Music
        "default_language": "en",
    }


def load_song_metadata(song_dir: Path) -> dict:
    meta_path = song_dir / "publish_meta.json"
    if meta_path.exists():
        return json.loads(meta_path.read_text(encoding="utf-8"))
    return build_fallback_metadata(song_dir)


def upload_song(
    service,
    slug: str,
    privacy: str = "private",
    schedule_brt: str | None = None,
    skip_thumb: bool = False,
    dry_run: bool = False,
) -> dict:
    song_dir = PROJECT_ROOT / "songs" / slug
    if not song_dir.is_dir():
        raise FileNotFoundError(f"Pasta da música não encontrada: {song_dir}")

    mp4_path = song_dir / f"{slug}_code_9x16.mp4"
    thumb_path = song_dir / f"thumb_9x16_{slug}.jpg"
    if not mp4_path.exists():
        raise FileNotFoundError(f"Vídeo MP4 não encontrado: {mp4_path}")

    meta = load_song_metadata(song_dir)
    title = meta["title"].replace("<", "").replace(">", "")[:100]
    description = meta["description"].replace("<", "").replace(">", "$")[:5000]
    tags = meta.get("tags", [])
    category_id = str(meta.get("category_id", "10"))
    publish_at = brt_to_utc_iso(schedule_brt) if schedule_brt else None
    effective_privacy = "private" if publish_at else privacy

    print("=" * 72, flush=True)
    print(f"🚀 UPLOAD YOUTUBE SHORTS · {slug}", flush=True)
    print("=" * 72, flush=True)
    print(f"  Vídeo      : {mp4_path.name} ({mp4_path.stat().st_size / (1024 * 1024):.1f} MB)", flush=True)
    print(f"  Thumbnail  : {thumb_path.name if (thumb_path.exists() and not skip_thumb) else 'Ignorada'}", flush=True)
    print(f"  Título     : {title}", flush=True)
    print(f"  Categoria  : {category_id} (Music)", flush=True)
    print(f"  Privacidade: {effective_privacy.upper()}", flush=True)
    if publish_at:
        print(f"  Agendado   : {schedule_brt} BRT -> {publish_at}", flush=True)
    print(f"  Tags ({len(tags):02d})  : {', '.join(tags[:8])}{'...' if len(tags) > 8 else ''}", flush=True)

    if dry_run:
        print("\n[DRY-RUN] Nenhum dado enviado ao YouTube.", flush=True)
        return {"slug": slug, "dry_run": True, "title": title, "publish_at": publish_at}

    status_body = {
        "privacyStatus": effective_privacy,
        "selfDeclaredMadeForKids": False,
    }
    if publish_at:
        status_body["publishAt"] = publish_at

    body = {
        "snippet": {
            "title": title,
            "description": description,
            "tags": tags,
            "categoryId": category_id,
            "defaultLanguage": meta.get("default_language", "en"),
        },
        "status": status_body,
    }

    media = MediaFileUpload(str(mp4_path), mimetype="video/mp4", chunksize=5 * 1024 * 1024, resumable=True)
    req = service.videos().insert(part="snippet,status", body=body, media_body=media)

    resp = None
    while resp is None:
        status, resp = req.next_chunk()
        if status:
            print(f"  [UPLOAD] {int(status.progress() * 100)}%", flush=True)

    video_id = resp["id"]
    video_url = f"https://www.youtube.com/shorts/{video_id}"
    studio_url = f"https://studio.youtube.com/video/{video_id}/edit"
    print(f"\n✓ Vídeo enviado com sucesso!", flush=True)
    print(f"  URL Shorts : {video_url}", flush=True)
    print(f"  YT Studio  : {studio_url}", flush=True)

    thumb_applied = False
    thumb_note = ""
    if thumb_path.exists() and not skip_thumb:
        try:
            t_media = MediaFileUpload(str(thumb_path), mimetype="image/jpeg", resumable=False)
            service.thumbnails().set(videoId=video_id, media_body=t_media).execute()
            thumb_applied = True
            print(f"✓ Thumbnail aplicada: {thumb_path.name}", flush=True)
        except HttpError as e:
            thumb_note = f"Thumbnail não aplicada (verifique verificação por telefone no YT Studio): {e.reason}"
            print(f"⚠️  {thumb_note}", flush=True)

    result = {
        "slug": slug,
        "video_id": video_id,
        "shorts_url": video_url,
        "studio_url": studio_url,
        "title": title,
        "privacy": effective_privacy,
        "schedule_brt": schedule_brt,
        "publish_at_utc": publish_at,
        "thumbnail_applied": thumb_applied,
        "thumbnail_note": thumb_note,
        "uploaded_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }

    log_path = song_dir / "youtube_upload_log.json"
    log_path.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"✓ Log salvo em: {log_path}", flush=True)

    # Checagem inicial rápida de processamento/bloqueio regional (aguarda até 45s)
    print("\n🔍 Verificando processamento e restrições regionais (Content ID)...", flush=True)
    region_info = inspect_video_restrictions(service, video_id, wait_seconds=45)
    result["region_check"] = region_info
    log_path.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    print_region_report(slug, region_info)
    return result


PRIORITY_MARKETS = {"US", "BR", "GB", "CA", "DE", "AU"}


def inspect_video_restrictions(service, video_id: str, wait_seconds: int = 0) -> dict:
    deadline = time.time() + max(0, wait_seconds)
    last_info = {}
    while True:
        res = service.videos().list(part="snippet,contentDetails,status", id=video_id).execute()
        items = res.get("items", [])
        if not items:
            return {"video_id": video_id, "error": "Vídeo não encontrado na API"}
        item = items[0]
        cd = item.get("contentDetails", {})
        st = item.get("status", {})
        sn = item.get("snippet", {})
        rr = cd.get("regionRestriction", {})
        blocked = sorted(rr.get("blocked", []))
        allowed = sorted(rr.get("allowed", []))
        priority_blocked = sorted(PRIORITY_MARKETS.intersection(blocked))

        last_info = {
            "video_id": video_id,
            "title": sn.get("title", ""),
            "upload_status": st.get("uploadStatus", ""),
            "privacy_status": st.get("privacyStatus", ""),
            "publish_at": st.get("publishAt"),
            "blocked": blocked,
            "allowed": allowed,
            "priority_blocked": priority_blocked,
            "checked_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }
        if last_info["upload_status"] == "processed" or time.time() >= deadline:
            return last_info
        time.sleep(8)


def print_region_report(slug: str, info: dict) -> None:
    blocked = info.get("blocked", [])
    prio = info.get("priority_blocked", [])
    up_st = info.get("upload_status", "?")
    priv = info.get("privacy_status", "?")
    pub = info.get("publish_at") or "imediato"
    print(f"  [{slug}] ID={info.get('video_id')} | status={up_st} | {priv} ({pub})", flush=True)
    if not blocked:
        print("    ✅ ZERO bloqueios regionais (100% liberado no mundo inteiro).", flush=True)
    elif prio:
        print(f"    ⚠️  ATENÇÃO — Bloqueio em mercado prioritário ({', '.join(prio)})! Total bloqueado: {blocked}", flush=True)
    else:
        print(f"    ✅ Liberado nos mercados prioritários (US/BR/EU). Bloqueado apenas em: {blocked}", flush=True)


def run_region_checks(service, filter_slug: str | None = None) -> None:
    songs_root = PROJECT_ROOT / "songs"
    checked = 0
    print("\n=== AUDITORIA DE BLOQUEIO REGIONAL (CONTENT ID) ===", flush=True)
    for song_dir in sorted(songs_root.iterdir()):
        if not song_dir.is_dir():
            continue
        if filter_slug and song_dir.name != filter_slug:
            continue
        log_path = song_dir / "youtube_upload_log.json"
        if not log_path.exists():
            continue
        data = json.loads(log_path.read_text(encoding="utf-8"))
        vid = data.get("video_id")
        if not vid:
            continue
        info = inspect_video_restrictions(service, vid, wait_seconds=0)
        data["region_check"] = info
        log_path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        print_region_report(song_dir.name, info)
        checked += 1
    if checked == 0:
        print("Nenhum vídeo enviado encontrado em songs/*/youtube_upload_log.json.", flush=True)


def main():
    parser = argparse.ArgumentParser(description="Uploader & Agendador YouTube · SoundCode.dev")
    parser.add_argument("--verify", action="store_true", help="Verifica conexão OAuth e exibe info do canal")
    parser.add_argument("--check", action="store_true", help="Audita bloqueios regionais (regionRestriction) dos vídeos já enviados")
    parser.add_argument("--song", type=str, help="Slug da música em songs/<slug>")
    parser.add_argument("--privacy", default="private", choices=["private", "unlisted", "public"])
    parser.add_argument("--schedule", type=str, help="Data/hora BRT para agendamento: 'YYYY-MM-DD HH:MM'")
    parser.add_argument("--skip-thumb", action="store_true", help="Não enviar thumbnail customizada")
    parser.add_argument("--dry-run", action="store_true", help="Simula o envio sem chamar a API de upload")
    args = parser.parse_args()

    if args.dry_run and args.song:
        upload_song(None, args.song, privacy=args.privacy, schedule_brt=args.schedule, skip_thumb=args.skip_thumb, dry_run=True)
        return

    service, ch = authenticate()
    snippet = ch.get("snippet", {})
    stats = ch.get("statistics", {})

    if args.check:
        run_region_checks(service, filter_slug=args.song)
        return

    if args.verify or not args.song:
        print("\n=== CANAL SOUNDCODE.DEV CONECTADO ===")
        print(f"  Título     : {snippet.get('title')}")
        print(f"  ID         : {ch.get('id')}")
        print(f"  Handle     : {snippet.get('customUrl', '(não definido)')}")
        print(f"  Inscritos  : {stats.get('subscriberCount', '0')}")
        print(f"  Vídeos     : {stats.get('videoCount', '0')}")
        print(f"  Views      : {stats.get('viewCount', '0')}")
        return

    upload_song(
        service,
        args.song,
        privacy=args.privacy,
        schedule_brt=args.schedule,
        skip_thumb=args.skip_thumb,
        dry_run=False,
    )


if __name__ == "__main__":
    main()
