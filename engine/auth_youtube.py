#!/usr/bin/env python3
"""
Autenticação OAuth 2.0 Isolada · SoundCode.dev (YouTube Data API v3)

Garante isolamento total de credenciais para o canal SoundCode.dev:
- Bloqueia acidentalmente conectar os canais Códice Corporativo ou Fora do Roteiro.
- Grava token exclusivo em config/credentials/token_youtube.json (ignorado no Git).
- Registra o channel_id oficial em canal.json como trava de segurança para uploads futuros.
- Opcionalmente aplica a descrição oficial e o banner do canal (--update-branding).

Uso:
    python -u engine/auth_youtube.py
    python -u engine/auth_youtube.py --update-branding
    python -u engine/auth_youtube.py --manual-url
    python -u engine/auth_youtube.py --exchange-url "http://localhost:8080/?code=..."
"""

import argparse
import json
import os
import sys
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CREDS_DIR = PROJECT_ROOT / "config" / "credentials"
CLIENT_SECRETS_PATH = CREDS_DIR / "client_secrets.json"
TOKEN_PATH = CREDS_DIR / "token_youtube.json"
URL_FILE_PATH = CREDS_DIR / "oauth_url.txt"
VERIFIER_PATH = CREDS_DIR / "oauth_verifier.txt"
STATUS_FILE_PATH = CREDS_DIR / "status_auth.json"
CANAL_JSON_PATH = PROJECT_ROOT / "canal.json"
BANNER_PATH = PROJECT_ROOT / "brand" / "youtube_banner_2560x1440.png"

# Bloqueio de segurança: impede gravar token se o usuário selecionar outro canal do estúdio
FORBIDDEN_CHANNEL_IDS = {
    "UCh0XXlS1_w84DDPtSw47ctQ": "Códice Corporativo",
    "UCVobTJ4pEXRZSfIoK1CI81g": "Fora do Roteiro",
}

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube",
    "https://www.googleapis.com/auth/youtube.force-ssl",
]

OFFICIAL_DESCRIPTION = """{ ılılı } SoundCode.dev — Where music compiles to live code.

Rock, Metal & iconic tracks compiled word-for-word into live 3D IDE code — where audio signal meets software syntax.

🎛️ New Shorts every week
🎸 Drop your track in the comments: $ request("Artist - Song");

// Audio // Syntax // Live."""


def update_description(service, channel_item: dict, instagram_handle: str | None = None) -> None:
    cid = channel_item["id"]
    branding = channel_item.get("brandingSettings", {})
    ch_settings = branding.setdefault("channel", {})
    desc = OFFICIAL_DESCRIPTION
    if instagram_handle:
        clean = instagram_handle.strip().lstrip("@")
        desc = f"{desc}\n\n📸 Instagram: https://instagram.com/{clean}"
    ch_settings["description"] = desc[:1000]

    body = {"id": cid, "brandingSettings": {"channel": ch_settings}}
    service.channels().update(part="brandingSettings", body=body).execute()
    print("✓ Descrição oficial do canal atualizada no YouTube (banner preservado)!", flush=True)


def update_branding(service, channel_item: dict, instagram_handle: str | None = None) -> None:
    cid = channel_item["id"]
    branding = channel_item.get("brandingSettings", {})
    ch_settings = branding.setdefault("channel", {})
    desc = OFFICIAL_DESCRIPTION
    if instagram_handle:
        clean = instagram_handle.strip().lstrip("@")
        desc = f"{desc}\n\n📸 Instagram: https://instagram.com/{clean}"
    ch_settings["description"] = desc[:1000]

    body = {"id": cid, "brandingSettings": {"channel": ch_settings}}

    if BANNER_PATH.exists():
        print(f"🖼️  Enviando banner oficial: {BANNER_PATH.name}...", flush=True)
        media = MediaFileUpload(str(BANNER_PATH), mimetype="image/png", resumable=True)
        banner_res = service.channelBanners().insert(media_body=media).execute()
        banner_url = banner_res.get("url")
        if banner_url:
            body["brandingSettings"]["image"] = {"bannerExternalUrl": banner_url}
            print(f"  [OK] Banner hospedado: {banner_url}", flush=True)

    service.channels().update(part="brandingSettings", body=body).execute()
    print("✓ Descrição oficial (e banner) atualizados no YouTube!", flush=True)


