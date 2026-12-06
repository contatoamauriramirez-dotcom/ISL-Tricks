"""Envia um AAB assinado para a Google Play (sem chave de conta de serviço: usa a identidade
federada do GitHub Actions via google-github-actions/auth).
Uso: python3 tools/play_publish.py <arquivo.aab> <faixa> [--dry-run]
Notas da versão: distribution/whatsnew/whatsnew-pt-BR"""
import sys, json, os, requests, google.auth, google.auth.transport.requests as tr

PKG = "com.itu.isl"
aab, track = sys.argv[1] if len(sys.argv) > 1 else "", sys.argv[2] if len(sys.argv) > 2 else "production"
dry = "--dry-run" in sys.argv
cred, _ = google.auth.default(scopes=["https://www.googleapis.com/auth/androidpublisher"])
cred.refresh(tr.Request())
H = {"Authorization": "Bearer " + cred.token}
API = f"https://androidpublisher.googleapis.com/androidpublisher/v3/applications/{PKG}/edits"

def ok(r, what):
    print(what, r.status_code, r.text[:500])
    r.raise_for_status()
    return r.json() if r.text else {}

edit = ok(requests.post(API, headers=H), "abrir edição:")["id"]
try:
    cur = ok(requests.get(f"{API}/{edit}/tracks/{track}", headers=H), "faixa atual:")
    if dry:
        print("TESTE OK: acesso à Play funcionando (nada foi enviado)")
        requests.delete(f"{API}/{edit}", headers=H); sys.exit(0)
    with open(aab, "rb") as f:
        b = ok(requests.post(f"https://androidpublisher.googleapis.com/upload/androidpublisher/v3/applications/{PKG}/edits/{edit}/bundles?uploadType=media",
                             headers={**H, "Content-Type": "application/octet-stream"}, data=f), "upload do AAB:")
    vc = str(b["versionCode"])
    notes = open("distribution/whatsnew/whatsnew-pt-BR", encoding="utf-8").read().strip()[:500]
    body = {"track": track, "releases": [{"versionCodes": [vc], "status": "completed", "releaseNotes": [{"language": "pt-BR", "text": notes}]}]}
    ok(requests.put(f"{API}/{edit}/tracks/{track}", headers=H, json=body), "faixa:")
    ok(requests.post(f"{API}/{edit}:commit", headers=H), "enviar:")
    print(f"PUBLICADO: versão {vc} enviada para {track} (o Google ainda revisa)")
except SystemExit:
    raise
except Exception:
    requests.delete(f"{API}/{edit}", headers=H)
    raise
