#!/usr/bin/env python3
"""Genera un paquet Anki (.apkg) amb les preguntes d'una oposició.

Ús:  python3 tools/anki_export.py cornella
Sortida: anki/<muni>.apkg  (cal `pip install genanki`)

- Dues branques, amb un subdeck per tema dins d'un deck per bloc:
    <Oposició>::1 Xifres i conceptes::<Bloc>::<Tema>   (fitxes de conceptes de
        data/<muni>/conceptes.json i fitxes de buits de data/<muni>/fitxes.json)
    <Oposició>::2 Preguntes de l'app::<Bloc>::<Tema>   (una nota per pregunta del banc)
- Cada pregunta del banc és una nota (anvers: enunciat; revers: resposta,
  explicació i font). Les preguntes que només tenen sentit amb les opcions
  («quina d'aquestes…», «NO», «FALSA»…) mostren les opcions a l'anvers.
- Les notes tenen un GUID estable (derivat de l'id de la pregunta): si es torna
  a generar i importar el paquet, Anki actualitza les targetes sense perdre
  l'historial de repàs.
- Etiquetes: tema::T101, bloc::B06, norma::<CLAU>, conceptes, xifres, preguntes.
"""
import html
import json
import os
import re
import sys

import genanki

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

NAMES = {'cornella': "Cornellà · Enginyer/a d'activitats"}

# Identificadors fixos: no els canviïs o Anki crearà decks i tipus de nota nous.
MODEL_ID = 1734567001
DECK_BASE = 1734568000000

NEEDS_OPTIONS = re.compile(
    r"d'aquest|d'aquesta|següent|d'entre (els|les)|\bFALS|INCORRECT|\bNO\b|EXCEPTE|"
    r"\bfalsa\b|\bincorrecta\b|\bfals\b")

CSS = """
.card { font-family: -apple-system, 'Segoe UI', Roboto, sans-serif; font-size: 19px;
  line-height: 1.45; color: #1d2327; background: #fbfaf7; text-align: left;
  max-width: 680px; margin: 0 auto; padding: 8px 14px; }
.nightMode.card, .night_mode .card { color: #e8e6e1; background: #1f2123; }
.tema { font-size: 13px; color: #6b6f73; margin-bottom: 10px; }
.q { font-weight: 600; }
ol.opts { margin: 12px 0 0 0; padding-left: 26px; }
ol.opts li { margin: 4px 0; }
.ans { margin-top: 6px; padding: 10px 12px; border-left: 4px solid #2f7d5b;
  background: rgba(47,125,91,.09); font-weight: 600; }
.exp { margin-top: 12px; font-size: 16px; }
.font { margin-top: 12px; font-size: 13px; color: #6b6f73; }
hr#answer { border: 0; border-top: 1px solid #c9c6bf; margin: 14px 0; }
"""

MODEL = genanki.Model(
    MODEL_ID, 'Oposicions · pregunta',
    fields=[{'name': n} for n in
            ('Pregunta', 'Opcions', 'Resposta', 'Explicacio', 'Font', 'Tema', 'Id')],
    templates=[{
        'name': 'Pregunta → resposta',
        'qfmt': '<div class="tema">{{Tema}}</div><div class="q">{{Pregunta}}</div>'
                '{{#Opcions}}{{Opcions}}{{/Opcions}}',
        'afmt': '{{FrontSide}}<hr id="answer"><div class="ans">{{Resposta}}</div>'
                '<div class="exp">{{Explicacio}}</div>'
                '{{#Font}}<div class="font">{{Font}}</div>{{/Font}}',
    }],
    css=CSS,
    sort_field_index=6,
)

CLOZE_ID = 1734567002

CLOZE = genanki.Model(
    CLOZE_ID, 'Oposicions · xifra clau',
    model_type=genanki.Model.CLOZE,
    fields=[{'name': n} for n in ('Text', 'Font', 'Tema', 'Id')],
    templates=[{
        'name': 'Buit',
        'qfmt': '<div class="tema">{{Tema}}</div><div class="q">{{cloze:Text}}</div>',
        'afmt': '<div class="tema">{{Tema}}</div><div class="q">{{cloze:Text}}</div>'
                '{{#Font}}<div class="font">{{Font}}</div>{{/Font}}',
    }],
    css=CSS + ".cloze { color: #2f7d5b; font-weight: 700; }",
    sort_field_index=3,
)

CONCEPT_ID = 1734567003