def main():
    parser = argparse.ArgumentParser(description="Autenticação OAuth YouTube · SoundCode.dev")
    parser.add_argument("--expected-id", type=str, help="Opcional: exigir um channel_id específico")
    parser.add_argument("--update-description", action="store_true", help="Atualiza apenas a descrição do canal (preserva banner)")
    parser.add_argument("--update-branding", action="store_true", help="Atualiza descrição e banner do canal após autenticar")
    parser.add_argument("--instagram", type=str, help="Handle do Instagram (ex: @soundcode.dev) para incluir na descrição")
    parser.add_argument("--manual-url", action="store_true", help="Gera URL OAuth manual (localhost:8080)")
    parser.add_argument("--exchange-url", type=str, help="URL de callback para concluir fluxo manual")
    parser.add_argument("--reuse-token", action="store_true", help="Apenas valida o token atual (e aplica --update-branding se pedido)")
    args = parser.parse_args()

    CREDS_DIR.mkdir(parents=True, exist_ok=True)
    if not CLIENT_SECRETS_PATH.exists():
        print(f"❌ ERRO: client_secrets.json não encontrado em: {CLIENT_SECRETS_PATH}", flush=True)
        sys.exit(1)

    creds = None
    if args.reuse_token and TOKEN_PATH.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), SCOPES)
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
            TOKEN_PATH.write_text(creds.to_json(), encoding="utf-8")

    if creds is None:
        flow = InstalledAppFlow.from_client_secrets_file(str(CLIENT_SECRETS_PATH), scopes=SCOPES)

        if args.manual_url:
            flow.redirect_uri = "http://localhost:8080/"
            auth_url, _ = flow.authorization_url(
                access_type="offline",
                prompt="select_account consent",
                include_granted_scopes="true",
            )
            URL_FILE_PATH.write_text(auth_url, encoding="utf-8")
            VERIFIER_PATH.write_text(getattr(flow, "code_verifier", "") or "", encoding="utf-8")
            print(f"[AUTH_URL]: {auth_url}", flush=True)
            return

        if args.exchange_url:
            os.environ["OAUTHLIB_INSECURE_TRANSPORT"] = "1"
            flow.redirect_uri = "http://localhost:8080/"
            if VERIFIER_PATH.exists():
                saved_v = VERIFIER_PATH.read_text(encoding="utf-8").strip()
                if saved_v:
                    flow.code_verifier = saved_v
            flow.fetch_token(authorization_response=args.exchange_url.strip())
            creds = flow.credentials
        else:
            print("=" * 68, flush=True)
            print("🔑 AUTORIZAÇÃO OAUTH 2.0 · SOUNDCODE.DEV (YOUTUBE)", flush=True)
            print("Selecione a conta/canal SoundCode.dev na janela do navegador.", flush=True)
            print("=" * 68, flush=True)
            creds = flow.run_local_server(
                port=0,
                prompt="select_account consent",
                access_type="offline",
                open_browser=True,
                authorization_prompt_message="[AUTH_URL]: {url}",
            )

    service = build("youtube", "v3", credentials=creds)
    res = service.channels().list(part="snippet,brandingSettings,statistics", mine=True).execute()
    items = res.get("items", [])

    if not items:
        msg = "Nenhum canal YouTube encontrado para esta conta (mine=True vazio)."
        print(f"❌ {msg}", flush=True)
        STATUS_FILE_PATH.write_text(json.dumps({"status": "error", "message": msg}, indent=2), encoding="utf-8")
        sys.exit(1)

    channel_item = items[0]
    cid = channel_item["id"]
    snippet = channel_item.get("snippet", {})
    title = snippet.get("title", "")
    custom_url = snippet.get("customUrl", "")
    print(f"\n📺 Canal selecionado: '{title}' ({custom_url or 'sem handle'}) | ID: {cid}", flush=True)

    if cid in FORBIDDEN_CHANNEL_IDS:
        other = FORBIDDEN_CHANNEL_IDS[cid]
        msg = (
            f"BLOQUEIO DE SEGURANÇA: você selecionou '{other}' ({cid}), não o SoundCode.dev! "
            "Token NÃO salvo para proteger o isolamento entre canais."
        )
        print(f"🚨 {msg}", flush=True)
        STATUS_FILE_PATH.write_text(
            json.dumps({"status": "wrong_channel", "channel_id": cid, "channel_title": title}, indent=2),
            encoding="utf-8",
        )
        sys.exit(2)

    if args.expected_id and cid != args.expected_id:
        msg = f"BLOQUEIO: esperado '{args.expected_id}', conectado '{cid}' ('{title}'). Token NÃO salvo."
        print(f"🚨 {msg}", flush=True)
        sys.exit(2)

    TOKEN_PATH.write_text(creds.to_json(), encoding="utf-8")
    print(f"✓ Token isolado salvo em: {TOKEN_PATH}", flush=True)

    canal_data = {
        "id": "soundcode-dev",
        "name": title or "SoundCode.dev",
        "handle": custom_url,
        "channel_id": cid,
        "youtube_url": f"https://www.youtube.com/channel/{cid}",
    }
    CANAL_JSON_PATH.write_text(json.dumps(canal_data, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"✓ Trava de canal gravada em: {CANAL_JSON_PATH}", flush=True)

    if args.update_branding:
        try:
            update_branding(service, channel_item, instagram_handle=args.instagram)
        except Exception as e:
            print(f"⚠️  Aviso ao atualizar branding: {e}", flush=True)
    elif args.update_description:
        try:
            update_description(service, channel_item, instagram_handle=args.instagram)
        except Exception as e:
            print(f"⚠️  Aviso ao atualizar descrição: {e}", flush=True)

    STATUS_FILE_PATH.write_text(
        json.dumps({"status": "success", "channel_id": cid, "channel_title": title, "handle": custom_url}, indent=2),
        encoding="utf-8",
    )
    print("\n🎉 Autenticação do SoundCode.dev concluída com sucesso!", flush=True)


if __name__ == "__main__":
    main()
