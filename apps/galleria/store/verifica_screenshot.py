#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gli screenshot online sono quelli del repo? Controllo in SOLA LETTURA, da usare dopo un publish (S24, D281).

Legge da stdin la scheda JSON che `pebble app-update` stampa quando e' lanciato SENZA opzioni (con un'opzione scrive
nello store), scarica le immagini pubbliche e le confronta con i <piattaforma>_screenshot_N.png della cartella indicata:
numero per piattaforma, ordine, misura e pixel. Non scrive file e non modifica niente nello store.

Uso, da apps/galleria con tools/pebble-env.sh caricato:
  pebble app-update | python3 -I store/verifica_screenshot.py store emery=5 flint=3 gabbro=4
  python3 -I store/verifica_screenshot.py --selftest      # senza rete, su immagini create in memoria

La scheda contiene dati dell'account: non viene mai stampata, nemmeno in caso di errore. Escono solo la versione, le
piattaforme e una riga per screenshot. Una piattaforma online che non e' fra le attese conta come attesa 0.

Il confronto: lo store ricodifica i PNG con una palette (differenza media misurata sugli emery 0,04-0,14 su 255), quindi
i byte non coincidono mai e si guarda la differenza media dei pixel, SOGLIA 1,0. Fra due nostri screenshot diversi della
stessa piattaforma la differenza piu' piccola e' 24,8 (gabbro 3 e 4, 27/12/2026). Le immagini si compongono su nero:
angoli trasparenti e angoli neri di un gabbro valgono uguale; il numero di pixel trasparenti online e' solo stampato.

Uscita: 0 solo con «ESITO: 0 problemi»; 1 = almeno un KO; 2 = controllo non fatto (argomenti, scheda in un formato
inatteso, rete, file del repo che manca): non dice niente sugli screenshot, si rilancia. Dopo un publish le immagini
possono comparire in ritardo: davanti a un KO aspettare e rileggere prima di intervenire.
Dipendenze: Python 3 e Pillow.
"""

import argparse
import io
import json
import os
import re
import sys
import urllib.error
import urllib.request

from PIL import Image, ImageChops, ImageStat

SIZE = {"emery": (200, 228), "flint": (144, 168), "gabbro": (260, 260)}
SOGLIA = 1.0
ASSETS = "https://assets.repebble.com"
MAX_BYTES = 8 * 1024 * 1024      # nessuno screenshot arriva a tanto
RE_PIATT = re.compile(r"[a-z0-9]{1,20}")
RE_VERS = re.compile(r"[0-9]{1,5}(\.[0-9]{1,5}){1,2}")

EXIT_OK, EXIT_KO, EXIT_ERRORE = 0, 1, 2


class Errore(Exception):
    """Controllo non fatto. Il messaggio va a video: mai metterci pezzi della scheda."""


def _leggi_scheda(testo):
    """(versione, piattaforme, {piattaforma: [url]}) dalla scheda; Errore se non ha la forma attesa."""
    try:
        app = json.loads(testo)
    except (ValueError, RecursionError):
        raise Errore("stdin non e' JSON: serve l'uscita di `pebble app-update` senza opzioni (collegati?)") from None
    try:
        versione = app["latest_release"]["version"]
        piatt = app["supported_platforms"]
        assets = [(a["platform"], a.get("screenshots") or []) for a in app["assets"]]
    except (KeyError, TypeError, AttributeError):
        raise Errore("scheda in un formato inatteso: mancano latest_release, supported_platforms o assets") from None
    if not isinstance(versione, str) or not RE_VERS.fullmatch(versione):
        raise Errore("scheda in un formato inatteso: la versione non e' un numero di versione")
    if not isinstance(piatt, list) or not all(_nome_ok(p) for p in piatt):
        raise Errore("scheda in un formato inatteso: supported_platforms")
    online = {}
    for p, urls in assets:
        if not _nome_ok(p) or p in online:
            raise Errore("scheda in un formato inatteso: piattaforma non valida o ripetuta in assets")
        if not isinstance(urls, list) or not all(isinstance(u, str) for u in urls):
            raise Errore("scheda in un formato inatteso: screenshots di %s" % p)
        online[p] = urls
    return versione, piatt, online


def _nome_ok(p):
    return isinstance(p, str) and RE_PIATT.fullmatch(p) is not None


def _url(u):
    """Indirizzo pubblico: la scheda da' percorsi «/api/assets/…», serviti da assets.repebble.com senza «/api/assets»."""
    if u.startswith("/"):
        u = ASSETS + u.replace("/api/assets/", "/", 1)
    if not u.startswith(ASSETS + "/"):      # con la barra: «assets.repebble.com@altro» e' un altro host
        raise Errore("scheda in un formato inatteso: l'indirizzo di uno screenshot non e' di assets.repebble.com")
    return u


