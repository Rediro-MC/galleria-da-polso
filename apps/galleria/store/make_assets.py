#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Genera gli asset per lo store di Galleria (S7 §2.12).

Sorgenti (screenshot in docs/design/galleria/: i due storici dal gate S9-prep del 05/09/2026; fino a S8 erano gli
s7_* con le demo CC-BY-SA; i sei "in piu'" sono stati chiesti dall'utente nella notte del 18/09/2026 (tre alle 01:13,
tre alle 01:21), a 0.4.0 gia' pubblicata: quattro vengono dal gate S9-prep (foto demo CC0), i due store040_* sono
screenshot NUOVI dell'emulatore (build 0.4.0, GALLERIA_DEBUG_LAYOUT=1, demo CC0). Un settimo, emery_screenshot_6
(layout B Staatliches trasparente da s8stile_*, foto di prova CC-BY-SA-4.0, mai online), e' stato tolto il 19/09/2026
su decisione dell'utente. Emery: demo CC0; flint dal 20/09/2026: tre foto CC0/PD non demo, scelte dall'utente fra 190
candidate, provenienza in README.md par. "Foto degli screenshot flint". Gabbro (Pebble Round 2) dal 27/12/2026, S24/D282:
quattro scatti del collaudo di S22 in emulatore, demo CC0, non rifatti):
  docs/design/galleria/s9_emery_a_anton_scura.png               200x228  (PT2, layout A, Anton, demo 1 aurora sul fiordo, testo bianco)
  docs/design/galleria/store100_flint_l2_onda.png                144x168  (P2 Duo, "Ora in basso", La grande onda di Kanagawa, PD, testo nero)
  docs/design/galleria/s9_emery_b_francois_trasparente3d_scura.png 200x228 (PT2, layout B, Francois One trasparente 3D, demo 1)
  docs/design/galleria/s9_emery_a_anton_chiara.png               200x228  (PT2, layout A, Anton, demo 2 chiara, testo nero automatico)
  docs/design/galleria/store100_flint_a_terra.png                144x168  (P2 Duo, "Ora in alto", Terra dalla Luna, Apollo 17, NASA/PD, testo bianco)
  docs/design/galleria/store040_emery_b_anton_scura.png          200x228  (PT2, layout B, Anton pieno, demo 1: emulatore, build 0.4.0)
  docs/design/galleria/s9_emery_b_francois_trasparente3d_chiara.png 200x228 (PT2, layout B, Francois One trasparente 3D, demo 2 chiara)
  docs/design/galleria/store100_flint_l2_gabbiano.png            144x168  (P2 Duo, "Ora in basso", gabbiano all'alba, Unsplash/CC0, testo bianco)
  (le tre store100_flint_*: emulatore flint, build 1.0.0 con la foto al posto di demo_2.raw1; prima del 20/09/2026 le
  sorgenti flint erano s9_flint_a_anton_chiara, s9_flint_a_anton_scura e store040_flint_b_anton_chiara, demo CC0)
  docs/design/galleria/s22_gabbro_alto_demo1.png                 260x260  (Round 2, "Ora in alto", Anton, demo 1 aurora, testo bianco)
  docs/design/galleria/s22_gabbro_grande_demo2.png               260x260  (Round 2, "Ora grande", Anton, demo 2 chiara, testo nero)
  docs/design/galleria/s22_gabbro_basso_demo2.png                260x260  (Round 2, "Ora in basso", Anton, demo 2 chiara, testo nero)
  docs/design/galleria/s22_gabbro_grande_francois_3d.png         260x260  (Round 2, "Ora grande", Francois One trasparente 3D, demo 2)
  (le quattro s22_gabbro_*: RGBA, 14.504 pixel trasparenti ognuna, quelli fuori dal cerchio, contati il 27/12/2026)

Prodotti in apps/galleria/store/:
  icon_144.png / icon_80.png / icon_48.png  ritaglio quadrato 200x200 dello screenshot
                                            emery (y 14..214, centrato verticalmente),
                                            ridimensionato con LANCZOS
  emery_screenshot_1.png (200x228)          copia esatta dello screenshot emery scuro (online dal 05/09/2026)
  emery_screenshot_2.png (200x228)          layout B trasparente 3D        } i quattro emery in piu' della notte
  emery_screenshot_3.png (200x228)          layout A su foto chiara        } del 18/09/2026, tutti online dal
  emery_screenshot_4.png (200x228)          layout B, Anton pieno          } 19/09/2026 (verificato), caricati
  emery_screenshot_5.png (200x228)          layout B trasp. 3D chiara      } dall'utente dalla dashboard (PUBLISH.md par. 5)
  flint_screenshot_1.png (144x168)          "Ora in basso" sull'onda       } dal 20/09/2026, copie esatte delle
  flint_screenshot_2.png (144x168)          "Ora in alto" sulla Terra      } store100_flint_*; si caricano con la
  flint_screenshot_3.png (144x168)          "Ora in basso" sul gabbiano    } release 1.4.0 (qui sotto)
  gabbro_screenshot_1.png (260x260, RGBA)   "Ora in alto" sull'aurora      } dal 27/12/2026 (D282): pixel identici
  gabbro_screenshot_2.png (260x260, RGBA)   "Ora grande", Anton            } alle s22_gabbro_*, canale alfa compreso
  gabbro_screenshot_3.png (260x260, RGBA)   "Ora in basso"                 } (angoli trasparenti); si caricano con
  gabbro_screenshot_4.png (260x260, RGBA)   "Ora grande", trasparente 3D   } la release 1.4.0 (qui sotto)
                                            (nome con la piattaforma come PRIMO token:
                                            formato richiesto da `pebble publish --screenshots`)

