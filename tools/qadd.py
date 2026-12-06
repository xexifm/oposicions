# Helper per afegir preguntes tipus test a data/<muni>/questions.json.
#
# Rota la posició de la resposta correcta (0→1→2→3…) i valida que les
# longituds de correcta i distractors quedin equilibrades (<12% de diferència),
# que els ids i els enunciats siguin únics i que hi hagi 4 opcions.
#
# Ús típic (un script per lot, p. ex. q_51_60.py):
#     import sys; sys.path.insert(0, 'tools')
#     from qadd import load, save, add, validate, POS, set_muni
#     set_muni('montornes')       # per defecte ja és 'montornes'
#     d = load(); POS[0] = 0
#     add(d, 51, 11, "Enunciat?", "correcta", ["d1","d2","d3"], "explic", "TRLUC", "Art. 73 TRLUC")
#     ...
#     validate(d, set(range(51, 61)))   # valida abans de desar
#     save(d)
import json, os

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MUNI = ['montornes']
POS = [0]

def set_muni(m):
    MUNI[0] = m

def _path():
    return os.path.join(_ROOT, 'data', MUNI[0], 'questions.json')

def load():
    with open(_path(), encoding='utf-8') as f:
        return json.load(f)

def save(d):
    with open(_path(), 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
        f.write('\n')

def add(d, theme, block, qtext, correct, distractors, explain, source, article):
    assert len(distractors) == 3, f"calen 3 distractors: {qtext[:40]}"
    idx = POS[0] % 4; POS[0] += 1
    options = list(distractors)
    options.insert(idx, correct)
    n = sum(1 for x in d['questions'] if x['theme'] == theme)
    q = {
        'id': f"t{theme:02d}q{n+1}",   # 3 xifres si cal (t101q1)
        'theme': theme, 'block': block,
        'q': qtext, 'options': options, 'correct': idx,
        'explain': explain, 'source': source, 'article': article,
    }
    d['questions'].append(q)
    return q

def validate(d, themes):
    qs = [x for x in d['questions'] if x['theme'] in themes]
    ids = [x['id'] for x in d['questions']]
    assert len(ids) == len(set(ids)), 'ids duplicats'
    texts = [x['q'] for x in d['questions']]
    assert len(texts) == len(set(texts)), 'enunciats duplicats: ' + str([t for t in texts if texts.count(t) > 1][:2])
    pos = {0: 0, 1: 0, 2: 0, 3: 0}
    cl, dl = [], []
    for x in qs:
        assert len(x['options']) == 4 and 0 <= x['correct'] <= 3
        pos[x['correct']] += 1
        cl.append(len(x['options'][x['correct']]))
        for i, o in enumerate(x['options']):
            if i != x['correct']: dl.append(len(o))
    ca, da = sum(cl) / len(cl), sum(dl) / len(dl)
    # Biaix per pregunta (la mitjana pot amagar-lo): quantes vegades la correcta és
    # l'opció MÉS LLARGA o la MÉS CURTA de les quatre. A l'atzar seria ~25 %.
    # (estrictament: si hi ha empat, com «20 µg/m³» / «40 µg/m³», la longitud no delata res)
    def _strict(x, f):
        c = len(x['options'][x['correct']])
        others = [len(o) for i, o in enumerate(x['options']) if i != x['correct']]
        return c > max(others) if f == 'max' else c < min(others)
    longest = sum(1 for x in qs if _strict(x, 'max'))
    shortest = sum(1 for x in qs if _strict(x, 'min'))
    print(f"temes {min(themes)}-{max(themes)}: {len(qs)} preguntes; posicions {pos}; correcta {ca:.0f} ch vs distractors {da:.0f} ch;"
          f" correcta més llarga {longest}/{len(qs)}, més curta {shortest}/{len(qs)}")
    assert abs(ca - da) / max(ca, da) < 0.12, f'longituds desequilibrades: {ca:.0f} vs {da:.0f} (escurça les correctes)'
    if len(qs) >= 10:
        assert longest / len(qs) <= 0.40, f'la correcta és la més llarga en {longest}/{len(qs)} preguntes (màx. 40 %): escurça-les'
        assert shortest / len(qs) <= 0.40, f'la correcta és la més curta en {shortest}/{len(qs)} preguntes (màx. 40 %)'
    for x in qs:
        opts = [o.strip().lower() for o in x['options']]
        assert len(set(opts)) == 4, f"opcions repetides a {x['id']}"
        assert not any(o.startswith(('totes les anteriors', 'cap de les anteriors', 'totes són', 'cap és')) for o in opts), \
            f"{x['id']}: evita «totes/cap de les anteriors»"
        blob = x['q'] + ' '.join(x['options']) + x['explain']
        assert '**' not in blob, f"{x['id']}: no s'usa ** (MAJÚSCULES per remarcar)"
        assert x['explain'] and len(x['explain']) >= 120, f"{x['id']}: explicació massa curta"
        assert x.get('article'), f"{x['id']}: falta l'article o la font concreta"
