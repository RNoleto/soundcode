#!/usr/bin/env python3
"""
Uploader Oficial de Instagram Reels (100% Gratuito) · SoundCode.dev (@soundcode.dev)

Usa a Meta Instagram Graph API v21.0 (gratuita) + hospedagem temporária gratuita
via GitHub Releases (ou URL HTTPS direta informada via --video-url/--cover-url).
Também gera pacotes prontos (--pack) para uso no Meta Business Suite (grátis).

Credenciais (fora do Git, em config/credentials/instagram_creds.json):
{
  "ig_user_id": "2692468247832289",
  "access_token":"EAAmQyR17JuEBTfg7jqkcQqb1W2FCQWidCZCrs91UvPUbhjUAIab15FZBFkL1s4rB5EQx8tnQeCZAL3zLYIjnkfSshmgOVGZBwFHZCITDigyKtCWOIEca4gCbtGdMZCr28Rjtm9ZBwrj69VG6MsWdyzZADe53NNEtGrcSX9hZCO7IeYuwhRV0yDQsV7tX5gk1bwfZBBKTUXTiZApkSIQwXs2f3l7IgtmDnZARBdZCNHWLWVphIOWM6rbpO7HYee5yEYDzm8zlaFSThgEG5qA6Rytjp2qo8H9jZCuZAMZD",
  "github_token": "ghp_... (opcional, para hospedar MP4 temporariamente em GitHub Releases grátis)"
}

Uso:
    python -u engine/upload_instagram.py --exchange-long-lived
    python -u engine/upload_instagram.py --pack
    python -u engine/upload_instagram.py --verify
    python -u engine/upload_instagram.py --song audioslave_original_fire --dry-run
    python -u engine/upload_instagram.py --song audioslave_original_fire
    python -u engine/upload_instagram.py --song audioslave_original_fire --video-url "https://..." --cover-url "https://..."
"""

import argparse
import json
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, r"D:\Documents\DevNoleto-YouTube-Studio\_studio\scripts")
try:
    from studio_env import get_ffmpeg
except Exception:
    get_ffmpeg = None

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CREDS_PATH = PROJECT_ROOT / "config" / "credentials" / "instagram_creds.json"
GRAPH_FB_BASE = "https://graph.facebook.com/v21.0"
GRAPH_IG_BASE = "https://graph.instagram.com/v21.0"
GITHUB_REPO = "RNoleto/soundcode"
TEMP_RELEASE_TAG = "ig-staging-temp"


def get_graph_base(token: str) -> str:
    """Detecta automaticamente se o token é Instagram Login (IGAA...) ou Facebook Login (EAAG...)."""
    return GRAPH_IG_BASE if token.strip().startswith("IG") else GRAPH_FB_BASE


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
            '  {\n    "access_token": "SEU_TOKEN_IGAA_OU_EAAG",\n    "ig_user_id": "OPCIONAL_PARA_IGAA"\n  }'
        )
    creds = json.loads(CREDS_PATH.read_text(encoding="utf-8"))
    if not creds.get("access_token"):
        raise ValueError("instagram_creds.json precisa conter 'access_token'.")
    token = creds["access_token"].strip()
    if not creds.get("ig_user_id"):
        if token.startswith("IG"):
            me = http_json(
                f"{GRAPH_IG_BASE}/me?fields=user_id,id,username&access_token={urllib.parse.quote(token)}"
            )
            creds["ig_user_id"] = str(me.get("user_id") or me.get("id") or "")
            if creds["ig_user_id"]:
                CREDS_PATH.write_text(json.dumps(creds, indent=2, ensure_ascii=False), encoding="utf-8")
        else:
            raise ValueError("instagram_creds.json precisa conter 'ig_user_id' para tokens Facebook Login.")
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