Caricamento (D281): flint e gabbro vanno con la release 1.4.0, in un solo `pebble publish` con --replace-screenshots e
l'insieme COMPLETO dei 12 file (5 emery, 3 flint, 4 gabbro), mai con una parte. L'esito sta nel record della release in
PUBLISH.md; che cosa c'e' davvero online lo dice verifica_screenshot.py.

Nessuna cornice, nessun testo aggiunto. Idempotente: rieseguirlo riscrive gli stessi byte.
Uso: python3 apps/galleria/store/make_assets.py [--check]
     --check  non scrive nulla: verifica che i file esistano e coincidano con l'atteso; in piu', al massimo
              5 screenshot per piattaforma, nessun altro *_screenshot_*.png in store/ (un comando con un glob lo
              caricherebbe) e, per ogni gabbro, 260x260 con i quattro angoli trasparenti, tanti pixel trasparenti quanti
              nella sorgente e nessun chunk PNG oltre a IHDR, IDAT e IEND. Uscita 1 se qualcosa non torna.
"""

import argparse
import fnmatch
import io
import os
import struct
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir, os.pardir, os.pardir))
SRC_DIR = os.path.join(ROOT, "docs", "design", "galleria")
SRC_EMERY = os.path.join(SRC_DIR, "s9_emery_a_anton_scura.png")   # gate S9-prep (17:15, demo 1 aurora CC0: testo bianco leggibile a 48 px)
# flint (Pebble 2 Duo): dal 20/09/2026 tre foto scelte dall'utente fra 190 candidate CC0/PD (PIANO.md §8), NON le demo
# dell'app: candidata al posto di demo_2.raw1, build 1.0.0 con GALLERIA_DEMO_INDEX=1 (+ GALLERIA_DEBUG_LAYOUT=2 per «Ora in
# basso»), emu-steps 6532, ore 10:08. Provenienza e licenze in README.md §«Foto degli screenshot flint». Prima (05/09-19/09):
# s9_flint_a_anton_chiara.png, s9_flint_a_anton_scura.png, store040_flint_b_anton_chiara.png (demo CC0 dell'app).
SRC_FLINT = os.path.join(SRC_DIR, "store100_flint_l2_onda.png")      # «Ora in basso», La grande onda di Kanagawa (PD)
# Screenshot in piu' chiesti dall'utente nella notte del 18/09/2026, a 0.4.0 gia' pubblicata; i primi tre (01:13).
SRC_EMERY_2 = os.path.join(SRC_DIR, "s9_emery_b_francois_trasparente3d_scura.png")  # 18/09: layout B, stile trasparente 3D
SRC_EMERY_3 = os.path.join(SRC_DIR, "s9_emery_a_anton_chiara.png")                  # 18/09: colore del testo automatico (nero su chiara)
SRC_FLINT_2 = os.path.join(SRC_DIR, "store100_flint_a_terra.png")    # «Ora in alto», Terra in falce dalla Luna, Apollo 17 (NASA, PD)
# Varianti "ora a tutto schermo" (layout B), chieste la stessa notte alle 01:21; le store040_* sono
# screenshot NUOVI dell'emulatore con la build 0.4.0 (GALLERIA_DEBUG_LAYOUT=1, album vuoto -> demo CC0).
# Fra parentesi in coda a queste tre righe: l'ora mostrata sul quadrante nello screenshot.
SRC_EMERY_4 = os.path.join(SRC_DIR, "store040_emery_b_anton_scura.png")             # B, Anton pieno bianco, demo 1 aurora (21:23)
SRC_EMERY_5 = os.path.join(SRC_DIR, "s9_emery_b_francois_trasparente3d_chiara.png") # B, Francois trasparente 3D, demo 2 chiara (17:17)
SRC_FLINT_3 = os.path.join(SRC_DIR, "store100_flint_l2_gabbiano.png") # «Ora in basso», gabbiano all'alba (Unsplash, CC0)
# gabbro (Pebble Round 2), S24/D282: scatti di `pebble screenshot` del collaudo di S22, ore 10:08, 6.532 passi, demo CC0.
SRC_GABBRO_1 = os.path.join(SRC_DIR, "s22_gabbro_alto_demo1.png")          # «Ora in alto», Anton, demo 1 aurora
SRC_GABBRO_2 = os.path.join(SRC_DIR, "s22_gabbro_grande_demo2.png")        # «Ora grande», Anton, demo 2 Bryce Canyon
SRC_GABBRO_3 = os.path.join(SRC_DIR, "s22_gabbro_basso_demo2.png")         # «Ora in basso», Anton, demo 2
SRC_GABBRO_4 = os.path.join(SRC_DIR, "s22_gabbro_grande_francois_3d.png")  # «Ora grande», Francois One trasparente 3D, demo 2

EMERY_SIZE = (200, 228)
FLINT_SIZE = (144, 168)
GABBRO_SIZE = (260, 260)
MAX_SHOTS = 5          # tetto dello store per piattaforma («up to 5», guida di pubblicazione)
CROP_TOP = 14          # 200x200 centrato verticalmente su 228: (228-200)//2 = 14
ICON_SIZES = (144, 80, 48)


def _load(path, expected_size, mode="RGB"):
    """Sorgente nel modo chiesto: RGB per emery e flint; RGBA solo per gabbro, o gli angoli diventerebbero neri."""
    if not os.path.exists(path):
        raise SystemExit("sorgente mancante: %s" % path)
    img = Image.open(path)
    img.load()
    if img.size != expected_size:
        raise SystemExit("%s: attese %dx%d, trovate %dx%d"
                         % ((path,) + expected_size + img.size))
    if mode == "RGBA" and img.mode != "RGBA":
        raise SystemExit("%s: atteso un PNG RGBA, trovato %s" % (path, img.mode))
    return img.convert(mode)


def _encode(img):
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def _emit(path, data, check, report):
    name = os.path.basename(path)
    if check:
        if not os.path.exists(path):
            report.append("MANCANTE  %s" % name)
            return False
        with open(path, "rb") as fh:
            same = fh.read() == data
        report.append(("ok        " if same else "DIVERSO   ") + name)
        return same
    old = None
    if os.path.exists(path):
        with open(path, "rb") as fh_old:
            old = fh_old.read()
    if old != data:
        with open(path, "wb") as fh:
            fh.write(data)
        report.append("scritto   %s (%d B)" % (name, len(data)))
    else:
        report.append("invariato %s (%d B)" % (name, len(data)))
    return True


def _transparent(img):
    return img.getchannel("A").histogram()[0]


def _chunks(data):
    """Tipi dei chunk di un PNG, nell'ordine, senza ripetizioni."""
    types, pos = [], 8
    while pos + 8 <= len(data):
        size, kind = struct.unpack(">I4s", data[pos:pos + 8])
        if kind not in types:
            types.append(kind)
        pos += 12 + size
    return types