def _scarica(u):
    try:
        req = urllib.request.Request(u, headers={"User-Agent": "curl/8"})
        with urllib.request.urlopen(req, timeout=30) as r:
            dati = r.read(MAX_BYTES + 1)
    except urllib.error.HTTPError as e:
        raise Errore("rete: lo store risponde %d per uno screenshot" % e.code) from None
    except Exception as e:           # rete, TLS, indirizzo malformato: solo il tipo, il testo puo' contenere l'indirizzo
        raise Errore("rete: screenshot non scaricato (%s)" % type(e).__name__) from None
    if len(dati) > MAX_BYTES:
        raise Errore("rete: uno screenshot supera %d byte" % MAX_BYTES)
    return dati


def _apri(dati):
    """Immagine caricata, oppure None se i byte non sono un'immagine leggibile."""
    try:
        im = Image.open(io.BytesIO(dati))
        im.load()
        return im
    except Exception:                # Pillow solleva tipi diversi a seconda del formato
        return None


def _su_nero(im):
    rgba = im.convert("RGBA")
    base = Image.new("RGBA", rgba.size, (0, 0, 0, 255))
    base.alpha_composite(rgba)
    return base.convert("RGB")


def _file_repo(cartella):
    def leggi(p, i):
        nome = "%s_screenshot_%d.png" % (p, i)
        try:
            with open(os.path.join(cartella, nome), "rb") as fh:
                return fh.read()
        except OSError:
            raise Errore("file del repo non leggibile: %s" % nome) from None
    return leggi


def confronta(attesi, online, leggi, scarica, out):
    """Numero dei problemi. leggi(piattaforma, n) e scarica(url) danno i byte: il selftest li sostituisce."""
    ko = 0
    for p in sorted(set(attesi) | set(online)):
        n, urls = attesi.get(p, 0), online.get(p, [])
        if len(urls) != n:
            ko += 1
            print("KO %s: %d online, attesi %d" % (p, len(urls), n), file=out)
        for i, u in enumerate(urls, 1):
            if i > n:
                ko += 1
                print("KO %s %d: in piu'" % (p, i), file=out)
                continue
            rif = _apri(leggi(p, i))
            if rif is None or rif.size != SIZE[p]:
                raise Errore("%s_screenshot_%d.png del repo non e' un'immagine %dx%d" % ((p, i) + SIZE[p]))
            im = _apri(scarica(_url(u)))
            if im is None:
                ko += 1
                print("KO %s %d: online non e' un'immagine leggibile" % (p, i), file=out)
                continue
            testa = "%s %d %s %dx%d" % ((p, i, im.format) + im.size)
            if im.size != SIZE[p]:
                ko += 1
                print("KO %s: attesa %dx%d" % ((testa,) + SIZE[p]), file=out)
                continue
            d = sum(ImageStat.Stat(ImageChops.difference(_su_nero(im), _su_nero(rif))).mean) / 3
            trasp = im.convert("RGBA").getchannel("A").histogram()[0]
            ok = d < SOGLIA
            ko += not ok
            print("%s %s diff media %.2f, pixel trasparenti %d" % ("ok" if ok else "KO", testa, d, trasp), file=out)
    return ko


def controlla(testo, attesi, leggi, scarica, out, err):
    """Il controllo intero; ritorna il codice di uscita. Nessuna eccezione esce da qui."""
    try:
        versione, piatt, online = _leggi_scheda(testo)
        print("versione online: %s, piattaforme: %s" % (versione, ", ".join(piatt)), file=out)
        ko = confronta(attesi, online, leggi, scarica, out)
    except Errore as e:
        print("ERRORE, controllo non fatto: %s" % e, file=err)
        return EXIT_ERRORE
    except Exception as e:           # mai un traceback: potrebbe mostrare la scheda
        print("ERRORE, controllo non fatto: imprevisto (%s)" % type(e).__name__, file=err)
        return EXIT_ERRORE
    print("ESITO: %d problemi" % ko, file=out)
    return EXIT_KO if ko else EXIT_OK


def _attesi(voci):
    attesi = {}
    for v in voci:
        p, _, n = v.partition("=")
        if p not in SIZE or p in attesi or not re.fullmatch(r"[0-9]{1,2}", n):
            raise Errore("atteso <piattaforma>=<numero>, una volta sola, con piattaforma fra %s"
                         % ", ".join(sorted(SIZE)))
        attesi[p] = int(n)
    return attesi


# --- selftest ---------------------------------------------------------------------------------------------------------

