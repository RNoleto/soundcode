#!/usr/bin/env python3
"""
Sincronizador Google Drive · SoundCode.dev
Espelha a estrutura oficial do DevNoletoYoutubeStudio no Google Drive:

DevNoletoYoutubeStudio/
└── SoundCode.dev/
    ├── Episodios/
    │   └── <NN>_<Artista>_<Musica>/  (MP4 9:16, thumbs 9:16 & 16:9, QA, preview, spec.json, lyrics.lrc, clip.mp3)
    ├── Identidade do Canal/          (BRAND_GUIDE.md, avatar, banner, showcase, instagram_highlights/)
    └── Arq. Config do Canal/         (AGENTS.md, README.md, DRIVE_LINKS.json)

Uso:
    python -u engine/sync_drive.py
    python -u engine/sync_drive.py --song audioslave_original_fire
    python -u engine/sync_drive.py --dry-run
"""

import argparse
import hashlib
import json
import mimetypes
import sys
from pathlib import Path

from googleapiclient.http import MediaFileUpload

PROJECT_ROOT = Path(__file__).resolve().parent.parent
STUDIO_ROOT = Path(r"D:\Documents\DevNoleto-YouTube-Studio")
DRIVE_REGISTRY_PATH = STUDIO_ROOT / "_studio" / "config" / "drive_registry.json"
LINKS_OUT_PATH = PROJECT_ROOT / "DRIVE_LINKS.json"

STUDIO_DRIVE_ROOT_ID = "1ufoVlHhIWPzewYaC6kKw58lPJCyRZaOC"
CHANNEL_FOLDER_NAME = "SoundCode.dev"

sys.path.insert(0, str(STUDIO_ROOT / "codice-corporativo"))
from tools.google_drive_manager import GoogleDriveManager  # noqa: E402

SONG_ORDER = [
    ("audioslave_original_fire", "01_Audioslave_Original_Fire"),
    ("memory_of_a_melody_mask", "02_Memory_of_a_Melody_Mask"),
    ("mudvayne_not_falling", "03_Mudvayne_Not_Falling"),
    ("slipknot_duality", "04_Slipknot_Duality"),
    ("spiderbait_black_betty", "05_Spiderbait_Black_Betty"),
]


def authenticate_drive():
    cred_candidates = [
        (
            STUDIO_ROOT / "codice-corporativo" / "config" / "credentials" / "client_secrets.json",
            STUDIO_ROOT / "codice-corporativo" / "config" / "credentials" / "token_drive.json",
        ),
        (
            STUDIO_ROOT / "fora-do-roteiro" / "config" / "credentials" / "client_secrets.json",
            STUDIO_ROOT / "fora-do-roteiro" / "config" / "credentials" / "token_drive.json",
        ),
    ]
    for secrets_p, token_p in cred_candidates:
        if secrets_p.exists() and token_p.exists():
            mgr = GoogleDriveManager(client_secrets_path=str(secrets_p), token_path=str(token_p))
            service = mgr.authenticate()
            return mgr, service
    mgr = GoogleDriveManager()
    return mgr, mgr.authenticate()


def set_anyone_reader(service, file_id: str) -> None:
    try:
        service.permissions().create(
            fileId=file_id,
            body={"type": "anyone", "role": "reader"},
            fields="id",
        ).execute()
    except Exception:
        pass


def get_or_create_folder(service, parent_id: str, name: str) -> str:
    safe = name.replace("'", "\\'")
    q = (
        f"'{parent_id}' in parents and name = '{safe}' "
        "and mimeType = 'application/vnd.google-apps.folder' and trashed = false"
    )
    files = service.files().list(q=q, fields="files(id, name)").execute().get("files", [])
    if files:
        fid = files[0]["id"]
        set_anyone_reader(service, fid)
        return fid
    meta = {
        "name": name,
        "mimeType": "application/vnd.google-apps.folder",
        "parents": [parent_id],
    }
    created = service.files().create(body=meta, fields="id").execute()
    fid = created["id"]
    set_anyone_reader(service, fid)
    return fid


