# Exporta els resums d'una oposició a docs/resums-<muni>.md (un sol fitxer per a
# revisions externes). Ús: python3 tools/export_resums.py cornella-mobilitat
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def table(t):
    out = ['| ' + ' | '.join(t['headers']) + ' |', '|' + '---|' * len(t['headers'])]
    out += ['| ' + ' | '.join(c.replace('|', '/') for c in r) + ' |' for r in t['rows']]
    if t.get('cap'): out.append(f"*{t['cap']}*")
    return out

def main(muni, title=None):
    base = os.path.join(ROOT, 'data', muni)
    t = json.load(open(os.path.join(base, 'temari.json'), encoding='utf-8'))
    r = json.load(open(os.path.join(base, 'resums.json'), encoding='utf-8'))['resums']
    blocks = {k: (v['name'] if isinstance(v, dict) else v) for k, v in t['blocks'].items()}
    L = [f"# {title or 'Resums · ' + muni}", '',
         "Recull dels resums per a revisió. Material d'estudi generat amb IA: cal contrastar-lo amb la normativa vigent.", '']
    for tema in t['temari']:
        res = r.get(str(tema['num']))
        if not res: continue
        L += ['---', '', f"## Tema {tema['num']}. {tema['title']}", f"*Bloc {tema['block']} · {blocks.get(str(tema['block']), '')}*", '']
        srcs = [f"**{k}** ({t['norms'][k]['name']})" for k in tema.get('sources', []) if k in t['norms']]
        if srcs: L += ['Normes: ' + '; '.join(srcs) + '.', '']
        L += [res['intro'], '']
        for s in res['sections']:
            L += [f"### {s['h']}"]
            if s.get('p'): L += [s['p'], '']
            if s.get('list'): L += ['- ' + x for x in s['list']] + ['']
            if s.get('table'): L += table(s['table']) + ['']
            if s.get('p2'): L += [s['p2'], '']
        L += ['### Punts clau']
        for k in res.get('keypoints', []):
            L += [f"- **{k['h']}**: " + '; '.join(k['p'] if isinstance(k['p'], list) else [k['p']])]
        L += ['']
    path = os.path.join(ROOT, 'docs', f'resums-{muni}.md')
    open(path, 'w', encoding='utf-8').write('\n'.join(L))
    print(path, sum(1 for x in t['temari'] if str(x['num']) in r), 'resums')

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
