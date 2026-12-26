# Fitxes Anki

`cornella.apkg` — oposició d'Enginyer/a d'activitats de Cornellà. Dues branques, amb un
subdeck per tema (agrupats per bloc):

- **1 Xifres i conceptes** — el deck principal per estudiar amb Anki. Té dos tipus de fitxa:
  - **Conceptes** (997 fitxes pregunta → resposta, 6-21 per tema): definicions, classificacions,
    requisits, procediments, òrgans competents, terminis i sancions de cada tema, amb la norma i
    l'article. Font: `data/cornella/conceptes.json` (etiqueta `conceptes`).
  - **Xifres clau** (375 fitxes de buits, 548 targetes): llindars, valors límit i terminis que
    s'han de saber exactes. Font: `data/cornella/fitxes.json` (etiqueta `xifres`).
- **2 Preguntes de l'app** — les 1.800 preguntes del banc com a pregunta → resposta. Són
  opcionals: el test es practica millor a l'app; pots deixar aquesta branca en pausa.

**Importar:** Anki (escriptori o AnkiDroid) → Fitxer → Importa → `cornella.apkg`. A AnkiMobile,
obre el fitxer des de l'app Fitxers.

**Repassar un tema concret:** clica el subdeck del tema o crea un *deck filtrat* amb
`tag:tema::T132`, `tag:bloc::B11`, `tag:conceptes`, `tag:xifres` o `tag:norma::RITE`.

**Actualitzar:** `python3 tools/anki_export.py cornella` (cal `pip install genanki`) i torna a
importar. Les notes tenen identificador estable: Anki les actualitza i conserva l'historial.
Per afegir fitxes, edita `data/cornella/conceptes.json` (camps `id`, `theme`, `front`, `back`,
`source`) o `data/cornella/fitxes.json` (camps `id`, `theme`, `text` amb `{{c1::…}}`, `source`) i
no reutilitzis els `id`.