CONCEPT = genanki.Model(
    CONCEPT_ID, 'Oposicions · concepte',
    fields=[{'name': n} for n in ('Pregunta', 'Resposta', 'Font', 'Tema', 'Id')],
    templates=[{
        'name': 'Concepte',
        'qfmt': '<div class="tema">{{Tema}}</div><div class="q">{{Pregunta}}</div>',
        'afmt': '{{FrontSide}}<hr id="answer"><div class="ans">{{Resposta}}</div>'
                '{{#Font}}<div class="font">{{Font}}</div>{{/Font}}',
    }],
    css=CSS,
    sort_field_index=4,
)


def esc(s):
    return html.escape(s, quote=False)


def short(title, n=70):
    title = title.strip().rstrip('.')
    return title if len(title) <= n else title[:n - 1].rsplit(' ', 1)[0] + '…'


def theme_code(n):
    return f'T{n:02d}' if n < 100 else f'T{n}'


def main(muni):
    base = os.path.join(ROOT, 'data', muni)
    temari = json.load(open(os.path.join(base, 'temari.json')))
    qs = json.load(open(os.path.join(base, 'questions.json')))['questions']
    blocks = temari['blocks']
    themes = {t['num']: t for t in temari['temari']}
    top = NAMES.get(muni, muni)

    decks, fdecks = {}, {}
    for t in temari['temari']:
        b = str(t['block'])
        sub = (f"B{int(b):02d} {blocks[b]}::"
               f"{theme_code(t['num'])} {short(t['title'])}")
        decks[t['num']] = genanki.Deck(DECK_BASE + t['num'],
                                       f"{top}::2 Preguntes de l'app::{sub}")
        fdecks[t['num']] = genanki.Deck(DECK_BASE + 1000 + t['num'],
                                        f"{top}::1 Xifres i conceptes::{sub}")

    cpath = os.path.join(base, 'conceptes.json')
    conceptes = json.load(open(cpath))['cards'] if os.path.exists(cpath) else []
    for c in conceptes:
        t = themes[c['theme']]
        tags = [f"tema::{theme_code(c['theme'])}", f"bloc::B{int(t['block']):02d}", 'conceptes']
        fdecks[c['theme']].add_note(genanki.Note(
            model=CONCEPT,
            fields=[esc(c['front']), esc(c['back']), esc(c.get('source', '')),
                    esc(f"{theme_code(c['theme'])} · {short(t['title'], 90)}"), c['id']],
            tags=tags,
            guid=genanki.guid_for(muni, c['id']),
        ))

    fpath = os.path.join(base, 'fitxes.json')
    fitxes = json.load(open(fpath))['fitxes'] if os.path.exists(fpath) else []
    for f in fitxes:
        t = themes[f['theme']]
        tags = [f"tema::{theme_code(f['theme'])}", f"bloc::B{int(t['block']):02d}", 'xifres']
        fdecks[f['theme']].add_note(genanki.Note(
            model=CLOZE,
            fields=[esc(f['text']), esc(f.get('source', '')),
                    esc(f"{theme_code(f['theme'])} · {short(t['title'], 90)}"), f['id']],
            tags=tags,
            guid=genanki.guid_for(muni, f['id']),
        ))

    letters = 'ABCD'
    for q in qs:
        t = themes[q['theme']]
        opts = ''
        correct = q['options'][q['correct']]
        if NEEDS_OPTIONS.search(q['q']):
            opts = '<ol class="opts" type="A">' + ''.join(
                f'<li>{esc(o)}</li>' for o in q['options']) + '</ol>'
            correct = f"{letters[q['correct']]}) {correct}"
        font = ' · '.join(x for x in (q.get('article'), q.get('source')) if x)
        tags = [f"tema::{theme_code(q['theme'])}", f"bloc::B{int(q['block']):02d}", 'preguntes']
        if q.get('source'):
            tags.append('norma::' + re.sub(r'\W', '_', q['source']))
        note = genanki.Note(
            model=MODEL,
            fields=[esc(q['q']), opts, esc(correct),
                    esc(q['explain']), esc(font),
                    esc(f"{theme_code(q['theme'])} · {short(t['title'], 90)}"),
                    q['id']],
            tags=tags,
            guid=genanki.guid_for(muni, q['id']),
        )
        decks[q['theme']].add_note(note)

    out_dir = os.path.join(ROOT, 'anki')
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, f'{muni}.apkg')
    genanki.Package(list(fdecks.values()) + list(decks.values())).write_to_file(out)
    print(out, len(conceptes), 'conceptes,', len(fitxes), 'fitxes de buits,',
          len(qs), 'preguntes,', len(decks), 'temes')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'cornella')
