# Publicar uma versão nova do ISL BLADE na Google Play

1. Atualize `versionName` em `01_PROJETO_ANDROID_STUDIO/app/build.gradle` (ex.: '1.3').
2. Escreva as novidades em `distribution/whatsnew/whatsnew-pt-BR` (até 500 caracteres).
3. Faça commit no `main`. O workflow **Publicar na Google Play** gera o AAB, assina com a chave de upload
   e envia para produção. O Google ainda revisa a versão antes de ela aparecer para todo mundo.

Segredos do repositório usados (Settings → Secrets and variables → Actions):
- `UPLOAD_KEYSTORE_BASE64` — a chave de upload `ISL_BLADE_chave_upload.jks` em base64
- `UPLOAD_KEYSTORE_PASSWORD` — a senha dessa chave

O acesso à Play Console não usa chave: o GitHub se identifica no Google Cloud pela Federação de identidade
(pool `github-actions`, provedor `github-isl-tricks`, só para este repositório) e age como a conta de serviço
`github-play-publisher@isl-blade.iam.gserviceaccount.com`, que precisa estar convidada na Play Console.