def _png(im):
    buf = io.BytesIO()
    im.save(buf, format="PNG")
    return buf.getvalue()


def _finta(p, seme, angoli=None):
    """Immagine di prova nella misura di p; angoli: None = opaca, oppure il colore RGBA fuori dal cerchio."""
    w, h = SIZE[p]
    im = Image.new("RGBA", (w, h))
    px = im.load()
    for y in range(h):
        for x in range(w):
            fuori = (2 * x + 1 - w) ** 2 + (2 * y + 1 - h) ** 2 > w * w
            px[x, y] = angoli if angoli and fuori else ((x * seme) % 256, (y * seme) % 256, (x + y) % 256, 255)
    return im


def selftest(out=sys.stdout):
    ok = fail = 0
    segreto = "SEGRETO-DELL-ACCOUNT"

    def t(nome, cond):
        nonlocal ok, fail
        if cond:
            ok += 1
        else:
            fail += 1
            print("FALLITO: %s" % nome, file=out)

    trasparenti, neri = (90, 200, 30, 0), (0, 0, 0, 255)
    repo = {("emery", 1): _png(_finta("emery", 3)), ("emery", 2): _png(_finta("emery", 7)),
            ("gabbro", 1): _png(_finta("gabbro", 5, trasparenti))}
    e1, e2, g1 = repo["emery", 1], repo["emery", 2], repo["gabbro", 1]

    def leggi(p, i):
        if (p, i) not in repo:
            raise Errore("file del repo non leggibile: %s_screenshot_%d.png" % (p, i))
        return repo[p, i]

    def prova(online, attesi, scarica=None, testo=None):
        """Un giro intero con lo store finto; online = {piattaforma: [byte]}. Da' (uscita, testo a video)."""
        rete, assets = {}, []
        for p, imm in online.items():
            for i, dati in enumerate(imm):
                rete["%s/screenshots/x/%s/%d.png" % (ASSETS, p, i)] = dati
            assets.append({"platform": p, "screenshots": ["/api/assets/screenshots/x/%s/%d.png" % (p, i)
                                                          for i in range(len(imm))]})
        if testo is None:
            testo = json.dumps({"title": segreto, "app_uuid": segreto, "latest_release": {"version": "1.4.0"},
                                "supported_platforms": sorted(online), "assets": assets})
        o, e = io.StringIO(), io.StringIO()
        rc = controlla(testo, attesi, leggi, scarica or rete.__getitem__, o, e)
        video = o.getvalue() + e.getvalue()
        t("la scheda non finisce a video", segreto not in video and "/screenshots/" not in video)
        t("ESITO solo a controllo fatto", ("ESITO: " in video) == (rc != EXIT_ERRORE))
        t("uscita 0 solo con 0 problemi", (rc == EXIT_OK) == ("ESITO: 0 problemi\n" in video))
        return rc, video

    tutti = {"emery": 2, "gabbro": 1}
    rc, v = prova({"emery": [e1, e2], "gabbro": [g1]}, tutti)
    t("uguali = ok", rc == EXIT_OK and v.count("\nok ") == 3)
    palette = _png(Image.open(io.BytesIO(e1)).convert("RGB").point(lambda c: min(255, c + (c % 7 == 0))))
    t("ricodifica leggera = ok", palette != e1 and prova({"emery": [palette]}, {"emery": 1})[0] == EXIT_OK)
    rc, v = prova({"emery": [e2, e1], "gabbro": [g1]}, tutti)
    t("diverse o in un altro ordine = KO", rc == EXIT_KO and "KO emery 1" in v and "KO emery 2" in v)
    rc, v = prova({"emery": [e1, _png(_finta("emery", 7).resize((144, 168)))], "gabbro": [g1]}, tutti)
    t("misura sbagliata = KO", rc == EXIT_KO and "KO emery 2 PNG 144x168: attesa 200x228" in v and "ESITO: 1 " in v)
    rc, v = prova({"emery": [e1], "gabbro": [g1]}, tutti)
    t("uno in meno = KO", rc == EXIT_KO and "KO emery: 1 online, attesi 2" in v)
    rc, v = prova({"emery": [e1, e2]}, tutti)
    t("piattaforma assente = KO", rc == EXIT_KO and "KO gabbro: 0 online, attesi 1" in v)
    rc, v = prova({"emery": [e1, e2, e1], "gabbro": [g1]}, tutti)
    t("uno in piu' = KO", rc == EXIT_KO and "KO emery: 3 online, attesi 2" in v and "KO emery 3: in piu'" in v)
    rc, v = prova({"emery": [e1, e2], "gabbro": [g1], "basalt": [e1]}, tutti)
    t("piattaforma non attesa = KO", rc == EXIT_KO and "KO basalt 1: in piu'" in v)
    rc, v = prova({"gabbro": [_png(_finta("gabbro", 5, neri))]}, {"gabbro": 1})
    t("angoli trasparenti e neri = uguali", rc == EXIT_OK and "diff media 0.00, pixel trasparenti 0" in v)
    t("angoli bianchi = KO", prova({"gabbro": [_png(_finta("gabbro", 5, (255,) * 4))]}, {"gabbro": 1})[0] == EXIT_KO)
    t("non un'immagine = KO", prova({"emery": [b"<html>"]}, {"emery": 1})[0] == EXIT_KO)

    def rete_giu(_u):
        raise Errore("rete: screenshot non scaricato (URLError)")

    def rotta(_u):
        raise RuntimeError(segreto)

    t("rete assente = 2", prova({"emery": [e1]}, {"emery": 1}, rete_giu)[0] == EXIT_ERRORE)
    t("imprevisto = 2, senza testo", prova({"emery": [e1]}, {"emery": 1}, rotta)[0] == EXIT_ERRORE)
    t("file del repo che manca = 2", prova({"flint": [e1]}, {"flint": 1})[0] == EXIT_ERRORE)
    buona = {"latest_release": {"version": "1.4.0"}, "supported_platforms": ["emery"], "assets": []}
    for nome, testo in (
            ("vuota", ""), ("non JSON", segreto), ("lista", '["%s"]' % segreto), ("annidata", "[" * 200000),
            ("senza assets", json.dumps({k: v for k, v in buona.items() if k != "assets"})),
            ("versione strana", json.dumps(dict(buona, latest_release={"version": segreto}))),
            ("piattaforme strane", json.dumps(dict(buona, supported_platforms=[segreto]))),
            ("assets di testo", json.dumps(dict(buona, assets=[segreto]))),
            ("screenshot non testo", json.dumps(dict(buona, assets=[{"platform": "emery", "screenshots": [{}]}]))),
            ("piattaforma ripetuta", json.dumps(dict(buona, assets=[{"platform": "emery"}] * 2)))):
        t("scheda %s = 2" % nome, prova({}, {"emery": 1}, testo=testo)[0] == EXIT_ERRORE)
    chiesti = []

    def spia(u):
        chiesti.append(u)
        return e1

    for u, atteso in (("file:" + segreto, EXIT_ERRORE), ("https://altro.example/x.png", EXIT_ERRORE),
                      ("https://assets.repebble.com@altro.example/x", EXIT_ERRORE), (ASSETS + "/x.png", EXIT_OK)):
        testo = json.dumps(dict(buona, assets=[{"platform": "emery", "screenshots": [u]}]))
        t("indirizzo %s = %d" % (u, atteso), prova({}, {"emery": 1}, spia, testo)[0] == atteso)
    t("chiesto solo l'indirizzo dello store", chiesti == [ASSETS + "/x.png"])

    t("attesi letti", _attesi(["emery=5", "gabbro=4"]) == {"emery": 5, "gabbro": 4})
    for voci in (["emery"], ["emery=x"], ["pippo=1"], ["emery=1", "emery=2"], ["emery=-1"]):
        try:
            _attesi(voci)
            t("attesi rifiutati: %s" % voci, False)
        except Errore:
            t("attesi rifiutati", True)
    print("verifica_screenshot selftest: %d ok, %d falliti" % (ok, fail), file=out)
    return EXIT_KO if fail else EXIT_OK


def main(argv=None):
    ap = argparse.ArgumentParser(description="screenshot online contro i file del repo (sola lettura; scheda da stdin)")
    ap.add_argument("cartella", nargs="?", help="la cartella store/ con i <piattaforma>_screenshot_N.png")
    ap.add_argument("attesi", nargs="*", metavar="piattaforma=N", help="quanti screenshot aspettarsi, es. emery=5")
    ap.add_argument("--selftest", action="store_true", help="prova la logica senza rete, poi esce")
    args = ap.parse_args(argv)
    if args.selftest:
        return selftest()
    if not args.cartella or not args.attesi:
        ap.error("servono la cartella store/ e almeno un piattaforma=N")
    try:
        attesi = _attesi(args.attesi)
    except Errore as e:
        ap.error(str(e))
    if sys.stdin.isatty():
        ap.error("la scheda si legge da stdin: pebble app-update | python3 -I store/verifica_screenshot.py ...")
    testo = sys.stdin.buffer.read().decode("utf-8", "replace")
    return controlla(testo, attesi, _file_repo(args.cartella), _scarica, sys.stdout, sys.stderr)


if __name__ == "__main__":
    sys.exit(main())
