# Rotina diária de notícias ISL BLADE

1. Ler `data/news.json` (notícias já publicadas pela rotina) e os artigos fixos `ISL_FEATURED` em `02_VERSAO_WEB/ISL_BLADE.html` para não repetir assunto.
2. Buscar notícias **novas** (últimos ~7 dias) de aggressive inline / blading / roller freestyle: World Skate, Blading Cup, Winterclash, CBHP/CBSK/CSB, federações, be-mag, rollernews, ONE Blade Magazine, eventos no Brasil.
3. Só publicar o que tiver **fonte confiável e verificável** (de preferência oficial). Na dúvida, não publica. Sem notícia nova: não publica nada.
4. Escrever em português, sempre "aggressive inline" (nunca "patins agressivo"). Datas e resultados exatamente como na fonte. Eventos passados no passado.
5. Adicionar o artigo em `data/news.json` (lista JSON) no formato:
   `{"id": 91xxxx, "category": "Competições"|"Eventos"|"Notícias", "created": "AAAA-MM-DDTHH:MM:SS", "title": "...", "summary": "...", "body": "parágrafos separados por \n\n", "sources": [["Nome da fonte","https://..."]], "cover": ["PALAVRA1","PALAVRA2","Cidade · País","Data","Selo"]}`
   O id é o maior id existente + 1 (começando em 910001). O app e o site leem esse arquivo sozinhos.
6. Gerar a imagem: `cd tools/instagram && NODE_PATH=$(npm root -g) node render_noticia.js '{"tag":"Notícia","l1":"...","l2":"...","k":"Cidade · País","w":"PALAVRA"}' ../../docs/instagram/news-<id>.jpg`
   - Nunca usar fotos de terceiros nem fotos dos patinadores da ISL em notícia.
   - Títulos curtos (2 linhas), palavra grande `w` com até ~8 caracteres.
7. Commit e push no `main` (git -c user.name=Claude -c user.email=noreply@anthropic.com).
8. Publicar no Instagram @islblade pelo Buffer (canal 6b0c8dfd8541f09ecbea0995), mode shareNow, imagem por URL
   `https://raw.githubusercontent.com/contatoamauriramirez-dotcom/ISL-Tricks/main/docs/instagram/news-<id>.jpg`,
   metadata `{"instagram":{"type":"post","shouldShareToFeed":true}}`, legenda com fonte citada, chamada para o app
   ("📲 ISL BLADE grátis no Google Play (link na bio).") e hashtags `#aggressiveinline #blading #rollerblading #patins #islblade #isl`.
9. No máximo 1 post por dia.
