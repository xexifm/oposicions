# Guia de contingut i preferències — apps d'estudi per a oposicions

Aquest document recopila **totes les indicacions** que en Sergi ha anat donant sobre
com vol el material d'estudi i l'app, **i el procés provat** amb què es va generar tot
el contingut de Montornès (90 resums, 900 preguntes, 180 casos). Serveix de manual
complet per **afegir una nova oposició** sense haver de redescobrir res.

> Manteniment: actualitza aquest fitxer **abans o just després** d'aplicar qualsevol
> canvi de criteri nou. És la font de veritat de les preferències.

---

## 0. Checklist per posar en marxa una NOVA oposició

1. **Registrar el municipi** a `assets/js/app.js`, constant `MUNIS` (id, dir, name,
   short, role, crest/color o escut SVG a `assets/icons/`, web). Les rutes ja són
   `#/<muni>/<vista>/<param>`: no cal tocar res més del router.
   Si el contingut ha de ser **privat**, en lloc de `dir` es posa
   `private: { repo, path }` i les dades van a aquell repositori (vegeu la secció
   «UOC MBA (dades privades)»); opcionalment `labels` per canviar "Bloc"/"Tema".
2. **Crear `data/<muni>/`** amb els 4 fitxers (esquemes a la secció 1):
   `temari.json`, `resums.json`, `questions.json`, `cases.json`.
   Es pot copiar l'esquelet de `data/cornella/` (buit) o el de Montornès com a referència.
3. **Afegir els 4 fitxers a `ASSETS` de `sw.js`** (memòria cau offline) i **apujar la
   versió de `CACHE`** (`vNN` → `vNN+1`). Cal apujar-la **a cada desplegament** que
   canviï contingut o codi.
4. **Buidar el temari a `temari.json`** des de les bases de la convocatòria:
   `norms` (sigles → nom + URL oficial), `blocks` (numerats) i `temari`
   (num, title literal de les bases, block, blockName, sources).
5. Generar contingut **per lots de 10 temes** (secció 5): primer un lot de mostra,
   validar-lo amb en Sergi, i després la resta.
6. Objectius de volum per tema (assolits a Montornès i estàndard per a les següents):
   **resum profund + 10 preguntes + 2 casos**.

---

## 1. Arquitectura de dades (`data/<muni>/*.json`)

Tots els fitxers duen un `_meta.info` amb l'avís de material generat amb IA.

### `temari.json`
```json
{
  "norms":  { "TRLUC": { "name": "…", "url": "https://…" }, … },
  "blocks": { "1": "Nom del bloc", … },
  "temari": [ { "num": 1, "title": "…", "block": 1, "blockName": "…", "sources": ["CE1978"] }, … ]
}
```

### `resums.json`
```json
{ "_meta": {…}, "resums": { "1": {RESUM}, "2": {…}, … } }   // clau = núm. de tema (string)
```

### `questions.json`
```json
{ "_meta": {…}, "questions": [ {PREGUNTA}, … ] }
```

### `cases.json`
```json
{ "_meta": {…}, "cases": [ {CAS}, … ] }
```

---

## 2. Resums dels temes

### Estructura JSON d'un resum
```json
{
  "intro": "Paràgraf que situa el tema i avisa de què cau a l'examen.",
  "sections": [
    { "h": "1. Títol de secció",
      "p": "paràgraf opcional",
      "list": ["punt", "punt"],
      "table": { "headers": [..], "rows": [[..],[..]], "cap": "peu de taula" },
      "p2": "paràgraf de tancament opcional" }
  ],
  "keypoints": [ { "h": "Etiqueta", "p": ["línia", "línia"] } ]
}
```
Claus permeses per secció: només `h`, `p`, `list`, `table`, `p2`. Les files de cada
taula han de tenir **exactament** tantes cel·les com `headers`.

### Nivell i estil (el "patró tema 15")
- **Profunditat de referència: 4-6 KB de JSON per resum** (el rang real de Montornès
  és 4,1-10,6 KB). Un resum de 2-3 KB és "superficial" i s'ha de reescriure.
- **5-7 seccions numerades**, amb **taules** per a terminis, quanties, òrgans i
  règims comparats (és el que més es pregunta), i llistes per a requisits i efectes.
- **Citar sempre norma i article concrets** ("art. 73 TRLUC", "art. 90.3 Llei 39/2015"),
  mai "art. X" sol. Les quanties i terminis, sempre exactes (1.500.000/150.000/3.000 €;
  6/4/2 anys; 45 dies; etc.).
- **MAJÚSCULES** per remarcar els conceptes clau dins del text (no s'usa negreta:
  **prohibit `**` dins del JSON**, el renderitzador no el processa).
- **`keypoints` substanciosos**: esquema jeràrquic final per repassar sense rellegir;
  ha de contenir les xifres i articles clau, no generalitats.
- **Glossari d'abreviacions**: es genera automàticament a partir de les sigles del
  text i de `norms`; per això cal que `norms` estigui complet i que les sigles del
  text hi coincideixin.
- **Sense scroll horitzontal**: res de taules amb columnes killomètriques; el CSS ja
  fa scroll intern però cal evitar cel·les de paràgrafs sencers.
- **PROHIBIT deixar notes de verificació dins del text** ("? —", "correcció:",
  "cal verificar", punts suspensius de dubte). Si un fet no és segur, es resol abans
  de desar; mai s'envia el dubte a producció.
- Gramàtica catalana correcta i entenedora; extensió mínima ~1 pàgina A4.
- Mantenir `docs/resums-tots.md` (exportació de tots els resums en un únic fitxer
  per a revisions externes). Per a les oposicions noves: `python3 tools/export_resums.py
  <muni> "Títol"` → `docs/resums-<muni>.md`.