def _round_problems(path, src):
    """Che cosa non va in un gabbro_screenshot_N.png gia' scritto (elenco vuoto = a posto)."""
    if not os.path.exists(path):
        return ["manca"]
    with open(path, "rb") as fh:
        data = fh.read()
    try:
        img = Image.open(io.BytesIO(data))
        img.load()
    except (OSError, SyntaxError, ValueError):
        return ["non e' un'immagine leggibile"]
    out = []
    if img.format != "PNG" or _chunks(data) != [b"IHDR", b"IDAT", b"IEND"]:
        out.append("non e' un PNG con i soli IHDR, IDAT e IEND")
    if img.size != GABBRO_SIZE:
        out.append("misura %dx%d, attesa %dx%d" % (img.size + GABBRO_SIZE))
    if img.mode != "RGBA":
        return out + ["modo %s invece di RGBA: angoli non trasparenti" % img.mode]
    w, h = img.size
    if any(img.getpixel(xy)[3] for xy in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1))):
        out.append("angoli non trasparenti")
    if _transparent(img) != _transparent(src):
        out.append("%d pixel trasparenti, nella sorgente %d" % (_transparent(img), _transparent(src)))
    return out


def _check_set(shots, report):
    """Controlli sull'insieme degli screenshot, solo con --check: numero, file in piu', trasparenza dei gabbro."""
    names = [name for name, _ in shots]
    ok = True
    for plat in sorted({name.split("_")[0] for name in names}):
        n = sum(1 for name in names if name.startswith(plat + "_"))
        good = n <= MAX_SHOTS
        ok &= good
        report.append("%s%s: %d screenshot (massimo %d)" % ("ok        " if good else "TROPPI    ", plat, n, MAX_SHOTS))
    extra = sorted(f for f in os.listdir(HERE)
                   if fnmatch.fnmatchcase(f.lower(), "*_screenshot_*.png") and f not in names)
    for name in extra:
        report.append("IN PIU'   %s" % name)
    if not extra:
        report.append("ok        nessun altro *_screenshot_*.png in store/")
    ok &= not extra
    for name, img in shots:
        if not name.startswith("gabbro_"):
            continue
        bad = _round_problems(os.path.join(HERE, name), img)
        ok &= not bad
        report.append("ROTONDO   %s: %s" % (name, "; ".join(bad)) if bad
                      else "ok        %s: angoli trasparenti, %d pixel" % (name, _transparent(img)))
    return ok


