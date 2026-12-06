"""Coloca as pistas (data/pistas_brasil.json) e as fotos/apelidos livres (data/pistas_fotos.json)
dentro do app (02_VERSAO_WEB/ISL_BLADE.html e assets do Android) e gera a versão web."""
import json, os, re, shutil, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = os.path.join(ROOT, '02_VERSAO_WEB', 'ISL_BLADE.html')
d = json.load(open(os.path.join(ROOT, 'data', 'pistas_brasil.json'), encoding='utf-8'))
rows = [[p.get('n', ''), p['lat'], p['lon'], p.get('a', ''), p.get('c', ''), p.get('uf', ''), (1 if p.get('l') else 0) | (2 if p.get('p') else 0)] for p in d['pistas']]
keys = {f"park:{r[1]},{r[2]}" for r in rows}
extra, info = {}, {"gerado": d.get("gerado", ""), "fonte": d.get("fonte", "")}
fp = os.path.join(ROOT, 'data', 'pistas_fotos.json')
bl = os.path.join(ROOT, 'data', 'fotos_bloqueadas.txt')
BLOCK = [l.strip() for l in open(bl, encoding='utf-8') if l.strip() and not l.startswith('#')] if os.path.exists(bl) else []
if os.path.exists(fp):
    f = json.load(open(fp, encoding='utf-8'))
    for k, v in f.get('pistas', {}).items():
        if k not in keys: continue
        e = {}
        fs = [ph for ph in v.get('f', []) if not any(str(ph.get('t', '')).startswith(b) for b in BLOCK)]
        if fs: e['f'] = [{x: y for x, y in ph.items() if x in ('u', 'a', 'l', 's')} for ph in fs[:3]]
        if v.get('apelidos'): e['apelidos'] = v['apelidos'][:4]
        if e: extra[k] = e
    info['fotos'] = f.get('gerado', '')
html = open(src, encoding='utf-8').read()
def put(name, value):
    global html
    pat = re.compile(r'const ' + name + r'=.*?;\n', re.S)
    assert len(pat.findall(html)) == 1, name
    html = pat.sub(lambda m: 'const ' + name + '=' + json.dumps(value, ensure_ascii=False, separators=(',', ':')) + ';\n', html, count=1)
put('BR_SKATEPARKS', rows); put('BR_PARK_EXTRA', extra); put('BR_SKATEPARKS_INFO', info)
open(src, 'w', encoding='utf-8').write(html)
shutil.copy(src, os.path.join(ROOT, '01_PROJETO_ANDROID_STUDIO', 'app', 'src', 'main', 'assets', 'index.html'))
subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'build_web.py')], check=True)
print('pistas', len(rows), '| com foto', sum(1 for v in extra.values() if v.get('f')), '| com apelido', sum(1 for v in extra.values() if v.get('apelidos')))
