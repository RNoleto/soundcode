#!/usr/bin/env python3
"""
Uploader Oficial de Instagram Reels (100% Gratuito) · SoundCode.dev (@soundcode.dev)

Usa a Meta Instagram Graph API v21.0 (gratuita) + hospedagem temporária gratuita
via GitHub Releases (ou URL HTTPS direta informada via --video-url/--cover-url).
Também gera pacotes prontos (--pack) para uso no Meta Business Suite (grátis).

Credenciais (fora do Git, em config/credentials/instagram_creds.json):
{
  "ig_user_id": "17841400000000000",
  "access_token": "EAAG...",
  "github_token": "ghp_... (opcional, para hospedar MP4 temporariamente em GitHub Releases grátis)"
}

Uso:
    python -u engine/upload_instagram.py --pack
    python -u engine/upload_instagram.py --verify
    python -u engine/upload_instagram.py --song audioslave_original_fire --dry-run
    python -u engine/upload_instagram.py --song audioslave_original_fire
    python -u engine/upload_instagram.py --song audioslave_original_fire --video-url "https://..." --cover-url "https://..."
"""

import argparse
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CREDS_PATH = PROJECT_ROOT / "config" / "credentials" / "instagram_creds.json"
GRAPH_BASE = "https://graph.facebook.com/v21.0"
GITHUB_REPO = "RNoleto/soundcode"
TEMP_RELEASE_TAG = "ig-staging-temp"


def http_json(url: str, method: str = "GET", data: dict | None = None, headers: dict | None = None) -> dict:
    req_headers = {"User-Agent": "SoundCodeDev-IG-Uploader/1.0"}
    if headers:
        req_headers.update(headers)

    body = None
    if data is not None:
        if req_headers.get("Content-Type") == "application/json":
            body = json.dumps(data).encode("utf-8")
        else:
            body = urllib.parse.urlencode(data).encode("utf-8")
            req_headers.setdefault("Content-Type", "application/x-www-form-urlencoded")

    req = urllib.request.Request(url, data=body, headers=req_headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw.strip() else {}
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="ignore")
        raise RuntimeError(f"HTTP {e.code} em {url}: {err_body}") from e


def load_creds() -> dict:
    if not CREDS_PATH.exists():
        raise FileNotFoundError(
            f"Arquivo de credenciais ausente: {CREDS_PATH}\n"
            "Crie config/credentials/instagram_creds.json com:\n"
            '  {\n    "ig_user_id": "SEU_IG_USER_ID",\n    "access_token": "SEU_LONG_LIVED_TOKEN"\n  }'
        )
    creds = json.loads(CREDS_PATH.read_text(encoding="utf-8"))
    if not creds.get("ig_user_id") or not creds.get("access_token"):
        raise ValueError("instagram_creds.json precisa conter 'ig_user_id' e 'access_token'.")
    return creds


def load_song_ig_data(song_dir: Path) -> dict:
    meta_path = song_dir / "publish_meta.json"
    spec_path = song_dir / "spec.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
    spec = json.loads(spec_path.read_text(encoding="utf-8")) if spec_path.exists() else {}

    slug = song_dir.name
    caption = meta.get("instagram_caption") or meta.get("description") or f"{spec.get('track')} — {spec.get('artist')}"
    pinned = meta.get("pinned_comment", "")
    mp4 = song_dir / f"{slug}_code_9x16.mp4"
    cover = song_dir / f"thumb_9x16_{slug}.jpg"
    return {
        "slug": slug,
        "artist": spec.get("artist", ""),
        "track": spec.get("track", ""),
        "caption": caption,
        "pinned_comment": pinned,
        "mp4": mp4,
        "cover": cover,
    }


