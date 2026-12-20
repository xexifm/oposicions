# Baixa el text oficial d'una norma i el desa a data/normativa/<CLAU>.txt (repositori de
# normativa compartit entre oposicions). Després afegeix "text": "data/normativa/<CLAU>.txt"
# a norms[<CLAU>] de TOTES les oposicions (data/*/temari.json) que tenen aquella clau.
#
# Ús:
#   python3 tools/fetch_norma.py L3_2010 pj l/2010/02/18/3          # Portal Jurídic (PDF en català)
#   python3 tools/fetch_norma.py RD164_2025 boe BOE-A-2025-7190     # BOE, text consolidat (HTML)
#   python3 tools/fetch_norma.py ORDACTCORN bopb 3774883            # anunci del BOPB (PDF)
#   python3 tools/fetch_norma.py ORDDPCORN bopb 128423 --from "PROPOSTA" --to "022004017187"
#   python3 tools/fetch_norma.py X pdf https://.../document.pdf
# Opcions: --from TEXT / --to TEXT retallen el text (útil als butlletins antics amb molts anuncis).
#
# L'identificador BOE es pot trobar amb l'API de dades obertes:
#   https://www.boe.es/datosabiertos/api/legislacion-consolidada?query={"query":{"query_string":{"query":"numero_oficial:164/2025"}}}
# Requereix pdftotext (poppler-utils) per als PDF.
import datetime, glob, html, json, os, re, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'data', 'normativa')

def get(url):
    # curl segueix millor els redireccionaments del Portal Jurídic que urllib
    r = subprocess.run(['curl', '-sSL', '--max-time', '180', '-A', 'Mozilla/5.0 (estudi-oposicions)', url],
                       capture_output=True, check=True)
    return r.stdout

def html_text(s):
    s = re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>', ' ', s)
    s = re.sub(r'(?i)<(br|/p|/div|/h\d|/li|/tr|/td)[^>]*>', '\n', s)
    t = html.unescape(re.sub(r'<[^>]+>', ' ', s))
    t = re.sub(r'[ \t\r]+', ' ', t)
    return '\n'.join(l.strip() for l in t.split('\n') if l.strip())

def boe(bid):
    t = html_text(get(f'https://www.boe.es/buscar/act.php?id={bid}').decode('utf-8', 'ignore'))
    drop = re.compile(r'^(Subir|\[Bloque.*\]|Seleccionar redacción:?|Última actualización.*|Modificación publicada.*|'
                      r'Texto original.*|Texto añadido.*)$')
    lines = [l for l in t.split('\n') if not drop.match(l)]
    t = '\n'.join(lines)
    # comença al títol de la disposició i acaba abans del peu del BOE
    m = re.search(r'\n\[(Preámbulo|Exposición de motivos|Artículos?)[^\]]*\]\n', t) or re.search(r'\nTexto consolidado[^\n]*\n', t)
    a = m.start() if m else 0
    m2 = re.search(r'Texto consolidado : «([^»]*)»', t)
    t = (('Versió consolidada: ' + m2.group(1) + '\n') if m2 else '') + t[a:]
    a = 0
    b = t.find('Este documento es de carácter informativo'); b = b if b > 0 else len(t)
    return t[a:b].strip(), f'https://www.boe.es/buscar/act.php?id={bid}'

def pdf_text(data):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, 'f.pdf'); open(p, 'wb').write(data)
        subprocess.run(['pdftotext', '-enc', 'UTF-8', p, p + '.txt'], check=True)
        return open(p + '.txt', encoding='utf-8', errors='ignore').read()

NOISE = re.compile(r'^(A|B|https://bop\.diba\.cat|CVE \S+|Data \S+|Pàg\. \S+|Núm\. .*|'
                   r'Butlletí Oficial de la Província de Barcelona|BUTLLETÍ OFICIAL DE LA PROVÍNCIA DE BARCELONA.*|'
                   r'Portal Jurídic de Catalunya|\d{1,3}|- ?\d{1,3} ?-|Powered by TCPDF.*|Administració Local|'
                   r'\d+ / \d+ / \d{4}.*|Verificable en .*|cve: .*|BOLETÍN OFICIAL DEL ESTADO|'
                   r'Núm\. \d+ .* Sec\. .*)$')

