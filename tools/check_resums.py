# Valida els resums d'una oposició (data/<muni>/resums.json) amb les regles de la
# guia de contingut (secció 2). Ús:
#     python3 tools/check_resums.py cornella-mobilitat            # tots els resums
#     python3 tools/check_resums.py cornella-mobilitat 101-105    # només uns temes
# Comprova: claus permeses, taules quadrades, cap ** ni nota de dubte, mida mínima
# (~4 KB), 5-7 seccions numerades, keypoints, i que les normes del temari (sources)
# existeixin a norms. Surt amb codi 1 si hi ha errors.
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEC_KEYS = {'h', 'p', 'list', 'table', 'p2'}
DOUBT = re.compile(r'(\?\s*—|cal verificar|comprovar|correcci[oó]:|\.\.\.\s*\?|\bTODO\b|\bXXX\b)', re.I)

def rng(arg):
    out = set()
    for part in arg.split(','):
        a, _, b = part.partition('-')
        out |= set(range(int(a), int(b or a) + 1))
    return out

def main(muni, only=None):
    d = json.load(open(os.path.join(ROOT, 'data', muni, 'resums.json'), encoding='utf-8'))
    t = json.load(open(os.path.join(ROOT, 'data', muni, 'temari.json'), encoding='utf-8'))
    norms, tem = t.get('norms', {}), {x['num']: x for x in t['temari']}
    errs, sizes = [], {}
    for k, r in d['resums'].items():
        n = int(k)
        if only and n not in only: continue
        e = lambda m: errs.append(f'tema {n}: {m}')
        if n not in tem: e('no és al temari')
        for s in tem.get(n, {}).get('sources', []):
            if s not in norms: e(f'font {s} no és a norms')
        size = len(json.dumps(r, ensure_ascii=False).encode('utf-8')); sizes[n] = size
        if size < 4000: e(f'resum curt ({size} B < 4 KB)')
        if not r.get('intro'): e('falta intro')
        secs = r.get('sections', [])
        if not 5 <= len(secs) <= 7: e(f'{len(secs)} seccions (calen 5-7)')
        for i, s in enumerate(secs, 1):
            extra = set(s) - SEC_KEYS
            if extra: e(f'secció {i}: claus no permeses {extra}')
            if not re.match(r'^\d+\. ', s.get('h', '')): e(f'secció {i}: el títol ha de començar per «{i}. »')
            tb = s.get('table')
            if tb:
                w = len(tb['headers'])
                for row in tb['rows']:
                    if len(row) != w: e(f'secció {i}: fila de {len(row)} cel·les amb {w} capçaleres: {row[0][:30]}')
        if not r.get('keypoints'): e('falten keypoints')
        blob = json.dumps(r, ensure_ascii=False)
        if '**' in blob: e('conté ** (cal MAJÚSCULES)')
        m = DOUBT.search(blob)
        if m: e(f'possible nota de dubte: «{m.group(0)}»')
    for n in sorted(sizes): print(f'tema {n}: {sizes[n]/1024:.1f} KB')
    print('\n'.join(errs) or 'resums OK')
    return 1 if errs else 0

if __name__ == '__main__':
    sys.exit(main(sys.argv[1], rng(sys.argv[2]) if len(sys.argv) > 2 else None))