def exchange_long_lived_token() -> dict:
    """Converte token curto (~1h) do Graph API Explorer em Long-Lived Token de 60 dias e descobre o ig_user_id."""
    if not CREDS_PATH.exists():
        raise FileNotFoundError(f"Arquivo ausente: {CREDS_PATH}")
    creds = json.loads(CREDS_PATH.read_text(encoding="utf-8"))
    app_id = str(creds.get("app_id", "")).strip()
    app_secret = str(creds.get("app_secret", "")).strip()
    short_token = str(creds.get("access_token", "")).strip()

    if not app_id or not app_secret or not short_token:
        raise ValueError(
            "Preencha 'app_id', 'app_secret' e 'access_token' em config/credentials/instagram_creds.json "
            "antes de rodar --exchange-long-lived."
        )

    params = urllib.parse.urlencode({
        "grant_type": "fb_exchange_token",
        "client_id": app_id,
        "client_secret": app_secret,
        "fb_exchange_token": short_token,
    })
    res = http_json(f"{GRAPH_FB_BASE}/oauth/access_token?{params}")
    long_token = res.get("access_token")
    if not long_token:
        raise RuntimeError(f"Meta não retornou access_token: {res}")

    expires_sec = int(res.get("expires_in", 60 * 86400))
    creds["access_token"] = long_token
    creds["expires_in_days"] = round(expires_sec / 86400, 1)
    creds["token_updated_at_utc"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    # Descobre automaticamente o ig_user_id se estiver vazio
    if not str(creds.get("ig_user_id", "")).strip():
        accts = http_json(
            f"{GRAPH_FB_BASE}/me/accounts"
            f"?fields=name,instagram_business_account{{id,username}}"
            f"&access_token={urllib.parse.quote(long_token)}"
        )
        for page in accts.get("data", []):
            ig_acc = page.get("instagram_business_account")
            if ig_acc and ig_acc.get("id"):
                creds["ig_user_id"] = str(ig_acc["id"])
                creds["ig_username"] = ig_acc.get("username", "")
                print(f"✓ Conta encontrada: @{ig_acc.get('username')} (ID: {ig_acc['id']})", flush=True)
                break

    CREDS_PATH.write_text(json.dumps(creds, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"✓ Token convertido para Long-Lived ({creds['expires_in_days']} dias) e salvo em: {CREDS_PATH}", flush=True)
    return creds


def verify_account() -> dict:
    creds = load_creds()
    token = creds["access_token"].strip()
    base = get_graph_base(token)
    if base == GRAPH_IG_BASE:
        url = (
            f"{base}/me"
            f"?fields=user_id,id,username,name,followers_count,media_count"
            f"&access_token={urllib.parse.quote(token)}"
        )
    else:
        url = (
            f"{base}/{creds['ig_user_id']}"
            f"?fields=id,username,name,followers_count,media_count"
            f"&access_token={urllib.parse.quote(token)}"
        )
    info = http_json(url)
    print("\n=== CONTA INSTAGRAM CONECTADA ===")
    print(f"  API Base  : {base}")
    print(f"  Username  : @{info.get('username')}")
    print(f"  Nome      : {info.get('name')}")
    print(f"  IG ID     : {info.get('user_id') or info.get('id')}")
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


def prepare_instagram_mp4(src_mp4: Path) -> tuple[bytes, Path | None]:
    """Otimiza MP4 para Meta rupload (+faststart, 48kHz AAC, ~3.8 Mbps / <25MB para subir em <30s)."""
    size_mb = src_mp4.stat().st_size / (1024 * 1024)
    ffmpeg = get_ffmpeg() if get_ffmpeg else None
    if not ffmpeg:
        return src_mp4.read_bytes(), None

    tmp = Path(tempfile.mktemp(prefix="ig_reel_", suffix=".mp4"))
    if size_mb > 24.0:
        print(f"🎞️  Otimizando MP4 para Meta Reels (+faststart, 48kHz, crf 21 ~3.8Mbps | origem {size_mb:.1f} MB)...", flush=True)
        cmd = [
            ffmpeg, "-y", "-i", str(src_mp4),
            "-c:v", "libx264", "-preset", "fast", "-crf", "21",
            "-maxrate", "3800k", "-bufsize", "7600k", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-ar", "48000", "-b:a", "192k",
            "-movflags", "+faststart",
            str(tmp),
        ]
    else:
        cmd = [
            ffmpeg, "-y", "-i", str(src_mp4),
            "-c:v", "copy",
            "-c:a", "aac", "-ar", "48000", "-b:a", "192k",
            "-movflags", "+faststart",
            str(tmp),
        ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    data = tmp.read_bytes()
    print(f"  ✓ Pronto para envio: {len(data) / (1024 * 1024):.1f} MB (+faststart)", flush=True)
    return data, tmp


def resolve_drive_direct_mp4_url(slug: str) -> str | None:
    """Se o MP4 já estiver no DRIVE_LINKS.json, retorna a URL direta Google->Meta (datacenter-to-datacenter)."""
    links_p = PROJECT_ROOT / "DRIVE_LINKS.json"
    if not links_p.exists():
        return None
    try:
        links = json.loads(links_p.read_text(encoding="utf-8"))
        files = links.get("songs", {}).get(slug, {}).get("files", {})
        view_url = files.get(f"{slug}_code_9x16.mp4", "")
        m = re.search(r"/file/d/([^/]+)/", view_url)
        if m:
            fid = m.group(1)
            return f"https://drive.usercontent.google.com/download?id={fid}&export=download&confirm=t"
    except Exception:
        pass
    return None


def publish_reel(slug: str, video_url: str | None = None, cover_url: str | None = None, dry_run: bool = False) -> dict:
    song_dir = PROJECT_ROOT / "songs" / slug
    if not song_dir.is_dir():
        raise FileNotFoundError(f"Pasta não encontrada: {song_dir}")

    data = load_song_ig_data(song_dir)
    if not data["mp4"].exists():
        raise FileNotFoundError(f"MP4 ausente: {data['mp4']}")

    if not video_url:
        video_url = resolve_drive_direct_mp4_url(slug)

    print("=" * 72, flush=True)
    print(f"📱 INSTAGRAM REELS · {slug} (@soundcode.dev)", flush=True)
    print("=" * 72, flush=True)
    print(f"  Vídeo : {data['mp4'].name} ({data['mp4'].stat().st_size / (1024 * 1024):.1f} MB)", flush=True)
    print(f"  Modo  : {'Drive -> Meta URL direta (Master)' if video_url else 'Meta Resumable Upload local'}", flush=True)
    print(f"  Capa  : {data['cover'].name if data['cover'].exists() else '(frame automático)'}", flush=True)
    print(f"  Legenda:\n{data['caption']}\n", flush=True)

    if dry_run:
        print("[DRY-RUN] Nenhum Reel publicado.", flush=True)
        return {"slug": slug, "dry_run": True}

    mp4_bytes, tmp_mp4 = (b"", None) if video_url else prepare_instagram_mp4(data["mp4"])
    try:
        creds = load_creds()
        ig_id = creds["ig_user_id"]
        token = creds["access_token"].strip()
        base = get_graph_base(token)

        if not cover_url and data["cover"].exists():
            # Capa já está versionada no GitHub main (raw URL HTTPS direta e gratuita!)
            cover_url = f"https://raw.githubusercontent.com/{GITHUB_REPO}/main/songs/{slug}/{data['cover'].name}"

        payload = {
            "media_type": "REELS",
            "caption": data["caption"],
            "share_to_feed": "true",
            "access_token": token,
        }
        if cover_url:
            payload["cover_url"] = cover_url

        if video_url:
            payload["video_url"] = video_url
            print(f"📦 Criando container de Reel via URL ({base})...", flush=True)
            created = http_json(f"{base}/{ig_id}/media", method="POST", data=payload)
            creation_id = created["id"]
        else:
            payload["upload_type"] = "resumable"
            print(f"📦 Criando container Resumable Upload na Meta ({base})...", flush=True)
            created = http_json(f"{base}/{ig_id}/media", method="POST", data=payload)
            creation_id = created["id"]
            upload_uri = created.get("uri") or f"https://rupload.facebook.com/ig-api-upload/v21.0/{creation_id}"
            print(f"⬆️  Enviando MP4 direto para os servidores da Meta ({len(mp4_bytes) / (1024 * 1024):.1f} MB)...", flush=True)
            up_req = urllib.request.Request(
                upload_uri,
                data=mp4_bytes,
                headers={
                    "Authorization": f"OAuth {token}",
                    "offset": "0",
                    "file_size": str(len(mp4_bytes)),
                    "Content-Type": "application/octet-stream",
                    "User-Agent": "SoundCodeDev-IG-Uploader/1.0",
                },
                method="POST",
            )
            try:
                with urllib.request.urlopen(up_req, timeout=300) as resp:
                    up_res = json.loads(resp.read().decode("utf-8") or "{}")
                    print(f"  ✓ Upload concluído: {up_res}", flush=True)
            except urllib.error.HTTPError as e:
                err_body = e.read().decode("utf-8", errors="ignore")
                raise RuntimeError(f"HTTP {e.code} no rupload.facebook.com: {err_body}") from e

        print(f"  Container: {creation_id}. Aguardando processamento da Meta...", flush=True)

        for _ in range(60):
            st = http_json(
                f"{base}/{creation_id}?fields=status_code,status&access_token={urllib.parse.quote(token)}"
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
            f"{base}/{ig_id}/media_publish",
            method="POST",
            data={"creation_id": creation_id, "access_token": token},
        )
        media_id = pub["id"]
        permalink_info = http_json(
            f"{base}/{media_id}?fields=id,permalink&access_token={urllib.parse.quote(token)}"
        )
        permalink = permalink_info.get("permalink", "")

        # Publica comentário inicial (pinned comment precisa ser fixado no app, mas já vai postado se houver permissão)
        comment_id = None
        if data["pinned_comment"]:
            try:
                c_res = http_json(
                    f"{base}/{media_id}/comments",
                    method="POST",
                    data={"message": data["pinned_comment"], "access_token": token},
                )
                comment_id = c_res.get("id")
                print(f"💬 Comentário inicial postado (ID: {comment_id}) — basta fixar no app.", flush=True)
            except Exception as e:
                print(f"⚠️  Comentário automático não postado (adicione 'instagram_manage_comments' se quiser): {e}", flush=True)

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
        if tmp_mp4 and tmp_mp4.exists():
            tmp_mp4.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description="Uploader Instagram Reels (100% Grátis) · SoundCode.dev")
    parser.add_argument("--exchange-long-lived", action="store_true", help="Converte token curto (~1h) em token de 60 dias e descobre ig_user_id")
    parser.add_argument("--verify", action="store_true", help="Verifica conexão com @soundcode.dev na Meta Graph API")
    parser.add_argument("--pack", action="store_true", help="Gera instagram_pack.md pronto para copiar/colar (Meta Business Suite)")
    parser.add_argument("--song", type=str, help="Slug da música em songs/<slug>")
    parser.add_argument("--video-url", type=str, help="URL HTTPS direta opcional do MP4")
    parser.add_argument("--cover-url", type=str, help="URL HTTPS direta opcional da capa 9:16")
    parser.add_argument("--dry-run", action="store_true", help="Mostra legenda e plano sem publicar")
    args = parser.parse_args()

    if args.exchange_long_lived:
        exchange_long_lived_token()
        verify_account()
        return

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