def tidy(t):
    lines = [l.strip() for l in t.replace('\f', '\n').split('\n')]
    lines = [l for l in lines if l and not NOISE.match(l)]
    out = []
    for l in lines:
        # uneix les línies tallades pel PDF: si l'anterior no acaba en puntuació forta i
        # la nova no comença com un epígraf, és continuació del mateix paràgraf
        if out and not re.search(r'[.:;!?»”)]$', out[-1]) and not re.match(
                r'^(Article|Artículo|Disposici|CAPÍTOL|Capítol|CAPÍTULO|TÍTOL|Títol|TÍTULO|Annex|ANNEX|ANEXO|'
                r'Secció|Sección|\d+(\.\d+)*[.)]? |[a-z]\) |[-•–]|Tabla|Taula)', l):
            if out[-1].endswith('-') and l[:1].islower(): out[-1] = out[-1][:-1] + l
            else: out[-1] += ' ' + l
        else:
            out.append(l)
    return '\n'.join(out)

def pj(eli):
    page = get(f'https://portaljuridic.gencat.cat/eli/es-ct/{eli}').decode('utf-8', 'ignore')
    urls = sorted(set(re.findall(r'https://portaljuridic\.gencat\.cat/eli/es-ct/' + re.escape(eli) + r'/[^"\' ]*?/cat/pdf', page)))
    if not urls: sys.exit(f'no he trobat el PDF en català de {eli}')
    url = urls[-1]   # la versió consolidada més recent (ordre lexicogràfic per data)
    return tidy(pdf_text(get(url))), url

def bopb(aid):
    url = f'https://bop.diba.cat/anunci/descarrega-pdf/{aid}'
    return tidy(pdf_text(get(url))), f'https://bop.diba.cat/anunci/{aid}'

def main():
    args = sys.argv[1:]
    def opt(name):
        if name in args:
            i = args.index(name); v = args[i + 1]; del args[i:i + 2]; return v
    a, b = opt('--from'), opt('--to')
    key, kind, ref = args[:3]
    text, src = {'boe': boe, 'pj': pj, 'bopb': bopb,
                 'pdf': lambda u: (tidy(pdf_text(get(u))), u)}[kind](ref)
    if a: text = text[text.index(a):]
    if b: text = text[:text.index(b)]
    name = None
    for p in sorted(glob.glob(os.path.join(ROOT, 'data', '*', 'temari.json'))):
        raw = open(p, encoding='utf-8').read(); t = json.loads(raw)
        m = re.search(r'\n( +)"', raw); ind = len(m.group(1)) if m else 1   # respecta el sagnat del fitxer
        n = t.get('norms', {}).get(key)
        if n is None: continue
        name = name or n.get('name')
        n['text'] = f'data/normativa/{key}.txt'
        with open(p, 'w', encoding='utf-8') as f:
            json.dump(t, f, ensure_ascii=False, indent=ind); f.write('\n')
        print('enllaçat a', os.path.relpath(p, ROOT))
    os.makedirs(OUT, exist_ok=True)
    head = (f'# {name or key}\n# Font: {src}\n# Baixat: {datetime.date.today().isoformat()} · text informatiu '
            f'extret automàticament; en cas de dubte preval la publicació oficial.\n\n')
    text = text.replace('\u00a0', ' ').replace('\u202f', ' ')   # espais no separables → espai normal (cerques)
    with open(os.path.join(OUT, key + '.txt'), 'w', encoding='utf-8') as f:
        f.write(head + text.strip() + '\n')
    print(f'data/normativa/{key}.txt: {len(text) / 1024:.0f} KB')

if __name__ == '__main__':
    main()
