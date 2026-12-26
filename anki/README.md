# Fitxes Anki

`cornella.apkg` — 1.800 targetes de l'oposició d'Enginyer/a d'activitats de Cornellà,
una per pregunta del banc, en un subdeck per tema:

    Cornellà · Enginyer/a d'activitats::B11 Específic · Energia…::T132 CTE: Document bàsic HE…

**Importar:** Anki (escriptori o AnkiDroid) → Fitxer → Importa → `cornella.apkg`. A AnkiMobile,
obre el fitxer des de l'app Fitxers.

**Repassar un tema concret:** clica el subdeck del tema, o crea un *deck filtrat* amb una
cerca per etiqueta: `tag:tema::T132`, `tag:bloc::B11` o `tag:norma::RITE`.

**Actualitzar:** quan canviïn les preguntes, `python3 tools/anki_export.py cornella`
(cal `pip install genanki`) i torna a importar el fitxer. Les notes tenen un identificador
estable, de manera que Anki les actualitza i conserva l'historial de repàs.
