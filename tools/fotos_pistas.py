"""Procura fotos com licença aberta e apelidos das pistas de data/pistas_brasil.json.

Fontes (licença livre, com crédito):
  1. OpenStreetMap: tags image / wikimedia_commons / wikidata e nomes alternativos
     (alt_name, loc_name, short_name, official_name, old_name, nickname).
  2. Wikimedia Commons: fotos geolocalizadas até 300 m da pista cujo título, categoria
     ou descrição falam de skate/pista/bowl (para não pegar foto de outra coisa).
  3. Wikidata (P18) quando a pista tem item no Wikidata.
  4. Mapillary (CC BY-SA), só se existir o segredo MAPILLARY_TOKEN no GitHub.
Nunca usa foto enviada por usuário do app.
Saída: data/pistas_fotos.json
"""
import json, os, re, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

UA = "ISL-BLADE-app/1.0 (https://github.com/contatoamauriramirez-dotcom/ISL-Tricks)"
KW = re.compile(r"skate|\bbowl\b|half[ -]?pipe|\bpatins\b|patinação|rollerblad|inline skat|pista de (skate|patins|bmx)|mini ?ramp|pump ?track|skatista", re.I)
BAD = re.compile(r"\.(svg|pdf|tif|tiff|ogg|webm|ogv|mp3|djvu|gif)$", re.I)
os.makedirs("data", exist_ok=True)
LOG = open("data/fotos_log.txt", "w")
def log(*a):
    print(*a, flush=True); print(*a, file=LOG); LOG.flush()

def get(url, tries=6):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except Exception as e:
            if i == tries - 1: log("erro", url[:120], repr(e)[:120])
            time.sleep((20 if "429" in repr(e) else 3) * (i + 1))
    return None

def txt(s): return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s or "")).strip()

def commons_info(titles):
    out = []
    for i in range(0, len(titles), 40):
        q = urllib.parse.urlencode({"action": "query", "format": "json", "prop": "imageinfo|categories",
            "titles": "|".join(titles[i:i+40]), "iiprop": "url|extmetadata|mime", "iiurlwidth": 640,
            "cllimit": "max", "clshow": "!hidden"})
        d = get("https://commons.wikimedia.org/w/api.php?" + q)
        for pg in ((d or {}).get("query", {}).get("pages", {}) or {}).values():
            ii = (pg.get("imageinfo") or [{}])[0]
            if not ii.get("thumburl") or not str(ii.get("mime", "")).startswith("image/") or BAD.search(pg.get("title", "")): continue
            md = ii.get("extmetadata", {})
            lic = txt(md.get("LicenseShortName", {}).get("value", ""))
            if not lic or "fair use" in lic.lower(): continue
            cats = " ".join(c.get("title", "") for c in pg.get("categories", []))
            desc = txt(md.get("ImageDescription", {}).get("value", ""))[:300]
            out.append({"u": ii["thumburl"], "a": txt(md.get("Artist", {}).get("value", ""))[:80] or "Wikimedia Commons",
                        "l": lic[:40], "s": ii.get("descriptionurl", ""), "t": pg["title"][5:], "_txt": pg["title"] + " " + cats})
    return out

def commons_near(lat, lon):
    q = urllib.parse.urlencode({"action": "query", "format": "json", "list": "geosearch", "gscoord": f"{lat}|{lon}",
        "gsradius": 300, "gsnamespace": 6, "gslimit": 50})
    d = get("https://commons.wikimedia.org/w/api.php?" + q)
    hits = [h for h in (d or {}).get("query", {}).get("geosearch", []) if not BAD.search(h["title"])]
    if not hits: return []
    dist = {h["title"][5:]: h.get("dist", 999) for h in hits}
    fotos = [f for f in commons_info([h["title"] for h in hits]) if KW.search(f["_txt"])]
    fotos.sort(key=lambda f: dist.get(f["t"], 999))
    return fotos[:3]

def wikidata_p18(qid):
    d = get("https://www.wikidata.org/wiki/Special:EntityData/" + qid + ".json")
    try: return ["File:" + c["mainsnak"]["datavalue"]["value"] for c in d["entities"][qid]["claims"].get("P18", [])[:2]]
    except Exception: return []

MAPILLARY = os.environ.get("MAPILLARY_TOKEN", "").strip()
def mapillary_near(lat, lon):
    if not MAPILLARY: return []
    dl = 0.0008
    q = urllib.parse.urlencode({"access_token": MAPILLARY, "fields": "id,thumb_1024_url,creator",
        "bbox": f"{lon-dl},{lat-dl},{lon+dl},{lat+dl}", "limit": 3})
    d = get("https://graph.mapillary.com/images?" + q, tries=2)
    return [{"u": im["thumb_1024_url"], "a": (im.get("creator") or {}).get("username", "Mapillary"), "l": "CC BY-SA 4.0",
             "s": "https://www.mapillary.com/app/?pKey=" + str(im["id"]), "t": "Mapillary"}
            for im in (d or {}).get("data", [])[:1] if im.get("thumb_1024_url")]

def work(p):
    key = f"park:{p['lat']},{p['lon']}"
    fotos = []
    try:
        if p.get("wc"): fotos += commons_info(["File:" + p["wc"]])
        if p.get("wd"): fotos += commons_info(wikidata_p18(p["wd"]))
        if not fotos: fotos += commons_near(p["lat"], p["lon"])
        if not fotos: fotos += mapillary_near(p["lat"], p["lon"])
    except Exception as e:
        log("falha", key, repr(e)[:100])
    vistos, uniq = set(), []
    for f in fotos:
        if f["u"] in vistos: continue
        vistos.add(f["u"]); f.pop("_txt", None); uniq.append(f)
    r = {}
    if uniq: r["f"] = uniq[:3]
    if p.get("alt"): r["apelidos"] = p["alt"]
    return key, r

def main():
    pistas = json.load(open("data/pistas_brasil.json", encoding="utf-8"))["pistas"]
    log("pistas:", len(pistas), "| mapillary:", "sim" if MAPILLARY else "não")
    res = {}
    with ThreadPoolExecutor(2) as ex:
        for n, (k, r) in enumerate(ex.map(work, pistas), 1):
            if r: res[k] = r
            if n % 100 == 0: log(n, "processadas,", sum(1 for v in res.values() if v.get("f")), "com foto")
    com = sum(1 for v in res.values() if v.get("f"))
    out = {"gerado": time.strftime("%Y-%m-%d"), "fontes": "Wikimedia Commons, Wikidata, OpenStreetMap" + (", Mapillary" if MAPILLARY else ""),
           "total": len(pistas), "com_foto": com, "pistas": res}
    json.dump(out, open("data/pistas_fotos.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    log("FIM: com foto", com, "de", len(pistas), "| com apelido", sum(1 for v in res.values() if v.get("apelidos")))

main()