def file_md5(path: Path) -> str:
    h = hashlib.md5()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def upload_or_update(service, local_path: Path, folder_id: str, force: bool = False) -> dict:
    safe = local_path.name.replace("'", "\\'")
    q = f"'{folder_id}' in parents and name = '{safe}' and trashed = false"
    existing = service.files().list(q=q, fields="files(id, name, webViewLink, md5Checksum)").execute().get("files", [])

    if existing and not force:
        rem = existing[0]
        if rem.get("md5Checksum") and rem["md5Checksum"] == file_md5(local_path):
            fid = rem["id"]
            link = rem.get("webViewLink", f"https://drive.google.com/file/d/{fid}/view")
            return {"id": fid, "name": local_path.name, "link": link, "status": "Inalterado"}

    mime_type, _ = mimetypes.guess_type(str(local_path))
    if not mime_type:
        mime_type = "application/octet-stream"

    media = MediaFileUpload(str(local_path), mimetype=mime_type, resumable=True, chunksize=8 * 1024 * 1024)

    if existing:
        fid = existing[0]["id"]
        req = service.files().update(fileId=fid, media_body=media, fields="id, name, webViewLink")
        resp = None
        while resp is None:
            _, resp = req.next_chunk()
        status = "Atualizado"
    else:
        meta = {"name": local_path.name, "parents": [folder_id]}
        req = service.files().create(body=meta, media_body=media, fields="id, name, webViewLink")
        resp = None
        while resp is None:
            _, resp = req.next_chunk()
        fid = resp["id"]
        set_anyone_reader(service, fid)
        status = "Novo"

    link = resp.get("webViewLink", f"https://drive.google.com/file/d/{fid}/view")
    return {"id": fid, "name": local_path.name, "link": link, "status": status}


def collect_song_files(song_dir: Path, slug: str) -> list[Path]:
    candidates = [
        song_dir / f"{slug}_code_9x16.mp4",
        song_dir / f"{slug}_silent_9x16.mp4",
        song_dir / f"thumb_9x16_{slug}.jpg",
        song_dir / f"thumb_16x9_{slug}.jpg",
        song_dir / "audit_v4_in_ide.jpg",
        song_dir / f"preview_6frames_{slug}.jpg",
        song_dir / "spec.json",
        song_dir / "lyrics.lrc",
        song_dir / "clip.mp3",
        song_dir / "publish_meta.json",
        song_dir / "instagram_pack.md",
        song_dir / "youtube_upload_log.json",
        song_dir / "instagram_upload_log.json",
    ]
    return [p for p in candidates if p.exists()]


def resolve_songs(filter_slug: str | None) -> list[tuple[str, str, Path]]:
    songs_root = PROJECT_ROOT / "songs"
    known = {slug: label for slug, label in SONG_ORDER}
    result: list[tuple[str, str, Path]] = []

    next_idx = len(SONG_ORDER) + 1
    for slug, label in SONG_ORDER:
        sdir = songs_root / slug
        if sdir.is_dir():
            result.append((slug, label, sdir))

    for sdir in sorted(songs_root.iterdir()):
        if sdir.is_dir() and sdir.name not in known:
            pretty = "_".join(w.capitalize() for w in sdir.name.split("_"))
            result.append((sdir.name, f"{next_idx:02d}_{pretty}", sdir))
            next_idx += 1

    if filter_slug:
        result = [item for item in result if item[0] == filter_slug]
    return result