- **Normes enllaçades**: l'app només enllaça (i posa al glossari) les formes que hi ha a
  `LAW_TOKENS` d'`assets/js/app.js` («Llei 9/2003», «Decret 344/2006», «RGC»…). Si una
  oposició nova cita normes noves, cal afegir-hi el token (només enllaça si la clau és a
  `norms` de l'oposició activa, així que no afecta les altres).

---

## 3. Preguntes tipus test (Prova 1)

### Estructura JSON d'una pregunta
```json
{ "id": "t51q6", "theme": 51, "block": 11,
  "q": "Enunciat…?", "options": ["A","B","C","D"], "correct": 2,
  "explain": "Explicació rica…", "source": "TRLUC", "article": "Art. 73 TRLUC" }
```
- `id` = `tNNqM` (NN tema amb dos dígits, M seqüencial dins del tema). Únics.
- `block` = bloc del tema segons `temari.json`.

### Regles de qualitat (les importants!)
- **4 opcions, 1 correcta.** Objectiu per tema: **10 preguntes**.
- **Posició de la correcta rotativa** (0→1→2→3→…): al final, cada posició ha de
  quedar ~25% del total del lot.
- **Longituds equilibrades**: la mitjana de caràcters de les respostes correctes no
  pot desviar-se **més d'un 12%** de la mitjana dels distractors (validació
  automàtica). El biaix típic és fer la correcta massa llarga i detallada: si passa,
  **escurçar la correcta** (el detall va a `explain`) o allargar distractors.
  Compte amb el biaix invers ("la llarga mai és la bona").
- **Distractors plausibles**: quanties/terminis reals però equivocats, òrgans
  competents intercanviats, règims de figures veïnes; mai bajanades evidents.
- **Explicacions riques**: què es pregunta, per què la correcta ho és (amb article)
  i, si aporta, per què les altres no. Es pot usar MAJÚSCULA per als conceptes clau.
- **Enunciats únics** a tot el banc (validació automàtica) i contextualitzats
  (esmentar l'article o la llei a l'enunciat quan orienta l'estudi).
- Coherència amb els resums: si una pregunta fixa un termini o quantia, el resum del
  tema l'ha de recollir igual.

- **La correcta no pot delatar-se per la longitud**: a més de la mitjana, es compta
  en quantes preguntes la correcta és ESTRICTAMENT l'opció més llarga (o la més curta).
  A l'atzar seria ~25 %; el validador talla per sobre del 40 %. (Auditoria del 2026-12-06:
  als bancs antics la correcta era la més llarga en el 49 % de Cornellà i el 52 % de
  Montornès: «triar la més llarga» donava gairebé un aprovat.) Els empats («20 µg/m³» /
  «40 µg/m³») no compten.
- Res de «totes / cap de les anteriors», opcions repetides ni explicacions de menys de
  ~120 caràcters; `article` sempre informat.

### Eina: `tools/qadd.py`
Helper amb `add()` (rotació automàtica de posicions, ids; temes de 3 xifres → `t101q1`)
i `validate()` (ids/enunciats únics, posicions, equilibri de longituds <12%, correcta
estrictament més llarga/curta ≤40 %, opcions úniques, sense `**`, explicació i article). Ús típic: un script
per lot (`q_51_60.py`) que importa el helper, afegeix les 50 preguntes i valida
**abans** de desar. Si `validate()` peta per longituds: llistar les preguntes amb
més diferència correcta−distractors i escurçar les correctes.

---

## 4. Casos teòrico-pràctics (Prova 2)

### Estructura JSON d'un cas
```json
{ "id": "c-t58-slug" | "c2-t58-slug", "theme": 58, "block": 12, "maxPoints": 45,
  "title": "…", "context": "Supòsit de fet realista…",
  "prompt": "Expliqueu: a) …; b) …; c) …",
  "criteria": [ { "id": "c1", "label": "Idea que ha d'aparèixer (amb article i xifra)",
                  "weight": 12, "keywords": [["sinonim1","sinonim2"],["grup2"]] }, … ],
  "model": "Resposta model extensa amb a) b) c)…",
  "sources": ["TRLUC"] }
```

### Regles
- **2 casos per tema** (`c-…` el primer, `c2-…` el segon, amb angles diferents del
  mateix tema). `maxPoints` sempre 45.
- **Context realista i local** (ambientat al municipi quan s'hi presti: òrgans,
  situacions de tècnic municipal reals).
- **Prompt en apartats a/b/c** — facilita la correcció per criteris.
- **3-4 criteris** amb `weight`; la **suma de pesos ha d'estar entre 40 i 50**
  (validació automàtica).
- **`keywords`**: llista de **grups de sinònims** (n'hi ha prou que aparegui un
  sinònim de cada grup; el criteri es dona per cobert amb ≥50% de grups). El motor
  normalitza el text (minúscules i sense accents), així que els keywords s'escriuen
  **sense accents** ("informacio publica", "parcellacio"). Triar arrels robustes
  ("coercitiv" cobreix coercitiva/coercitives) i xifres exactes ("10", "2 mesos").
- **`model`**: resposta model completa (~1.200-1.600 caràcters) estructurada a/b/c,
  amb articles i quanties: és el que Claude fa servir de patró en la correcció API.
- Repassar les faltes de teclat al `prompt`/`context` (les valida un humà, no el motor).

### Eina: `tools/cadd.py`
Helper amb `C()` (construeix el cas amb ids `c2-tN-slug`) i `validate()` (ids únics,
pesos 40-50, keywords no buits, camps obligatoris). Un script per lot de 15 casos.

---

## 5. Pipeline de treball per lots (el que va funcionar)

Per a cada **lot de 10 temes** (preguntes+resums) o **15 casos**:

1. **Reiniciar la branca de treball des de `main`**
   (`git fetch origin main && git checkout -B <branca> origin/main`).
2. **Inventari previ**: bolcar títols del temari, resums actuals i preguntes/casos
   existents dels temes del lot (evitar repetir enunciats i angles; reutilitzar fets).
3. **Generar** amb un script per lot (a `tools/` o en un directori temporal) que usa
   els helpers i **valida abans de desar**.
4. **Validació global** — `python3 tools/check_resums.py <muni> [101-105]` per als resums
   (claus, taules quadrades, `**`, notes de dubte, mida ≥4 KB, 5-7 seccions, fonts a `norms`)
   i `validate()` de `qadd.py` per a les preguntes. Abans es feia amb un script curt: totals per tema, ids i enunciats únics,
   estructura dels resums (claus permeses, taules quadrades), **cap `**` ni notes de
   dubte**, mides dels resums (cap per sota de ~4 KB).
5. **Prova de navegador** quan el canvi ho justifiqui (Chromium headless amb
   playwright-core: obrir `#/<muni>/estudi`, un `#/<muni>/casquiz/N`, mirar errors de
   consola).
6. **Bump de `sw.js`** (+1 la versió de `CACHE`).
7. **Commit + push + PR + squash-merge a `main`** (GitHub Pages desplega des de main).
   Un PR per lot, amb el resum de validacions al cos.

### Errors ja comesos (no repetir)
- Respostes correctes sistemàticament més llargues → va caldre re-equilibrar 3 lots.
- Notes de verificació dins dels resums ("? — comprovar") desplegades → neteja a posteriori.
- Negretes `**` dins del JSON (no es renderitzen).
- Files de taula amb més cel·les que `headers` (taula desquadrada al web).
- Enllaç en pestanya nova que perdia l'oposició activa → per això les rutes duen el
  municipi (`#/montornes/tema/10`); no tornar a rutes sense prefix.
- Claus API o tokens: **mai** al repositori ni a cap fitxer versionat; només
  localStorage del dispositiu (i xifrats amb el PIN al bundle de sincronització).

---

## 6. App (PWA) — requisits vigents

- Web a **PC i mòbil**, GitHub Pages (deploy des de `main`), **offline** complet
  (service worker; bump de versió a cada canvi), progrés a localStorage.
- Rutes amb municipi: `#/<muni>/<vista>` (estudi, tema/N, examen, historial, quiz/N,
  casquiz/N, temahist/N) + globals `#/` (selector) i `#/config`.
- **Configuració global** (⚙️ abans de triar oposició): clau API de Claude i
  sincronització (token GitHub + PIN). Correcció de casos amb Claude API amb
  **fallback local** automàtic (rúbrica de keywords) si la crida falla.
- **Examen**: selecció multi-tema i per blocs; opció de 0 preguntes test (només
  casos); cronòmetre automàtic (1 min/pregunta + 10 min/cas) desactivable.
- **Estudi**: % de test i % de casos per tema amb color (llindar ~75%), clicables cap
  a l'historial per tema (errades + intents de casos); botons Quiz i Cas per tema.
- Repàs espaiat ("et toca repassar") i banc d'errades amb ponderació.
- **Sincronització** entre dispositius: bundle xifrat AES-GCM+PBKDF2 amb PIN, a un
  Gist privat (token només al dispositiu); la importació **fusiona**, mai substitueix;
  si el PIN no coincideix, no se sobreescriu res.
- Enllaços a fonts oficials que funcionin al mòbil.

## 5 bis. Repositori de normativa (`data/normativa/`)

- Els textos oficials de les normes es desen en **text pla** a `data/normativa/<CLAU>.txt`, amb la mateixa
  clau que `norms` (`L3_2010`, `LCSP`, `ORDACTCORN`…). És un repositori **compartit** entre oposicions:
  una norma baixada una vegada serveix per a totes les que tenen la clau.
- `norms[<CLAU>].text = "data/normativa/<CLAU>.txt"` activa el botó **«📄 Text»** a Fonts i a cada tema, i
  la vista `#/<muni>/norma/<CLAU>` (índex d'articles, cercador sense accents, ressaltat). El service worker
  la desa en obrir-la, de manera que després es pot llegir sense connexió.
- Per afegir-ne: `python3 tools/fetch_norma.py <CLAU> boe BOE-A-AAAA-NNNN` (text consolidat del BOE),
  `… pj l/2010/02/18/3` (ELI del Portal Jurídic, PDF consolidat en català), `… bopb <id anunci>` (BOPB) o
  `… pdf <URL>`; `--from/--to` retallen butlletins amb molts anuncis. L'eina enllaça la clau a **totes**
  les oposicions. L'identificador BOE es troba amb l'API de dades obertes
  (`/datosabiertos/api/legislacion-consolidada?query=…numero_oficial:164/2025…`).
- Preferència de llengua: català quan hi ha versió consolidada al Portal Jurídic (normes catalanes);
  castellà del BOE per a les estatals. Els textos són informatius: en cas de dubte preval la publicació oficial.
- Fes servir aquests textos per redactar i **verificar** resums i preguntes (`grep` per article o xifra) i
  torna'ls a baixar quan la norma es modifiqui (la capçalera porta la data de descàrrega i la font).

## 6 bis. Format d'examen configurable (`temari.json`)

Sense cap `format`, l'app aplica la **Base 7.7 de Montornès** (és el cas de Montornès i
Cornellà): test sobre **25 punts**, **−25 %** del valor d'una pregunta per errada, **1 min
per pregunta**, mínim **12,5**; casos sobre **45**, mínim **22,5**, 10 min per cas.