def main(argv=None):
    ap = argparse.ArgumentParser(description="asset store di Galleria")
    ap.add_argument("--check", action="store_true",
                    help="verifica senza scrivere (exit 1 se qualcosa differisce)")
    args = ap.parse_args(argv)

    emery = _load(SRC_EMERY, EMERY_SIZE)
    flint = _load(SRC_FLINT, FLINT_SIZE)
    emery2 = _load(SRC_EMERY_2, EMERY_SIZE)
    emery3 = _load(SRC_EMERY_3, EMERY_SIZE)
    flint2 = _load(SRC_FLINT_2, FLINT_SIZE)
    emery4 = _load(SRC_EMERY_4, EMERY_SIZE)
    emery5 = _load(SRC_EMERY_5, EMERY_SIZE)
    flint3 = _load(SRC_FLINT_3, FLINT_SIZE)
    gabbro = [_load(src, GABBRO_SIZE, "RGBA") for src in (SRC_GABBRO_1, SRC_GABBRO_2, SRC_GABBRO_3, SRC_GABBRO_4)]

    square = emery.crop((0, CROP_TOP, 200, CROP_TOP + 200))

    report = []
    ok = True
    for size in ICON_SIZES:
        icon = square if size == 200 else square.resize((size, size), Image.LANCZOS)
        ok &= _emit(os.path.join(HERE, "icon_%d.png" % size), _encode(icon),
                    args.check, report)

    shots = (                      # nomi con la piattaforma come PRIMO token: `pebble publish --screenshots`
        ("emery_screenshot_1.png", emery),
        ("flint_screenshot_1.png", flint),
        ("emery_screenshot_2.png", emery2),
        ("emery_screenshot_3.png", emery3),
        ("flint_screenshot_2.png", flint2),
        ("emery_screenshot_4.png", emery4),
        ("emery_screenshot_5.png", emery5),
        ("flint_screenshot_3.png", flint3),
    ) + tuple(("gabbro_screenshot_%d.png" % n, img) for n, img in enumerate(gabbro, 1))
    for name, img in shots:
        ok &= _emit(os.path.join(HERE, name), _encode(img), args.check, report)

    if args.check:
        ok &= _check_set(shots, report)

    for line in report:
        print(line)
    if args.check and not ok:
        print("check FALLITO: rigenerare con python3 store/make_assets.py; un file in piu' va tolto a mano")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