def upload_temp_github_asset(gh_token: str, file_path: Path, content_type: str) -> tuple[str, int]:
    """Hospeda arquivo temporariamente em uma GitHub Release gratuita (URL HTTPS direta para a Meta)."""
    gh_headers = {
        "Authorization": f"Bearer {gh_token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    rel_url = f"https://api.github.com/repos/{GITHUB_REPO}/releases/tags/{TEMP_RELEASE_TAG}"
    try:
        rel = http_json(rel_url, headers=gh_headers)
    except RuntimeError:
        rel = http_json(
            f"https://api.github.com/repos/{GITHUB_REPO}/releases",
            method="POST",
            data={
                "tag_name": TEMP_RELEASE_TAG,
                "name": "Instagram Staging (Temp)",
                "body": "Temporary staging release for Meta Instagram Graph API direct media ingestion.",
                "prerelease": True,
            },
            headers={**gh_headers, "Content-Type": "application/json"},
        )

    # Remove asset antigo com mesmo nome se existir
    for asset in rel.get("assets", []):
        if asset.get("name") == file_path.name:
            http_json(
                f"https://api.github.com/repos/{GITHUB_REPO}/releases/assets/{asset['id']}",
                method="DELETE",
                headers=gh_headers,
            )

    upload_base = rel["upload_url"].split("{", 1)[0]
    up_url = f"{upload_base}?name={urllib.parse.quote(file_path.name)}"
    req = urllib.request.Request(
        up_url,
        data=file_path.read_bytes(),
        headers={**gh_headers, "Content-Type": content_type},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=300) as resp:
        uploaded = json.loads(resp.read().decode("utf-8"))
    return uploaded["browser_download_url"], int(uploaded["id"])


def delete_temp_github_asset(gh_token: str, asset_id: int) -> None:
    gh_headers = {
        "Authorization": f"Bearer {gh_token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    try:
        http_json(
            f"https://api.github.com/repos/{GITHUB_REPO}/releases/assets/{asset_id}",
            method="DELETE",
            headers=gh_headers,
        )
    except Exception:
        pass


def verify_account() -> dict:
    creds = load_creds()
    url = (
        f"{GRAPH_BASE}/{creds['ig_user_id']}"
        f"?fields=id,username,name,followers_count,media_count"
        f"&access_token={urllib.parse.quote(creds['access_token'])}"
    )
    info = http_json(url)
    print("\n=== CONTA INSTAGRAM CONECTADA ===")
    print(f"  Username  : @{info.get('username')}")
    print(f"  Nome      : {info.get('name')}")
    print(f"  IG ID     : {info.get('id')}")
    print(f"  Seguidores: {info.get('followers_count', 0)}")
    print(f"  Posts     : {info.get('media_count', 0)}")
    return info


def generate_packs(filter_slug: str | None = None) -> None:
    songs_root = PROJECT_ROOT / "songs"
    for song_dir in sorted(songs_root.iterdir()):
        if not song_dir.is_dir():
            continue
        if filter_slug and song_dir.name != filter_slug:
            continue
        if not (song_dir / "spec.json").exists():
            continue
        data = load_song_ig_data(song_dir)
        md = (
            f"# Instagram Reels Pack — {data['artist']} · {data['track']}\n\n"
            f"- **Vídeo 9:16:** `{data['mp4'].name}`\n"
            f"- **Capa (Grid 1:1 centralizado):** `{data['cover'].name}`\n\n"
            f"## Legenda (copiar e colar)\n```text\n{data['caption']}\n```\n\n"
            f"## Comentário Fixado (Pinned Comment)\n```text\n{data['pinned_comment']}\n```\n"
        )
        out = song_dir / "instagram_pack.md"
        out.write_text(md, encoding="utf-8")
        print(f"[OK] {out}", flush=True)


def publish_reel(slug: str, video_url: str | None = None, cover_url: str | None = None, dry_run: bool = False) -> dict:
    song_dir = PROJECT_ROOT / "songs" / slug
    if not song_dir.is_dir():
        raise FileNotFoundError(f"Pasta não encontrada: {song_dir}")

    data = load_song_ig_data(song_dir)
    if not data["mp4"].exists():
        raise FileNotFoundError(f"MP4 ausente: {data['mp4']}")

    print("=" * 72, flush=True)
    print(f"📱 INSTAGRAM REELS · {slug} (@soundcode.dev)", flush=True)
    print("=" * 72, flush=True)
    print(f"  Vídeo : {data['mp4'].name} ({data['mp4'].stat().st_size / (1024 * 1024):.1f} MB)", flush=True)
    print(f"  Capa  : {data['cover'].name if data['cover'].exists() else '(frame automático)'}", flush=True)
    print(f"  Legenda:\n{data['caption']}\n", flush=True)

    if dry_run:
        print("[DRY-RUN] Nenhum Reel publicado.", flush=True)
        return {"slug": slug, "dry_run": True}

    creds = load_creds()
    ig_id = creds["ig_user_id"]
    token = creds["access_token"]
    gh_token = creds.get("github_token", "").strip()
    temp_assets: list[int] = []

    try:
        if not video_url:
            if not gh_token:
                raise ValueError(
                    "Informe --video-url (URL HTTPS direta do MP4) ou adicione 'github_token' em "
                    "config/credentials/instagram_creds.json para staging gratuito via GitHub Releases."
                )
            print("⬆️  Hospedando MP4 temporariamente em GitHub Release (grátis)...", flush=True)
            video_url, vid_aid = upload_temp_github_asset(gh_token, data["mp4"], "video/mp4")
            temp_assets.append(vid_aid)
            if not cover_url and data["cover"].exists():
                # Capa já está versionada no GitHub main (raw URL gratuita!)
                cover_url = f"https://raw.githubusercontent.com/{GITHUB_REPO}/main/songs/{slug}/{data['cover'].name}"

        print("📦 Criando container de Reel na Meta Graph API...", flush=True)
        payload = {
            "media_type": "REELS",
            "video_url": video_url,
            "caption": data["caption"],
            "share_to_feed": "true",
            "access_token": token,
        }
        if cover_url:
            payload["cover_url"] = cover_url

        created = http_json(f"{GRAPH_BASE}/{ig_id}/media", method="POST", data=payload)
        creation_id = created["id"]
        print(f"  Container criado: {creation_id}. Aguardando processamento da Meta...", flush=True)

        for _ in range(45):
            st = http_json(
                f"{GRAPH_BASE}/{creation_id}?fields=status_code,status&access_token={urllib.parse.quote(token)}"
            )
            code = st.get("status_code")
            if code == "FINISHED":
                break
            if code in ("ERROR", "EXPIRED"):
                raise RuntimeError(f"Meta falhou ao processar vídeo: {st}")
            time.sleep(5)
        else:
            raise TimeoutError("Tempo limite aguardando processamento do Reel pela Meta.")

        print("🚀 Publicando Reel em @soundcode.dev...", flush=True)
        pub = http_json(
            f"{GRAPH_BASE}/{ig_id}/media_publish",
            method="POST",
            data={"creation_id": creation_id, "access_token": token},
        )
        media_id = pub["id"]
        permalink_info = http_json(
            f"{GRAPH_BASE}/{media_id}?fields=id,permalink&access_token={urllib.parse.quote(token)}"
        )
        permalink = permalink_info.get("permalink", "")

        # Publica comentário fixado (pinned comment precisa ser fixado no app, mas já vai postado!)
        comment_id = None
        if data["pinned_comment"]:
            try:
                c_res = http_json(
                    f"{GRAPH_BASE}/{media_id}/comments",
                    method="POST",
                    data={"message": data["pinned_comment"], "access_token": token},
                )
                comment_id = c_res.get("id")
                print(f"💬 Comentário inicial postado (ID: {comment_id}) — basta fixar no app.", flush=True)
            except Exception as e:
                print(f"⚠️  Não foi possível postar o comentário automático: {e}", flush=True)

        result = {
            "slug": slug,
            "media_id": media_id,
            "permalink": permalink,
            "comment_id": comment_id,
            "published_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }
        log_path = song_dir / "instagram_upload_log.json"
        log_path.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"\n✓ Reel publicado com sucesso! {permalink}", flush=True)
        return result
    finally:
        if gh_token:
            for aid in temp_assets:
                delete_temp_github_asset(gh_token, aid)


def main():
    parser = argparse.ArgumentParser(description="Uploader Instagram Reels (100% Grátis) · SoundCode.dev")
    parser.add_argument("--verify", action="store_true", help="Verifica conexão com @soundcode.dev na Meta Graph API")
    parser.add_argument("--pack", action="store_true", help="Gera instagram_pack.md pronto para copiar/colar (Meta Business Suite)")
    parser.add_argument("--song", type=str, help="Slug da música em songs/<slug>")
    parser.add_argument("--video-url", type=str, help="URL HTTPS direta opcional do MP4")
    parser.add_argument("--cover-url", type=str, help="URL HTTPS direta opcional da capa 9:16")
    parser.add_argument("--dry-run", action="store_true", help="Mostra legenda e plano sem publicar")
    args = parser.parse_args()

    if args.pack:
        generate_packs(filter_slug=args.song)
        return

    if args.verify:
        verify_account()
        return

    if args.song:
        publish_reel(args.song, video_url=args.video_url, cover_url=args.cover_url, dry_run=args.dry_run)
        return

    parser.print_help()


if __name__ == "__main__":
    main()