Es pot redefinir amb un `format` **general** (arrel de `temari.json`) i un `format` **per
bloc** (els blocs passen a ser objectes `{ "name": …, "format": {…} }`; també s'accepta
el format antic `"1": "Nom"`). El del bloc hereta el general i s'aplica quan l'examen és
d'un sol bloc i al **🎓 Simulacre oficial** (un botó per bloc amb `format.questions`).
També es pot posar `format` a un **tema** (`temari[].format`): hereta el del bloc, s'aplica als exàmens
d'aquell sol tema i, si té `questions`, el tema «té examen» (distintiu a la llista d'estudi i simulacres
per tema: els fixos de les preguntes amb `sim` i un d'aleatori; el simulacre del bloc ja no surt).

| Clau | Significat |
|---|---|
| `label` | Text que completa "La puntuació segueix …" (p. ex. "la Base 7.7 de la convocatòria", "el format de pràctica …") |
| `maxPoints` | Punts màxims del test (la nota s'escala al nombre de preguntes) |
| `penalty` | Fracció del valor d'una pregunta que resta cada errada (`0.25` = −25 %, `0` = no resta) |
| `minutes` / `minutesPerQuestion` | Minuts **totals** del simulacre o minuts **per pregunta** (amb `minutes`, en pràctica: `minutes/questions` per pregunta) |
| `questions` | Nombre de preguntes del simulacre oficial |
| `minScore` | Nota mínima per aprovar (sobre `maxPoints`) |
| `cases` | Opcional: `{ maxPoints, minScore, minutesPerCase, count }` |

Si el `format` **general** porta `questions` (un sol test de tot el temari, com a Cornellà ·
Mobilitat), surt també un **🎓 Simulacre oficial · Tot el temari**.

---

## 6 bis bis. Cornellà · Enginyer/a de mobilitat (`data/cornella-mobilitat`)

- Bases específiques: BOPB 2-12-2026 (CVE 202610186233), plaça FA137, A1. Concurs-oposició:
  **Exercici 1** test de 20 preguntes (19 punts, mínim 9,5), **Exercici 2** cas pràctic amb
  preguntes tancades (38 punts, mínim 19), entrevista (3 punts), català C1 (apte/no apte).
- **Numeració**: temes **1-18** = temari general A1 (copiat tal qual de `data/cornella`,
  amb els mateixos ids `t01q1`…); temes **101-172** = temari específic 1-72 de l'Annex I
  (tema `1NN` = específic NN), en 11 blocs (6-16) amb el prefix «Específic ·».
- `format` general: 20 preguntes, 30 min, 19 punts, mínim 9,5, −25 % per errada (les bases
  específiques no fixen ni el temps ni la penalització: són hipòtesis de pràctica fins que
  es confirmin a les Bases Generals o a la convocatòria de l'exercici).
- Volum per tema específic: **resum + 10 preguntes** (sense casos de moment). Lots de 5 temes.
- Si es corregeix el temari general a `data/cornella`, cal copiar-ho també aquí.
- **Fonts verificades per tema** (llegir-les del text oficial, no de memòria):
  - Llei 9/2003: text consolidat del BOE (`BOE-A-2003-14191`); el portal jurídic es carrega amb JS.
  - Decrets 344/2006 i 362/2006: PDF del portal jurídic via
    `portaldogc.gencat.cat/utilsEADOP/AppJava/PdfProviderServlet?versionId=…&type=01` + `pdftotext`.
  - PDI 2021-2030: documents de l'ATM (`www.atm.cat`, apartat Pla director d'infraestructures).
  - PTVC 2020: `territori.gencat.cat` → Estratègia → Plans sectorials (PDF de 287 pàgines).
  - Els plans (PDI, PTVC) tenen clau a `norms` (`PDI2021`, `PTVC2020`) i token a `LAW_TOKENS`.
  - pdM 2020-2025: memòria i presentació a `www.atm.cat` (documents del pdM).
  - PMMU (AMB): `www.amb.cat` té un repte anti-bots i no es pot baixar; els fets surten dels
    anuncis de l'AMB al BOPB (`bop.diba.cat/anuncio/descargar-pdf/<id>`), que sí són accessibles.
  - Cornellà Natura i PMUS de Cornellà: `www.cornella.cat` i edicte BOPB del 3-10-2025.
  - Llei 9/2025, de mobilitat sostenible: text consolidat del BOE (`BOE-A-2025-24545`); l'art. 26
    té dues versions al XML: la vigent és la del RDL 7/2026 (`fecha_vigencia` més recent).
  - Llei 6/2009 i Decret 466/2004: PDF consolidat del portal jurídic (`portaljuridic.gencat.cat/eli/es-ct/<l|d>/<data>/<num>/con/cat/pdf`).
    Els PLANS DE MOBILITAT URBANA són a l'annex 1 (3.4.g): avaluació ambiental obligatòria.
  - Guia de gènere als PMUS (ATM, 2023): PDF a `www.atm.cat/documents/...` (clau `GUIAPMUS`);
    `ce.atm.cat` està bloquejat, però la mateixa ruta funciona a `www.atm.cat`.
  - Decret 132/2024 (Pla de qualitat de l'aire): al portal jurídic només hi ha el text publicat, a
    `eli/es-ct/d/2024/07/30/132/dof/cat/pdf` (la ruta `con` torna una pàgina HTML). L'art. 12 ja obliga
    a fer PDE en zones amb superacions: cal tenir-ho present als temes de mobilitat laboral.
  - RD 1052/2022 (ZBE) és `BOE-A-2022-22689`. L'API del BOE exigeix la capçalera `Accept: application/xml`.
  - Ordenança ZBE de Cornellà: BOPB 2-12-2025 (`descargar-pdf/3868490`); el PDF és a dues columnes,
    millor `pdftotext` sense `-layout`.
  - Llei 16/2002 (`eli/es-ct/l/2002/06/28/16/con`) i Decret 176/2009 (annex A: valors per zones).
  - Mapa estratègic de soroll: Decret 176/2009 (arts. 26-36) i RD 1513/2005 (`BOE-A-2005-20792`,
    annex IV). La memòria del MES del Baix Llobregat I (sjdespi.cat, sicaweb.cedex.es) no es pot baixar.
  - Ordenança de circulació de Cornellà: només és accessible el text d'informació pública 2020
    (`www.cornella.cat/files/contenidos/InfoPublica/2020/CIRCULACIO/ESBORRANY.pdf`, via WebFetch);
    `arxiu.cornella.cat` i `cido.diba.cat` estan bloquejats. El RGC té des de l'1-10-2026 un títol VI
    urbà (RD 518/2026, arts. 151-158): preval sobre l'ordenança (p. ex., edat mínima VMP 15 anys).
  - Codi d'accessibilitat (Decret 209/2023): text publicat a `eli/es-ct/d/2023/11/28/209/dof/cat/pdf`;
    els annexos (2a amb els paràmetres) són PDF a part i no surten al text. Llei 13/2014: ruta `con`.
- Camins escolars, pacificació i bici (131-135): fonts verificades: fitxa DGT «Camins escolars Cornellà» (2022; inici 2010, 20 de 36 centres, entorns a 20 km/h), PAMEC (School Chance), Guia pràctica de facilitats per als vianants (Generalitat 2020; reductors cada 30-150 m, coixí berlinès ≤6.000 veh/dia, zona 30 ≤1 km2) i pàgina de la bicicleta de territori.gencat.cat (ECB2025 per Acord GOV/160/2019; Programa 2026-2030 per Acord GOV/74/2026, 240,2 M€). Novetat: art. 158 RGC (RD 518/2026) sobre camins i zones escolars segurs.
- Bici (136-140): fonts verificades: «Nous estàndards de la Bicivia» (AMB, 25-3-2025; amplades i resguards), «Auditoria Bicivia 2024» (km executats per eix i municipi; Cornellà: Bicivia 5 i 7, 76,93 %), plànol de la xarxa pedalable AMB 2025, web i notes de TMB sobre l'AMBici (tarifes, balanç), reglament Bicibox (BOPB, aprovació inicial 20-12-2022) i pàgina municipal de mobilitat activa (42 km, Bicibox 19 mòduls/265 places). El Manual de vies ciclistes de la Generalitat (2007) no s'ha pogut descarregar: se'n citen només els criteris que recullen els documents de l'AMB. Atenció: el plànol del 2025 mostra abonaments Bicibox nous (gratuït 24 h, flexible 72 h, total) diferents dels del reglament (48/72 h).
- Transport públic (141-145): fonts verificades: Llei 31/2010 art. 14.B (text del BOE), LBRL arts. 25-26, web de l'ATM (consorci i funcions), carta de serveis del transport públic urbà de l'AMB (BOPB 18-10-2024), pàgines municipals «Transport públic a Cornellà» i «Transport sostenible», notícies de TMB (Nova Xarxa de Bus, 140 actuacions, D50/V9/V33, pla de millora, El Meu Bus), Clic.cat (Territori), Llei 9/2025 (arts. 2.f, 2.u, 33, 39, 41 i DF 4a, que modifica l'art. 64 de la LOTT), Llei 9/2003 art. 2, RGC (arts. 34-35, semàfors de franja blanca, marca M-7.6) i guia de gènere als PMUS de l'ATM. Les estratègies tècniques de prioritat semafòrica (extensió i avançament de verd, fase exclusiva, avançament de cua, prioritat condicional) són coneixement tècnic general: surten al resum però no a les preguntes, perquè no s'ha pogut descarregar cap guia tècnica (UITP, PIARC, CE). La web municipal parla de «20 línies» de bus però en llista 19. C-245: dades del projecte (13 km, M8, 35.000 viatgers/dia, +25 % de velocitat); la posada en servei no s'ha pogut confirmar.
- Viari (146-150): fonts verificades: Llei 9/2025 art. 39, Llei 9/2003 art. 3.q, pdM 2020-2025 (101 intercanviadors, 13.076 places P&R, 107→165 P&R, xarxa viària de 1.685 km), PDI 2021-2030 (programa IN, Ribera-Salines a Cornellà), RGC (arts. 50, 133, 143 i annex I, apartat 4), Norma 3.1-IC Traçat (Ordre FOM/273/2016: carril 3,50 m, bombeig, glorietes), Decret 209/2023 (arts. 10, 14 i 27), guia de facilitats per als vianants (rotondes, refugis, semàfors), TRLSV arts. 57-58, informe AMB-IERMB-BR sobre el barri de Riera (2022) i anunci BOE 30-5-2015 del manteniment semafòric de Cornellà. No s'ha pogut obtenir el PMUS 2024-2030 complet (seu electrònica bloquejada); la jerarquia de Cornellà surt de l'informe del barri de Riera. El manteniment preventiu i correctiu dels semàfors es descriu amb criteris generals.
- Senyalització, VE i estudis (151-155): fonts verificades: Norma 8.1-IC (principis, visibilitat 800×, 150-250 m, retroreflexió RA1-RA3), Ordre i Instrucció 8.3-IC de 1987 (obres fixes fora de poblat; credibilitat, velocitats mínimes, TP fons groc, prohibit el sistema de testimonis), TRLSV art. 56-58, RGC art. 139-140, 147-149 i catàleg de marques vials, RD 184/2022, Llei 7/2021 art. 15, ICAEN (estudi d'ús 2024 i informe de gestió municipal 2022), Decret 344/2006 art. 14 i fitxa EMEF de l'Idescat. Avisos: el document íntegre del PIVE 2025-2030 no s'ha pogut descarregar (repositori amb protecció antibot) i les xifres provenen de la presentació pública i notícies; la Norma 8.3-IC és antiga i interurbana, i el model de quatre etapes i els SIG es descriuen amb coneixement tècnic general.
- Control de trànsit i seguretat viària (156-160): fonts verificades: web del SCT (CIVICAT, plans locals, subvencions, Pacte nacional, parcs d'educació viària, EDUMS), manual d'ús dels PMV (Quadern de trànsit 5), manual guia del PLSV, Pla de seguretat viària 2024-2026, llistat de municipis amb PLSV (Cornellà 2010 i 2022), TRLSV (art. 1, 7, 10, 21, 57, 63, 65, 74-84, 94, 104-105, 112, DA 3a ter) i RGC art. 139. Avisos: els conceptes d'exposició, risc i gravetat es descriuen amb coneixement tècnic general (els quaderns de l'Estratègia de seguretat viària 2030 de la DGT no s'han pogut descarregar per un error de certificat del servidor) i les preguntes del tema 159 es basen en el PSV i el Pacte.
- Aparcament i mercaderies (161-165): fonts verificades: esborrany d'ordenança de circulació de Cornellà (art. 20-38: zona blava, verda i vermella, C/D, reserves temporals i Park & Ride), TRLSV art. 7, RGC art. 91, 92 i 94, TRLHL art. 20.3.u, Decret 344/2006 (art. 6, 14.k i annex 3), Decret 132/2024 (art. 9.k, 13, 15, 20.4 i 21.5), Llei 9/2003 (art. 2.b, 3.q i 7), Llei 9/2025 (art. 2.o, 24.3, 28.2, 94 i 97-99), DNM i pdM 2020-2025 (mesura 1.4 i eix 5). Avisos: la pàgina de l'AMB sobre la subvenció a la ciclologística respon amb un repte anti-bot; les dades (90 %, 100.000 €, criteris i Cornellà entre els sol·licitants) provenen del resum del cercador i no s'han pogut llegir a l'original. La metodologia del pla d'aparcaments, l'ocupació objectiu del 85 % i les tipologies de microplataformes són coneixement tècnic general. Correcció: la referència als aparcaments dissuasius de la Llei 9/2003 és l'art. 3.q (objectius), no l'art. 2.q; s'ha corregit al tema 146.
- Projectes, gènere i innovació (166-170): fonts verificades: LCSP (art. 13, 231-237 i DA 2a, text consolidat del BOE), ROAS (Decret 179/1995, art. 8-40, text consolidat del Portal Jurídic), Llei 9/2025 (art. 2.b, 2.p, 2.u, 2.w, 2.x, 5.3, 5.6, 5.11, 13, 29, 31, 62-65, 81-83, 85, 89, 90 i 92), DNM (directriu 2), Llei 9/2003 (art. 3.a), Decret 132/2024 (art. 14) i Guia de l'ATM de gènere als PMUS (dades EMEF 2021, Enquesta d'ús del temps 2017 i enquesta d'assetjament 2020). Avisos: els nivells d'integració del MaaS, els components de la ciutat dels quinze minuts (densitat, proximitat, diversitat i digitalització) i les seves crítiques són coneixement tècnic general; l'origen del concepte (Sorbona, 2016; París, 2020) es dona sense nom de persona.
- Fiscalitat i governança (171-172): fonts verificades: TRLHL (art. 20.3, 24.1, 28, 31, 93-96, text consolidat del BOE), Llei 16/2017 (impost sobre les emissions de CO2 dels vehicles, art. 39-47, text consolidat del Portal Jurídic), Llei 21/2015 (art. 7, 17-19), Llei 9/2025 (art. 6-15, 55-58, 100-102 i DF 2a, que afegeix la taxa per circular en ZBE a l'art. 20.3.v del TRLHL), LRBRL (art. 25.2.g i 26.1.d) i Llei 9/2003 (art. 19-23 i DA 2a). Els principis de bona governança (multinivell, participació, avaluació) són coneixement tècnic general.
- Progrés: TOTS els temes específics 101-172 fets en 15 lots (resum + 10 preguntes cadascun).

---

## 6 bis bis bis. Cornellà · Enginyer/a industrial: activitats i manteniment (`data/cornella`)

- Bases específiques: BOPB 18-12-2026 (CVE 202610197995), 2 places d'enginyer/a industrial A1:
  CAP D'OBRES I SERVEIS DE MANTENIMENT (FA127) i ENGINYER/A D'ACTIVITATS (FA130). Concurs-oposició:
  **Exercici 1** test de 20 preguntes (19 punts, mínim 9,5), **Exercici 2** cas pràctic amb preguntes
  tancades (38 punts, mínim 19), entrevista (3 punts), català C1 (apte/no apte). Concurs: 40 punts.
- **Numeració** com a Mobilitat: temes **1-18** = temari general A1; temes **101-172** = temari
  específic 1-72 de l'Annex I (tema `1NN` = específic NN), en 11 blocs (6-16) amb el prefix «Específic ·».
  El temari específic és DIFERENT del de Mobilitat (contractació, CTE, incendis, REBT, RITE, energia,
  activitats, medi ambient i ordenances de Cornellà).
- `format` general: el mateix que Mobilitat (20 preguntes, 30 min, 19 punts, mínim 9,5, −25 %;
  temps i penalització són hipòtesis de pràctica).
- Volum per tema específic: **resum + 10 preguntes** (a petició d'en Sergi des del lot 111-115). Lots de 5 temes.
  Els temes 101-110 es van fer primer només amb preguntes: els seus resums es fan en un lot de recuperació.
  Resums: `tools/check_resums.py cornella 1NN-1NN` i exportació amb `tools/export_resums.py cornella` → `docs/resums-cornella.md`.
- **Verificació (20-12-2026)**: s'han contrastat amb el text oficial les xifres i articles dels resums i
  les preguntes dels temes 101-172 (BOE consolidat via l'API de dades obertes, Portal Jurídic, RD 732/2019 i
  RD 450/2022 per al CTE, i BOPB per a les normes de Cornellà). Correccions principals: temes 119 i 158
  adaptats al RD 164/2025 (coeficient R, graus de Ci, risc mitjà fins a 3.400 MJ/m², configuracions
  AV/AH/B/C/D), ITC-BT-28 (50/100 persones), SUA 1 (ressalts de 4 mm), HE 4 (70 % reduïble al 60 %),
  HE 6 (1 estació per 40 places també als equipaments municipals; la d'1 per 20 només és per a l'AGE) i
  l'article de la sanció de la ZBE. El web `www.codigotecnico.org`, `seu-e.cat` i `ajuntament.cornella.cat`
  no són accessibles des de l'entorn: el CTE s'ha contrastat amb els RD que en publiquen els DB al BOE i
  amb els valors consolidats coneguts. Si una norma es modifica, cal tornar a revisar els temes afectats.
- Progrés: temari COMPLET (generals 1-18 i específics 101-172) amb resum i 20 preguntes per tema (1.800 preguntes). Cada tema té també dos casos pràctics (180 a `data/cornella/cases.json`, PR #136-#151, 20/21-12-2026) amb enunciat, 3-4 criteris de correcció amb paraules clau i resposta model, contrastats amb els textos de `data/normativa/`; els números d'article de les ordenances de Cornellà s'han limitat als que es llegeixen amb seguretat al PDF. **Casos tancats (Prova 2)**: les bases diuen que l'exercici 2 és un cas pràctic amb PREGUNTES TANCADES; `data/cornella/casostancats.json` té casos de 15 preguntes tipus test sobre un mateix supòsit d'activitats (ruta `#/cornella/ctancat`, flag `hasCT` a `MUNIS`), centrats en les funcions del lloc FA130 (llicències d'activitats, inspecció i informes). **Fitxes Anki** (`anki/cornella.apkg`, generat amb `tools/anki_export.py`): branca «1 Xifres i conceptes» amb 997 fitxes de conceptes pregunta → resposta (`data/cornella/conceptes.json`, 6-21 per tema: definicions, classificacions, requisits, procediments, òrgans, terminis i sancions) i 375 fitxes de buits de xifres (`data/cornella/fitxes.json`); branca «2 Preguntes de l'app» amb les 1.800 preguntes. Els terminis de les lleis 20/2009, 18/2020, 11/2009, 16/2002, 21/2013 i del RD 656/2017 de les fitxes de conceptes s'han contrastat amb `data/normativa/`. Les 10 preguntes extra de cada tema (20-12-2026, PR #120-#135) es van redactar contrastant les xifres amb els textos del repositori `data/normativa/`. Els temes 118, 121, 167-169, 171 i 172 es van redactar el 20-12-2026 a partir del text oficial: Llei 3/2010 (BOE consolidat, amb la Llei 11/2026), Decret 30/2015 (Portal Jurídic) i les normes municipals publicades al BOPB (residus 8-11-2024, deixalleria 5-4-2023, activitats 27-5-2025 i obres en domini públic 20-8-2004, Títol II de l'Ordenança general sobre la via pública). Les URL de `norms` apunten a l'anunci del BOPB perquè `seu-e.cat` (normativa de Cornellà) no és accessible des de l'entorn.

---

## 6 ter. UOC MBA (dades privades)

- **On són les dades:** NO a `data/` (aquest repositori és públic), sinó al repositori
  **privat** `xexifm/uoc-mba-dades`, a `data/uoc-mba/{temari,resums,questions,cases}.json`,
  amb el mateix esquema que `data/cornella/` i `_meta` a cada fitxer. Mai copiar-les aquí
  ni posar-les a `ASSETS` de `sw.js`.
- **Com les llegeix l'app:** `MUNIS['uoc-mba'].private = { repo, path }` →
  `GET https://api.github.com/repos/{repo}/contents/{path}{fitxer}` amb
  `Accept: application/vnd.github.raw` i el token. Prova primer el **Token de dades
  privades** (⚙️ Configuració: *fine-grained*, només aquest repositori, *Contents: Read-only*)
  i després el de sincronització. Cap dels dos tokens no viatja amb la sincronització.
  Es desa una **còpia a IndexedDB** (`assets/js/privdata.js`) per estudiar sense connexió,
  i s'actualitza cada vegada que s'obre l'oposició amb connexió. Sense token ni còpia,
  surt amb un 🔒 al selector.
- **Numeració:** blocs = **assignatures**, en l'ordre de l'aula i amb el codi davant del nom:
  1 **B2.821** Gestió del canvi, 2 **B2.844** Lideratge i gestió d'equips, 3 **M2.425** Innovació
  i emprenedoria, 4 **M2.440** Direcció Estratègica, 5 **M2.441** Fonaments de Finances
  (`"name": "M2.440 · Direcció Estratègica"`). Cada tema és un **mòdul o un repte**, amb
  `num = bloc*100 + n` (p. ex. `401` = Direcció Estratègica, repte 1; `503` = Finances, mòdul 3).
  `blockName` es pot ometre (s'agafa del bloc).
- **Ids de pregunta:** `tNNNqM` (p. ex. `t401q1`), únics; `theme` = `num`, `block` = assignatura.
- **Temes amb examen** (format per tema, secció 6 bis): un repte o mòdul que s'avalua amb una
  prova tipus test porta `format` propi a `temari[]` (`questions`, `minutes`, `maxPoints`,
  `penalty`, `minScore`, `label`). L'app hi posa el distintiu **«🎓 examen · N preg.»** a la llista
  d'estudi (la resta, «sense examen») i els **simulacres** a la vista del tema i a la configuració
  de l'examen. Banc de preguntes: **3 × les preguntes de l'examen** (p. ex. 90 per a un examen de
  30), amb `"sim": 1|2|3` per formar **3 simulacres fixos** que no es repeteixen entre ells i
  equilibrats per recurs (repartiment en rotació dins de cada recurs); després hi ha el
  **simulacre aleatori** (N preguntes a l'atzar de totes). Rutes: `#/<muni>/sim/<num>-<1|2|3|r>`.
  Els temes sense examen no porten `format` ni `sim` (objectiu: 10 preguntes per repte).
- **`source` i `article`:** a UOC MBA, `source` és el **recurs** (material, lectura, vídeo,
  enunciat del repte…) i `article` la **pàgina o el minut** ("p. 23", "min 12:30"). No hi ha
  `norms`: queda buit (`{}`), i per això l'app amaga les fonts i el glossari.
- **Resums:** mateix esquema de `resums.json` (secció 2): `{ "_meta": …, "resums": { "401": {RESUM} } }`.
- **Etiquetes:** l'app hi diu "Assignatura" en lloc de "Bloc" i "Mòdul / repte" en lloc de
  "Tema" (`MUNIS[…].labels`). "Casos" i "Fonts" s'amaguen mentre no tinguin contingut.
- **Format d'examen** (secció 6 bis): **cada assignatura té el seu format** a `blocks[n].format`.
  Només les assignatures amb prova tipus test real tenen `questions` (i, per tant, botó de
  🎓 Simulacre oficial):
  - **5 Fonaments de Finances**: 10 preguntes, 60 min en total, sense penalització, nota sobre 10,
    mínim 4,5 (C−). Un sol intent a l'aula.
  - **4 Direcció Estratègica**: 30 preguntes, 60 min, sense penalització, sobre 30, mínim 15 (C+).
    Dos intents a l'aula. Cada prova correspon a un repte: el format va també a cada tema
    (`401` = R1) i els simulacres per tema substitueixen el de l'assignatura.
  - **1 Gestió del canvi, 2 Lideratge, 3 Innovació**: no tenen prova tipus test (s'avaluen amb
    reptes), així que el format és de **pràctica**: sense `questions`, sense penalització, nota
    sobre 10, mínim 5, 1,5 min per pregunta, i `label` que ho digui.
  - El `format` **general** de l'arrel només s'aplica als exàmens de pràctica que barregen
    assignatures (mateixos valors que el de pràctica).

  ```json
  "format": { "label": "el format de pràctica mixta (no és cap prova oficial)", "maxPoints": 10, "penalty": 0,
              "minutesPerQuestion": 1.5, "minScore": 5 },
  "blocks": {
    "1": { "name": "B2.821 · Gestió del canvi", "format": { "label": "el format de pràctica (l'assignatura s'avalua amb reptes)",
           "maxPoints": 10, "penalty": 0, "minutesPerQuestion": 1.5, "minScore": 5 } },
    "2": { "name": "B2.844 · Lideratge i gestió d'equips", "format": { "label": "el format de pràctica (l'assignatura s'avalua amb reptes)",
           "maxPoints": 10, "penalty": 0, "minutesPerQuestion": 1.5, "minScore": 5 } },
    "3": { "name": "M2.425 · Innovació i emprenedoria", "format": { "label": "el format de pràctica (l'assignatura s'avalua amb reptes)",
           "maxPoints": 10, "penalty": 0, "minutesPerQuestion": 1.5, "minScore": 5 } },
    "4": { "name": "M2.440 · Direcció Estratègica", "format": { "label": "el qüestionari de Direcció Estratègica (30 preguntes, 1 h, mínim 15/30)",
           "questions": 30, "minutes": 60, "maxPoints": 30, "penalty": 0, "minScore": 15 } },
    "5": { "name": "M2.441 · Fonaments de Finances", "format": { "label": "la PAC de Fonaments de Finances (10 preguntes, 1 h, mínim 4,5)",
           "questions": 10, "minutes": 60, "maxPoints": 10, "penalty": 0, "minScore": 4.5 } }
  }
  ```
  I el tema amb examen propi (a `temari[]`):
  ```json
  { "num": 401, "title": "Repte 1 · Liderar des del propòsit: l'ADN de l'organització", "block": 4, "sources": [],
    "format": { "label": "el qüestionari del Repte 1 (30 preguntes, 1 h, mínim 15/30)",
                "questions": 30, "minutes": 60, "maxPoints": 30, "penalty": 0, "minScore": 15 } }
  ```

---

## 7. Procés de treball amb en Sergi

- **Mostrar un parell d'exemples abans de canviar-ho tot** en canvis massius de
  format; validar amb ell i després desplegar a tots els temes.
- Llengua de treball: **català**.
- Avís permanent: material **generat amb IA**; contrastar amb la normativa vigent
  abans de l'examen.

---

*Última actualització: 2026-12-06 (Cornellà · Mobilitat; validació de la correcta més llarga, `check_resums.py`, `export_resums.py`, simulacre de tot el temari).
Anterior: 2026-10-24 (UOC MBA: assignatures amb codi i ordre de l'aula, format d'examen per tema i 3 simulacres fixos + aleatori).
Anterior: 2026-10-19 (UOC MBA amb dades privades i format d'examen configurable).
Anterior: 2026-07-06 (procés complet de Montornès: 90 resums profunds, 900 preguntes, 180 casos;
helpers a `tools/`).*