def main():
    parser = argparse.ArgumentParser(description="Sincroniza SoundCode.dev com Google Drive")
    parser.add_argument("--song", help="Sincroniza apenas uma música específica (slug)")
    parser.add_argument("--force", action="store_true", help="Força re-upload mesmo quando MD5 é idêntico")
    parser.add_argument("--dry-run", action="store_true", help="Apenas lista os arquivos sem enviar")
    args = parser.parse_args()

    brand_dir = PROJECT_ROOT / "brand"
    brand_root_files = sorted([p for p in brand_dir.iterdir() if p.is_file()]) if brand_dir.exists() else []
    highlights_dir = brand_dir / "instagram_highlights"
    highlight_files = sorted([p for p in highlights_dir.iterdir() if p.is_file()]) if highlights_dir.exists() else []
    config_files = [
        p for p in [PROJECT_ROOT / "AGENTS.md", PROJECT_ROOT / "README.md", PROJECT_ROOT / "canal.json"]
        if p.exists()
    ]
    songs = resolve_songs(args.song)

    print("=" * 70)
    print(f"☁️  SYNC GOOGLE DRIVE · {CHANNEL_FOLDER_NAME}")
    print("=" * 70)
    print(f"Identidade do Canal: {len(brand_root_files)} arquivos + {len(highlight_files)} highlights")
    print(f"Arq. Config do Canal: {len(config_files)} arquivos")
    print(f"Episódios/Músicas: {len(songs)} pastas")
    for slug, label, sdir in songs:
        files = collect_song_files(sdir, slug)
        mb = sum(f.stat().st_size for f in files) / (1024 * 1024)
        print(f"  - {label}: {len(files)} arquivos ({mb:.1f} MB)")

    if args.dry_run:
        print("\n[DRY-RUN] Nenhum arquivo enviado.")
        return

    _, service = authenticate_drive()

    ch_id = get_or_create_folder(service, STUDIO_DRIVE_ROOT_ID, CHANNEL_FOLDER_NAME)
    ep_id = get_or_create_folder(service, ch_id, "Episodios")
    cfg_id = get_or_create_folder(service, ch_id, "Arq. Config do Canal")
    brand_id = get_or_create_folder(service, ch_id, "Identidade do Canal")
    hl_id = get_or_create_folder(service, brand_id, "instagram_highlights")

    existing_links = json.loads(LINKS_OUT_PATH.read_text(encoding="utf-8")) if LINKS_OUT_PATH.exists() else {}
    links_data = {
        "channel": CHANNEL_FOLDER_NAME,
        "root_folder_id": ch_id,
        "drive_url": f"https://drive.google.com/drive/folders/{ch_id}",
        "subfolders": {
            "episodios": {"id": ep_id, "url": f"https://drive.google.com/drive/folders/{ep_id}"},
            "arq_config": {"id": cfg_id, "url": f"https://drive.google.com/drive/folders/{cfg_id}"},
            "identidade_visual": {"id": brand_id, "url": f"https://drive.google.com/drive/folders/{brand_id}"},
            "instagram_highlights": {"id": hl_id, "url": f"https://drive.google.com/drive/folders/{hl_id}"},
        },
        "identidade": existing_links.get("identidade", {}) if args.song else {},
        "config": existing_links.get("config", {}) if args.song else {},
        "songs": existing_links.get("songs", {}) if args.song else {},
    }

    if not args.song:
        print("\n[1/3] Enviando Identidade do Canal...")
        for f in brand_root_files:
            res = upload_or_update(service, f, brand_id, force=args.force)
            links_data["identidade"][f.name] = res["link"]
            print(f"  [{res['status']}] {f.name}")
        for f in highlight_files:
            res = upload_or_update(service, f, hl_id, force=args.force)
            links_data["identidade"][f"instagram_highlights/{f.name}"] = res["link"]
            print(f"  [{res['status']}] instagram_highlights/{f.name}")

        print("\n[2/3] Enviando Arq. Config do Canal...")
        for f in config_files:
            res = upload_or_update(service, f, cfg_id, force=args.force)
            links_data["config"][f.name] = res["link"]
            print(f"  [{res['status']}] {f.name}")

    print("\n[3/3] Enviando Episodios (Músicas)...")
    for slug, label, sdir in songs:
        song_folder_id = get_or_create_folder(service, ep_id, label)
        song_entry = {
            "folder_name": label,
            "folder_id": song_folder_id,
            "folder_url": f"https://drive.google.com/drive/folders/{song_folder_id}",
            "files": {},
        }
        print(f"\n  📁 {label}")
        for f in collect_song_files(sdir, slug):
            mb = f.stat().st_size / (1024 * 1024)
            res = upload_or_update(service, f, song_folder_id, force=args.force)
            song_entry["files"][f.name] = res["link"]
            print(f"     [{res['status']}] {f.name} ({mb:.1f} MB)")
        links_data["songs"][slug] = song_entry

    LINKS_OUT_PATH.write_text(json.dumps(links_data, indent=2, ensure_ascii=False), encoding="utf-8")
    # Também envia o DRIVE_LINKS.json para Arq. Config do Canal
    upload_or_update(service, LINKS_OUT_PATH, cfg_id, force=args.force)

    # Atualiza drive_registry.json do Studio se existir
    if DRIVE_REGISTRY_PATH.exists():
        reg = json.loads(DRIVE_REGISTRY_PATH.read_text(encoding="utf-8"))
        reg.setdefault("channels", {})["soundcode-dev"] = {
            "name": CHANNEL_FOLDER_NAME,
            "root_folder_id": ch_id,
            "drive_url": f"https://drive.google.com/drive/folders/{ch_id}",
            "subfolders": {
                "episodios": ep_id,
                "arq_config": cfg_id,
                "identidade_visual": brand_id,
            },
        }
        DRIVE_REGISTRY_PATH.write_text(json.dumps(reg, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"\n[OK] Studio drive_registry.json atualizado: {DRIVE_REGISTRY_PATH}")

    print(f"\n[CONCLUIDO] Pasta no Drive: https://drive.google.com/drive/folders/{ch_id}")
    print(f"[CONCLUIDO] Mapa de links salvo em: {LINKS_OUT_PATH}")


if __name__ == "__main__":
    main()
