#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
elf_equiv.py - prova che un cambio dei sorgenti non tocca il codice macchina di una piattaforma (S21, S22).

A CHE SERVE
-----------
Nel blocco 2 il C nuovo sta sotto `#if defined(PBL_ROUND)`: emery e flint devono restare quelli della 1.3.0. Tre livelli:
  1. identita' stretta (`confronta`): le sezioni .text e .data dei due build/<piatt>/pebble-app.elf sono uguali byte per
     byte. Anche .got e la dimensione di .bss contano: un array piu' lungo puo' non cambiare una sola istruzione;
  2. equivalenza a numeri di riga neutri (`equivalenza`): APP_LOG mette __LINE__ nel codice, quindi una riga aggiunta
     sopra un APP_LOG cambia un numero (e a volte la lunghezza dell'istruzione) anche se la logica e' la stessa. Si
     compilano due COPIE in cui APP_LOG riceve 0 al posto di __LINE__ e si confrontano quelle.
  3. confronto oggetto per oggetto (`oggetti`, S22): quali file .o sono cambiati fra due build gia' fatte.
Il livello 1 dice «stesso binario», il 2 «stesso programma, cambiano al piu' i numeri di riga dei log», il 3 «cambiano solo
questi file C».

QUALE LIVELLO SERVE
-------------------
  - emery e flint non devono cambiare affatto: `confronta`, e basta (rc 0 = lo stesso codice e gli stessi dati);
  - e' voluto che cambi UN file (S22: storage.c senza la conversione dei dati): `oggetti --attesi storage`. Qui `confronta` non
    aiuta: tutto cio' che nel binario viene dopo si sposta, e quasi ogni funzione cambia nei soli salti e indirizzi;
  - si sono mosse righe sopra un APP_LOG senza toccare la logica: `equivalenza`. Per `oggetti` un file cosi' e' DIVERSO,
    perche' il numero di riga sta nel codice.

USO (dalla radice del repo)
---------------------------
    python3 tools/gate/elf_equiv.py sezioni apps/galleria/build [--json FILE]
    python3 tools/gate/elf_equiv.py confronta RIF/build apps/galleria/build [--piattaforme emery,flint] [--simboli]
    python3 tools/gate/elf_equiv.py oggetti RIF/build apps/galleria/build [--piattaforme emery,flint] [--attesi storage]
                                            [--nuovi round_geom,gal_chk] [--simboli]
    python3 tools/gate/elf_equiv.py neutra apps/galleria CARTELLA_NUOVA
    python3 tools/gate/elf_equiv.py equivalenza git:0ec5ac3 apps/galleria --lavoro CARTELLA [--piattaforme emery,flint]
    python3 tools/gate/elf_equiv.py --selftest

sezioni      per ogni piattaforma con un pebble-app.elf: dimensione e SHA-256 di .text, .data e .got (contenuto estratto
             con objcopy), dimensione di .bss e il «Total footprint in RAM» della build, che e' la colonna `dec` di
             arm-none-eabi-size senza -A (con -A: .header + .note.gnu.build-id + .text + .data + .got + .got.plt + .bss).
confronta    tabella IDENTICA / DIVERSA. Se una sezione e' diversa: quanti byte e i primi scostamenti; con --simboli le
             funzioni in cui cadono (per nome, con nm; un nome `static` ripetuto in piu' file ha un #N in ordine di
             indirizzo). Se una funzione si allunga, quelle che la chiamano cambiano nei soli salti: guardare prima le
             funzioni nuove, tolte o con un'altra lunghezza. Le risorse (app_resources.pbpack) sono nella tabella ma
             fuori dal verdetto.
oggetti      tabella uguale / DIVERSO / NUOVO / TOLTO per ogni file oggetto e piattaforma, con i byte (codice + dati + bss, senza
             debug). Vedi «IL CONFRONTO OGGETTO PER OGGETTO». Con --simboli, per i DIVERSI, le funzioni e i dati cambiati.
neutra       copia l'app (esclusioni canoniche del progetto: niente build/, .pbw, log e .lock-waf*) e, nella copia, dopo
             ogni #include <pebble.h> di src/c aggiunge la definizione di APP_LOG letta nel pebble.h dell'SDK attivo, con
             0 al posto di __LINE__. L'SDK e l'originale non si toccano. La copia serve solo a confrontare: non si
             installa e non si pubblica.
equivalenza  due copie neutre in una sottocartella nuova di --lavoro, `pebble build` di ciascuna (senza GALLERIA_DEFINES ne'
             CFLAGS dell'ambiente), via i .lock-waf*, confronto e verdetto. Un albero e' una cartella oppure git:<ref>
             (apps/galleria di quel commit, con git archive). Le copie restano li': si possono cancellare, mai
             con `pebble clean`.

IL CONFRONTO OGGETTO PER OGGETTO
--------------------------------
Gli oggetti sono quelli di waf: build/src/**/<nome>.c.<N>.o e build/<piatt>/src/*.c.<N>.o, dove N e' un numero per piattaforma che
cambia da una build all'altra e si legge da build/<piatt>/appinfo.auto.c.<N>.o. Quest'ultimo resta fuori: porta la versione
dell'app. Un file di src/c si chiama con il suo nome senza .c (`storage`), gli altri con `.auto` (`message_keys.auto`).
Di ogni oggetto si confrontano il codice disassemblato, i byte, la dimensione, l'allineamento e le rilocazioni di ogni sezione,
piu' le variabili «common» (l'SDK compila con -fcommon: un array globale non inizializzato non sta in nessuna sezione). Le
informazioni di debug no: cambiano con la cartella in cui si compila.
Verdetto, per OGNI piattaforma chiesta: 0 se i DIVERSI sono esattamente quelli di --attesi e i NUOVI esattamente quelli di --nuovi
(senza opzioni: tutti uguali). Un nome dichiarato che invece e' uguale da' 1, come uno non dichiarato: puo' essere una build
rimasta indietro. Un oggetto TOLTO da' sempre 1. Se un file cambia su una piattaforma sola: due corse con --piattaforme.
Un oggetto puo' cambiare senza che cambi il binario: il linker scarta le funzioni che nessuno chiama (S22: round_geom.c ha una
funzione in piu', che serve solo al rotondo). Resta DIVERSO e va dichiarato, perche' il verdetto e' sugli oggetti; ma la
tabella lo dice accanto, in due modi:
  - «il binario non cambia»: .text, .data, .got e .bss dei due ELF sono identici, come direbbe `confronta`. E' una prova;
  - «scartato dal linker»: il binario e' cambiato per altro, ma nessun simbolo delle parti cambiate compare nell'ELF. Si guarda
    l'ELF e non la mappa del linker perche' waf ne scrive una sola (build/pebble-app.map), quella dell'ultima piattaforma.
Al contrario, se il binario cambia e nessun oggetto lo spiega (linker, librerie dell'SDK) il verdetto e' 1.

PERCHE' NON -D__LINE__=0
------------------------
Il gcc 14.2.1 dell'SDK lo rifiuta con -Werror («"__LINE__" redefined»), anche con -Wno-builtin-macro-redefined, che non
copre __LINE__ (provato il 26/12/2026): servirebbe spegnere -Werror per tutta la build.

CHE COSA NON CONTROLLA
----------------------
.header (porta la versione dell'app: cambia con package.json) e .note.gnu.build-id (impronta che comprende le informazioni
di debug): per questo pebble-app.bin puo' cambiare con .text e .data uguali. Il worker, il PKJS e il contenuto delle
risorse. Che le build date a `confronta` e `oggetti` siano senza GALLERIA_DEFINES: farle pulite. `equivalenza` non vede un cambio dei
soli numeri di riga: e' il suo scopo.

ETA' DELLA BUILD
----------------
Un ELF piu' vecchio di src/c, package.json o wscript e' un errore (2), mai un «identico»: una build fallita lascia l'ELF di
prima. Puo' essere un falso allarme (file solo toccato, o un commento in fondo: gli oggetti non cambiano e waf non
ricollega): si toglie con `rm -rf build` e una build nuova. Per confrontare il repo partire sempre da una build da zero.

Solo libreria standard, Python >= 3.10; servono la toolchain dell'SDK attivo, rsync, git e, per `equivalenza`, pebble.
Codici d'uscita: 0 identici / equivalenti / come dichiarato / fatto; 1 diversi; 2 argomenti sbagliati, file mancante, build fallita o vecchia.
"""

import argparse
import contextlib
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
APP_REL = "apps/galleria"
SDK = Path("~/.local/share/pebble-sdk/SDKs/current").expanduser()
TOOLCHAIN = SDK / "toolchain/arm-none-eabi/bin"
ELF, PBPACK = "pebble-app.elf", "app_resources.pbpack"
PLATS_DEFAULT = "emery,flint"
CONTENUTO = (".text", ".data", ".got")          # confrontate byte per byte
# le esclusioni di CLAUDE.md, «Copie di un'app per prove o agenti»
ESCLUSIONI = ("build", "build_s8", "node_modules", "*.pbw", "/*.log", ".lock-waf*")
# variabili che cambierebbero la build di nascosto (wscript di Galleria e add_os_flags di waf)
ENV_VIA = ("GALLERIA_DEFINES", "CFLAGS", "CPPFLAGS", "LDFLAGS", "LINKFLAGS")
MAX_OFFSET, MAX_SIMBOLI = 8, 25
# sezioni di un oggetto che non finiscono sull'orologio
SENZA_PESO = (".debug", ".comment", ".ARM.attributes", ".note")

EXIT_OK, EXIT_DIVERSO, EXIT_ERRORE = 0, 1, 2

RE_INCLUDE = re.compile(r'^[ \t]*#[ \t]*include[ \t]*[<"]pebble\.h[>"](.*)$')
RE_APP_LOG = re.compile(r"^[ \t]*#[ \t]*(?:define|undef)[ \t]+APP_LOG\b")
RE_INSTABILE = re.compile(r"\b__(?:LINE|COUNTER|DATE|TIME|TIMESTAMP|FILE)__\b")


class ErroreEquiv(Exception):
    """Codice d'uscita 2."""


# ------------------------------------------------------------------ lettura degli ELF

def esegui(cmd, **kw):
    """subprocess.run che trasforma ogni fallimento in ErroreEquiv."""
    try:
        r = subprocess.run([str(c) for c in cmd], stdin=subprocess.DEVNULL, capture_output=True, **kw)
    except OSError as e:
        raise ErroreEquiv("%s non parte (%s)" % (cmd[0], e))
    if r.returncode:
        raise ErroreEquiv("%s: uscita %d\n%s" % (Path(str(cmd[0])).name, r.returncode,
                                                r.stderr.decode("utf-8", "replace").strip()))
    return r.stdout


def strumento(nome):
    p = TOOLCHAIN / ("arm-none-eabi-" + nome)
    if not p.is_file():
        raise ErroreEquiv("manca %s (SDK attivo? tools/setup-env.sh)" % p)
    return p


def tabella_sezioni(testo):
    """`size -A -d` -> {sezione: (dimensione, indirizzo)}."""
    out = {}
    for riga in testo.splitlines():
        p = riga.split()
        if len(p) == 3 and p[0].startswith(".") and p[1].isdigit() and p[2].isdigit():
            out[p[0]] = (int(p[1]), int(p[2]))
    return out


def footprint(testo):
    """`size` senza -A: colonna dec della seconda riga = «Total footprint in RAM»."""
    righe = [r.split() for r in testo.splitlines()]
    if len(righe) < 2 or righe[0][3:4] != ["dec"] or not righe[1][3].isdigit():
        raise ErroreEquiv("uscita di arm-none-eabi-size non riconosciuta")
    return int(righe[1][3])


def leggi_elf(elf):
    """{contenuto: {sezione: bytes}, indirizzo: {sezione: int}, bss: int, footprint: int}"""
    elf = Path(elf)
    if not elf.is_file():
        raise ErroreEquiv("manca %s" % elf)
    sez = tabella_sezioni(esegui([strumento("size"), "-A", "-d", elf]).decode())
    out = {"elf": elf, "contenuto": {}, "indirizzo": {}, "bss": sez.get(".bss", (0, 0))[0],
           "footprint": footprint(esegui([strumento("size"), elf]).decode())}
    if ".text" not in sez:
        raise ErroreEquiv("%s non ha una sezione .text" % elf)
    with tempfile.TemporaryDirectory(prefix="elf_equiv-") as tmp:
        for nome in CONTENUTO:
            dim, ind = sez.get(nome, (0, 0))
            dati = b""
            if dim:
                f = Path(tmp) / "sezione.bin"
                esegui([strumento("objcopy"), "-O", "binary", "-j", nome, elf, f])
                dati = f.read_bytes()
            if len(dati) != dim:
                raise ErroreEquiv("%s: objcopy ha estratto %d byte di %s, l'ELF ne dichiara %d" % (elf, len(dati), nome, dim))
            out["contenuto"][nome], out["indirizzo"][nome] = dati, ind
    return out


def ordina(nomi):
    """emery e flint per prime, come negli altri strumenti del gate."""
    return [p for p in ("emery", "flint") if p in nomi] + sorted(set(nomi) - {"emery", "flint"})


def trova_build(cartella):
    """La cartella build/ (o quella dell'app, che la contiene) -> (build, piattaforme presenti)."""
    c = Path(cartella).expanduser().resolve()
    for b in (c, c / "build"):
        plats = ordina([p.parent.name for p in b.glob("*/" + ELF)])
        if plats:
            return b, plats
    raise ErroreEquiv("%s: nessuna sottocartella con %s (serve `pebble build`)" % (c, ELF))


def controlla_eta(build, plats):
    """ErroreEquiv se un ELF e' piu' vecchio dei sorgenti dell'app che lo contiene."""
    app = build.parent
    if not (app / "src/c").is_dir():
        return
    fonti = [f for f in (app / "src/c").rglob("*") if f.is_file()]
    fonti += [f for f in (app / "package.json", app / "wscript") if f.is_file()]
    recente = max(fonti, key=lambda f: f.stat().st_mtime)
    vecchi = [p for p in plats if (build / p / ELF).stat().st_mtime < recente.stat().st_mtime]
    if vecchi:
        raise ErroreEquiv("in %s l'ELF di %s e' piu' vecchio di %s: rifare la build da zero (`rm -rf build` in quella cartella, "
                          "poi `pebble build`) e controllare che finisca bene" % (build, ", ".join(vecchi), recente.relative_to(app)))


def sha(dati):
    return hashlib.sha256(dati).hexdigest()


# ------------------------------------------------------------------ sezioni

def cmd_sezioni(cartella, file_json, out):
    build, plats = trova_build(cartella)
    controlla_eta(build, plats)
    avvisi = []
    sdk = SDK.resolve().name
    dati = {"build": str(build), "sdk": sdk, "piattaforme": {}}
    print("%s  (SDK attivo %s)" % (build, sdk), file=out)
    for p in plats:
        e = leggi_elf(build / p / ELF)
        voce = {n[1:]: {"byte": len(c), "sha256": sha(c)} for n, c in e["contenuto"].items()}
        voce["bss"] = {"byte": e["bss"]}
        voce["footprint_ram"] = e["footprint"]
        dati["piattaforme"][p] = voce
        print("  %s" % p, file=out)
        for n in CONTENUTO:
            print("    %-6s %7d B  sha256 %s" % (n, voce[n[1:]]["byte"], voce[n[1:]]["sha256"]), file=out)
        print("    %-6s %7d B" % (".bss", e["bss"]), file=out)
        print("    Total footprint in RAM: %d bytes" % e["footprint"], file=out)
        if (build / p / "pebble-worker.elf").is_file():
            avvisi.append("ATTENZIONE: %s ha anche un pebble-worker.elf, che questo strumento non guarda" % p)
    if file_json:
        try:
            Path(file_json).expanduser().write_text(json.dumps(dati, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        except OSError as e:
            raise ErroreEquiv("non scrivo %s (%s)" % (file_json, e))
    for a in avvisi:
        print(a, file=out)
    return EXIT_OK


# ------------------------------------------------------------------ confronta

def byte_diversi(a, b):
    """Posizioni diverse nella parte comune."""
    return [i for i, (x, y) in enumerate(zip(a, b)) if x != y]


def descrivi_diff(a, b, indirizzo):
    """Una riga: quanti byte e dove cominciano le differenze."""
    d = byte_diversi(a, b)
    comune = min(len(a), len(b))
    testo = "%d byte diversi su %d in comune" % (len(d), comune)
    if len(a) != len(b):
        testo += ", lunghezza %+d (da un byte aggiunto o tolto in poi tutto si sposta)" % (len(b) - len(a))
    if d:
        testo += "; primi scostamenti: " + " ".join("0x%x" % i for i in d[:MAX_OFFSET]) + (" ..." if len(d) > MAX_OFFSET else "")
        testo += " (nell'ELF: + 0x%x)" % indirizzo
    return testo


def leggi_simboli(testo):
    """`nm -S --size-sort` -> [(indirizzo, dimensione, nome)] per indirizzo."""
    out = []
    for riga in testo.splitlines():
        p = riga.split()
        if len(p) == 4 and len(p[2]) == 1:
            out.append((int(p[0], 16), int(p[1], 16), p[3]))
    return sorted(out)


def simboli_di(elf, sezione, simboli):
    """{nome o nome#N: (scostamento nella sezione, byte)} dei simboli che stanno nella sezione."""
    base, dati = elf["indirizzo"][sezione], elf["contenuto"][sezione]
    out, visti = {}, {}
    for ind, dim, nome in simboli:
        off = ind - base
        if dim and 0 <= off and off + dim <= len(dati):
            visti[nome] = visti.get(nome, 0) + 1
            out[nome if visti[nome] == 1 else "%s#%d" % (nome, visti[nome])] = (off, dati[off:off + dim])
    return out


def confronta_simboli(sa, sb, a, b):
    """Righe di testo: simboli nuovi, tolti, di altra lunghezza e, dopo, quelli lunghi uguale ma diversi."""
    righe = ["solo in A: %s (%d B)" % (n, len(sa[n][1])) for n in sa if n not in sb]
    righe += ["solo in B: %s (%d B)" % (n, len(sb[n][1])) for n in sb if n not in sa]
    comuni = [n for n in sa if n in sb]
    righe += ["%s: %d -> %d B" % (n, len(sa[n][1]), len(sb[n][1])) for n in comuni if len(sa[n][1]) != len(sb[n][1])]
    pari = [(n, len(byte_diversi(sa[n][1], sb[n][1]))) for n in comuni if len(sa[n][1]) == len(sb[n][1])]
    righe += ["%s: %d byte diversi su %d" % (n, k, len(sa[n][1])) for n, k in pari if k]
    if len(a) == len(b):                       # con lunghezze diverse gli scostamenti non si corrispondono
        coperti = set()
        for off, c in sa.values():
            coperti.update(range(off, off + len(c)))
        fuori = [i for i in byte_diversi(a, b) if i not in coperti]
        if fuori:
            righe.append("fuori dai simboli (stringhe, allineamento): %d byte, da 0x%x" % (len(fuori), fuori[0]))
    if len(righe) > MAX_SIMBOLI:
        righe = righe[:MAX_SIMBOLI] + ["... e altre %d righe" % (len(righe) - MAX_SIMBOLI)]
    return righe or ["nessun simbolo cambiato: le differenze stanno fra un simbolo e l'altro (stringhe, allineamento)"]


def apri_coppia(ba, bb, plats, out):
    """Controlli comuni a `confronta` e `oggetti` (cartelle, piattaforme, eta'); ritorna le due cartelle build/."""
    (ba, pa), (bb, pb) = trova_build(ba), trova_build(bb)
    if ba == bb:
        raise ErroreEquiv("A e B sono la stessa cartella: %s" % ba)
    for b, presenti in ((ba, pa), (bb, pb)):
        mancano = [p for p in plats if p not in presenti]
        if mancano:
            raise ErroreEquiv("%s: manca l'ELF di %s" % (b, ", ".join(mancano)))
    print("A = %s\nB = %s" % (ba, bb), file=out)
    controlla_eta(ba, plats)
    controlla_eta(bb, plats)
    return ba, bb


def confronta_build(ba, bb, plats, con_simboli, out):
    """Stampa la tabella delle due build; ritorna le sezioni diverse (lista vuota = identiche)."""
    ba, bb = apri_coppia(ba, bb, plats, out)
    diverse, dettagli, avvisi = [], [], []
    for p in plats:
        ea, eb = leggi_elf(ba / p / ELF), leggi_elf(bb / p / ELF)
        simboli = None
        for n in CONTENUTO:
            a, b = ea["contenuto"][n], eb["contenuto"][n]
            print("  %-7s %-6s %7d  %7d B  %s  %s" % (p, n, len(a), len(b), "IDENTICA" if a == b else "DIVERSA ",
                                                    sha(a)[:16] if a == b else sha(a)[:16] + " / " + sha(b)[:16]), file=out)
            if a == b:
                continue
            diverse.append("%s %s" % (p, n))
            dettagli.append("  %s %s: %s" % (p, n, descrivi_diff(a, b, ea["indirizzo"][n])))
            if con_simboli and n != ".got":
                if simboli is None:
                    simboli = [leggi_simboli(esegui([strumento("nm"), "-S", "--size-sort", e["elf"]]).decode())
                               for e in (ea, eb)]
                dettagli += ["      " + r for r in confronta_simboli(simboli_di(ea, n, simboli[0]),
                                                                   simboli_di(eb, n, simboli[1]), a, b)]
        pari = ea["bss"] == eb["bss"]
        print("  %-7s %-6s %7d  %7d B  %s" % (p, ".bss", ea["bss"], eb["bss"], "IDENTICA (dimensione)" if pari else "DIVERSA"), file=out)
        if not pari:
            diverse.append("%s .bss" % p)
        print("  %-7s RAM    %7d  %7d B  Total footprint in RAM" % (p, ea["footprint"], eb["footprint"]), file=out)
        ra, rb = ba / p / PBPACK, bb / p / PBPACK
        if ra.is_file() and rb.is_file():
            da, db = ra.read_bytes(), rb.read_bytes()
            print("  %-7s risorse%7d  %7d B  %s (fuori dal verdetto)" % (p, len(da), len(db), "uguali" if da == db else "diverse"), file=out)
        for b in (ba, bb):
            if (b / p / "pebble-worker.elf").is_file():
                avvisi.append("ATTENZIONE: %s/%s ha anche un pebble-worker.elf, non confrontato" % (b, p))
    for r in dettagli + avvisi:
        print(r, file=out)
    return diverse


def cmd_confronta(a, b, plats, con_simboli, out):
    diverse = confronta_build(a, b, plats, con_simboli, out)
    if diverse:
        print("ESITO: DIVERSI (%s)" % ", ".join(diverse), file=out)
        return EXIT_DIVERSO
    print("ESITO: IDENTICI su %s" % ", ".join(plats), file=out)
    return EXIT_OK


# ------------------------------------------------------------------ oggetti

def leggi_sezioni_oggetto(testo):
    """`objdump -h -w` -> {sezione: (dimensione, allineamento, ha un contenuto)}, senza debug e commenti."""
    out = {}
    for riga in testo.splitlines():
        m = re.match(r"\s*\d+ (\S+)\s+([0-9a-f]{8})\s+[0-9a-f]{8}\s+[0-9a-f]{8}\s+[0-9a-f]{8}\s+(2\*\*\d+)\s+(.*)$", riga)
        if m and not m.group(1).startswith(SENZA_PESO):
            out[m.group(1)] = (int(m.group(2), 16), m.group(3), "CONTENTS" in m.group(4))
    return out


def leggi_contenuti(testo):
    """`objdump -s` -> {sezione: bytes}."""
    out, sez = {}, None
    for riga in testo.splitlines():
        m = re.match(r"Contents of section (.+):$", riga)
        if m:
            sez = out.setdefault(m.group(1), bytearray())
            continue
        m = re.match(r" [0-9a-f]+ (.{35})", riga)      # quattro gruppi di 8 cifre, poi la colonna ASCII
        if m and sez is not None:
            sez += bytes.fromhex(m.group(1).replace(" ", ""))
    return {n: bytes(c) for n, c in out.items()}


def leggi_rilocazioni(testo):
    """`objdump -r -w` -> {sezione: [(scostamento, tipo, a chi punta)]}."""
    out, sez = {}, None
    for riga in testo.splitlines():
        m = re.match(r"RELOCATION RECORDS FOR \[(.+)\]:$", riga)
        if m:
            sez = out.setdefault(m.group(1), [])
            continue
        p = riga.split(None, 2)
        if sez is not None and len(p) == 3 and re.fullmatch(r"[0-9a-f]{8}", p[0]):
            sez.append((int(p[0], 16), p[1], p[2].strip()))
    return out


def leggi_tabella_simboli(testo):
    """`objdump -t` -> [(sezione, scostamento, dimensione, nome)] di funzioni e dati; per le «common» (sezione *COM*) lo
    scostamento e' l'allineamento."""
    out = []
    for riga in testo.splitlines():
        m = re.match(r"([0-9a-f]{8}) (.{7}) (\S+)\t([0-9a-f]{8})\s+(?:\.hidden )?(\S+)$", riga)
        if m and m.group(3) != "*UND*" and m.group(2)[6] in "FO":
            primo, secondo = int(m.group(1), 16), int(m.group(4), 16)
            if m.group(3) == "*COM*":              # objdump scrive prima la dimensione, poi l'allineamento
                primo, secondo = secondo, primo
            out.append((m.group(3), primo, secondo, m.group(5)))
    return out


def leggi_disassemblato(testo):
    """`objdump -d -r -z -w` -> {(sezione, funzione): [righe]}."""
    out, sez, righe = {}, None, None
    for riga in testo.splitlines():
        m = re.match(r"Disassembly of section (.+):$", riga)
        if m:
            sez, righe = m.group(1), None
            continue
        m = re.match(r"[0-9a-f]{8} <(.+)>:$", riga)
        if m:
            righe = out.setdefault((sez, m.group(1)), [])
        elif righe is not None and riga.strip():
            righe.append(riga.strip())
    return out


def leggi_oggetto(f):
    """{sezioni: {nome: tutto cio' che conta}, simboli: {(sezione, nome): (byte, rilocazioni, righe, dimensione)}, byte: int}"""
    def objdump(*opzioni):
        return esegui([strumento("objdump"), *opzioni, f], env=dict(os.environ, LC_ALL="C")).decode("utf-8", "replace")
    intestazioni = leggi_sezioni_oggetto(objdump("-h", "-w"))
    contenuti, riloc = leggi_contenuti(objdump("-s")), leggi_rilocazioni(objdump("-r", "-w"))
    tabella, codice = leggi_tabella_simboli(objdump("-t")), leggi_disassemblato(objdump("-d", "-r", "-z", "-w"))
    if not intestazioni:
        raise ErroreEquiv("%s: nessuna sezione riconosciuta nell'uscita di objdump" % f)
    sezioni, simboli = {}, {}
    for n, (dim, allin, pieno) in intestazioni.items():
        dati = contenuti.get(n, b"")
        if len(dati) != (dim if pieno else 0):
            raise ErroreEquiv("%s: letti %d byte di %s, l'oggetto ne dichiara %d" % (f, len(dati), n, dim))
        if dim:                                    # una sezione vuota in piu' o in meno non e' una differenza
            sezioni[n] = (dim, allin, dati, riloc.get(n, []), [(k[1], v) for k, v in codice.items() if k[0] == n])
    for sez, off, dim, nome in tabella:
        if sez == "*COM*":                         # off e' l'allineamento
            sezioni["*COM* " + nome] = (dim, off, b"", [], [])
            simboli["*COM* " + nome, nome] = (b"", [], [], dim)
        elif sez in sezioni:
            dati, rel = sezioni[sez][2:4]
            simboli[sez, nome] = (dati[off:off + dim], [(o - off, t, v) for o, t, v in rel if off <= o < off + dim],
                                  codice.get((sez, nome), []), dim)
    return {"sezioni": sezioni, "simboli": simboli, "byte": sum(s[0] for s in sezioni.values())}


def oggetti_di(build, plat):
    """{nome: file} degli oggetti di una piattaforma; ErroreEquiv se la build non e' coerente con i sorgenti accanto."""
    indici = [m.group(1) for f in (build / plat).glob("appinfo.auto.c.*.o") for m in [re.search(r"\.c\.(\d+)\.o$", f.name)] if m]
    if len(indici) != 1:
        raise ErroreEquiv("%s: per %s attesi gli oggetti di una sola build (appinfo.auto.c.<N>.o), trovati %d: rifarla da zero"
                          % (build, plat, len(indici)))
    coda = ".c.%s.o" % indici[0]
    out = {}
    for radice in (build / "src", build / plat / "src"):
        for f in radice.rglob("*" + coda):
            nome = f.relative_to(radice).as_posix()[:-len(coda)].removeprefix("c/")
            if nome in out:
                raise ErroreEquiv("%s: due oggetti con lo stesso nome %s per %s" % (build, nome, plat))
            out[nome] = f
    if not out:
        raise ErroreEquiv("%s: nessun oggetto %s sotto src" % (build, "*" + coda))
    fonti = build.parent / "src/c"
    if fonti.is_dir():                             # waf non cancella l'oggetto di un sorgente tolto o rinominato
        attesi = {f.relative_to(fonti).as_posix()[:-2] for f in fonti.rglob("*.c")}
        dai_c = {n for n, f in out.items() if (build / "src/c") in f.parents}
        if attesi != dai_c:
            raise ErroreEquiv("%s, %s: oggetti e file .c non si corrispondono (%s): rifare la build da zero"
                              % (build, plat, ", ".join(sorted(attesi ^ dai_c))))
    return out


def sezioni_cambiate(oa, ob):
    """Nomi delle sezioni diverse, nuove o tolte (un oggetto assente e' None)."""
    a, b = (o["sezioni"] if o else {} for o in (oa, ob))
    return [n for n in list(a) + [n for n in b if n not in a] if a.get(n) != b.get(n)]


def scartato(cambiate, oggetto, nomi_elf):
    """True se nessuna delle sezioni cambiate di questo oggetto e' arrivata nell'ELF. Nel dubbio False."""
    if oggetto is None:
        return True
    for n in cambiate:
        if n not in oggetto["sezioni"]:
            continue
        nomi = [nome for sez, nome in oggetto["simboli"] if sez == n]
        if not nomi or any(x in nomi_elf for x in nomi):
            return False
    return True


def descrivi_oggetto(oa, ob):
    """Righe di testo: funzioni e dati cambiati fra due versioni di un oggetto."""
    sa, sb, cambiate = oa["simboli"], ob["simboli"], sezioni_cambiate(oa, ob)
    righe = ["solo in A: %s (%d B)" % (k[1], sa[k][3]) for k in sa if k not in sb]
    righe += ["solo in B: %s (%d B)" % (k[1], sb[k][3]) for k in sb if k not in sa]
    comuni = [k for k in sa if k in sb and sa[k] != sb[k]]
    righe += ["%s: %d -> %d B (%+d)" % (k[1], sa[k][3], sb[k][3], sb[k][3] - sa[k][3]) for k in comuni if sa[k][3] != sb[k][3]]
    for k in comuni:
        if sa[k][3] == sb[k][3]:
            n = len(byte_diversi(sa[k][0], sb[k][0]))
            righe.append("%s: %d byte diversi su %d" % (k[1], n, sa[k][3]) if n else
                         "%s: stessi byte, cambia a chi puntano (rilocazioni)" % k[1])
    spiegate = {k[0] for k in list(sa) + list(sb) if sa.get(k) != sb.get(k)}
    for n in cambiate:                             # stringhe e costanti senza nome
        if n not in spiegate:
            da, a = (o["sezioni"].get(n, (0,))[0] for o in (oa, ob))
            righe.append("sezione %s: %s" % (n, "%d -> %d B" % (da, a) if da != a else "%d B, contenuto o allineamento diverso" % a))
    if len(righe) > MAX_SIMBOLI:
        righe = righe[:MAX_SIMBOLI] + ["... e altre %d righe" % (len(righe) - MAX_SIMBOLI)]
    return righe


def nomi_nell_elf(elf):
    """I nomi dei simboli definiti nell'ELF finale."""
    righe = [r.split() for r in esegui([strumento("nm"), "--defined-only", elf]).decode().splitlines()]
    nomi = {p[2] for p in righe if len(p) == 3}
    if "main" not in nomi:
        raise ErroreEquiv("%s non ha la tabella dei simboli: non si puo' dire che cosa ha scartato il linker" % elf)
    return nomi


def cmd_oggetti(a, b, plats, attesi, nuovi, con_simboli, out):
    (ba, bb), avvisi = apri_coppia(a, b, plats, out), []
    problemi, inerti = [], []
    for p in plats:
        fa, fb = oggetti_di(ba, p), oggetti_di(bb, p)
        ea, eb = leggi_elf(ba / p / ELF), leggi_elf(bb / p / ELF)
        na, nb = nomi_nell_elf(ea["elf"]), nomi_nell_elf(eb["elf"])
        stesso = ea["contenuto"] == eb["contenuto"] and ea["bss"] == eb["bss"]
        stati, spiegato = {"DIVERSO": set(), "NUOVO": set(), "TOLTO": set()}, False
        for n in sorted(set(fa) | set(fb)):
            oa, ob = (leggi_oggetto(f[n]) if n in f else None for f in (fa, fb))
            cambiate = sezioni_cambiate(oa, ob)
            stato = "NUOVO" if oa is None else "TOLTO" if ob is None else "DIVERSO" if cambiate else "uguale"
            nota = ""
            if stato != "uguale":
                stati[stato].add(n)
                if not cambiate:
                    nota = "vuoto"
                elif stesso:
                    nota = "il binario non cambia"
                elif scartato(cambiate, oa, na) and scartato(cambiate, ob, nb):
                    nota = "scartato dal linker"
                else:
                    spiegato = True
                if stato == "DIVERSO" and nota:
                    inerti.append("%s %s" % (p, n))
            da, a_ = ("%7d" % o["byte"] if o else "      -" for o in (oa, ob))
            print(("  %-7s %-18s %-7s %s  %s B  %s" % (p, n, stato, da, a_, nota)).rstrip(), file=out)
            if stato == "DIVERSO" and con_simboli:
                for r in descrivi_oggetto(oa, ob):
                    print("      " + r, file=out)
        print("  %-7s binario finale: %s" % (p, "IDENTICO" if stesso else "DIVERSO"), file=out)
        for che, trovati, dichiarati in (("DIVERSO", stati["DIVERSO"], attesi), ("NUOVO", stati["NUOVO"], nuovi)):
            problemi += ["%s %s %s non dichiarato" % (p, n, che) for n in sorted(trovati - set(dichiarati))]
            problemi += ["%s %s dichiarato %s ma non lo e'" % (p, n, che) for n in sorted(set(dichiarati) - trovati)]
        problemi += ["%s %s TOLTO" % (p, n) for n in sorted(stati["TOLTO"])]
        if not stesso and not spiegato:
            problemi.append("%s: il binario e' diverso e nessun oggetto lo spiega" % p)
        for x in (ba, bb):
            if (x / p / "pebble-worker.elf").is_file():
                avvisi.append("ATTENZIONE: %s/%s ha anche un pebble-worker.elf, non confrontato" % (x, p))
    for r in avvisi:
        print(r, file=out)
    if inerti:
        print("DIVERSI che non cambiano il binario: %s" % ", ".join(inerti), file=out)
    if problemi:
        print("ESITO: DIVERSI (%s)" % "; ".join(problemi), file=out)
        return EXIT_DIVERSO
    che = ["%s: %s" % (nome, ", ".join(sorted(x))) for nome, x in (("diversi", attesi), ("nuovi", nuovi)) if x]
    print("ESITO: %s su %s" % ("COME DICHIARATO (%s; tutti gli altri uguali)" % "; ".join(che) if che else "OGGETTI UGUALI",
                              ", ".join(plats)), file=out)
    return EXIT_OK


# ------------------------------------------------------------------ neutra

def app_log_neutro(testo_pebble_h, dove="pebble.h"):
    """Le righe da aggiungere dopo #include <pebble.h>: la APP_LOG dell'SDK con 0 al posto di __LINE__."""
    righe = testo_pebble_h.splitlines()
    inizi = [i for i, r in enumerate(righe) if re.match(r"[ \t]*#[ \t]*define[ \t]+APP_LOG\(", r)]
    if len(inizi) != 1:
        raise ErroreEquiv("%s: attesa una sola #define APP_LOG(...), trovate %d" % (dove, len(inizi)))
    i = inizi[0]
    pezzi = [righe[i]]
    while pezzi[-1].rstrip().endswith("\\"):
        i += 1
        pezzi.append(righe[i])
    corpo = " ".join(p.rstrip().removesuffix("\\").strip() for p in pezzi)
    neutro, n = re.subn(r"\b__LINE__\b", "0", corpo)
    if n != 1:
        raise ErroreEquiv("%s: attesa una __LINE__ dentro APP_LOG, trovate %d: %s" % (dove, n, corpo))
    return ["#undef APP_LOG", neutro + "  /* elf_equiv.py: era __LINE__ */"]


def neutralizza(testo, aggiunta, dove):
    """(testo con l'aggiunta dopo ogni #include di pebble.h, quanti include)."""
    out, n = [], 0
    for num, riga in enumerate(testo.split("\n"), 1):
        out.append(riga)
        if RE_APP_LOG.match(riga):
            raise ErroreEquiv("%s:%d ridefinisce APP_LOG: caso non previsto" % (dove, num))
        m = RE_INCLUDE.match(riga.rstrip("\r"))
        if not m:
            continue
        resto = re.sub(r"/\*.*?\*/", "", m.group(1)).split("//")[0]
        if resto.rstrip().endswith("\\") or "/*" in resto:
            raise ErroreEquiv("%s:%d: dopo l'include di pebble.h il commento o la riga continuano" % (dove, num))
        out.extend(aggiunta)
        n += 1
    return "\n".join(out), n


def fuori_dal_repo(cartella, che):
    c = Path(cartella).expanduser().resolve()
    if c == REPO or REPO in c.parents:
        raise ErroreEquiv("%s dentro il repo (%s): serve una cartella fuori" % (che, c))
    return c


def dichiarate(app):
    """targetPlatforms di package.json."""
    f = Path(app) / "package.json"
    try:
        plats = json.loads(f.read_text(encoding="utf-8"))["pebble"]["targetPlatforms"]
        if not plats or not all(isinstance(p, str) for p in plats):
            raise ValueError("targetPlatforms vuota o non valida")
    except (OSError, ValueError, KeyError, TypeError) as e:
        raise ErroreEquiv("%s non leggibile (%s: %s)" % (f, type(e).__name__, e))
    return plats


def sorgenti_c(app):
    return sorted(f for f in (Path(app) / "src/c").rglob("*") if f.is_file() and f.suffix in (".c", ".h"))


def fa_neutra(sorgente, dest, include_sdk=None):
    """Copia l'app e la neutralizza; ritorna gli avvisi. include_sdk: funzione piattaforma -> pebble.h (selftest)."""
    sorgente = Path(sorgente).expanduser().resolve()
    dest = fuori_dal_repo(dest, "la copia")
    if not (sorgente / "src/c").is_dir():
        raise ErroreEquiv("%s non e' un'app (manca src/c)" % sorgente)
    if dest == sorgente or sorgente in dest.parents:
        raise ErroreEquiv("la copia %s sta dentro l'originale" % dest)
    if dest.exists() and (not dest.is_dir() or any(dest.iterdir())):
        raise ErroreEquiv("%s esiste gia': serve una cartella nuova" % dest)
    include_sdk = include_sdk or (lambda p: SDK / "sdk-core/pebble" / p / "include/pebble.h")
    aggiunta = None
    for p in dichiarate(sorgente):
        f = include_sdk(p)
        try:
            righe = app_log_neutro(f.read_text(encoding="utf-8"), str(f))
        except OSError as e:
            raise ErroreEquiv("non leggo il pebble.h di %s (%s)" % (p, e))
        if aggiunta not in (None, righe):
            raise ErroreEquiv("l'SDK definisce APP_LOG in modo diverso da una piattaforma all'altra")
        aggiunta = righe
    dest.mkdir(parents=True, exist_ok=True)
    esegui(["rsync", "-a"] + [x for e in ESCLUSIONI for x in ("--exclude", e)] + ["%s/" % sorgente, "%s/" % dest])
    avvisi, tot = [], 0
    for f in sorgenti_c(dest):
        nome = str(f.relative_to(dest))
        with open(f, encoding="utf-8", errors="surrogateescape", newline="") as h:
            testo = h.read()
        nuovo, n = neutralizza(testo, aggiunta, nome)
        for num, riga in enumerate(testo.split("\n"), 1):
            if RE_INSTABILE.search(riga):
                avvisi.append("ATTENZIONE: %s:%d usa %s fuori da APP_LOG: li' la riga (o l'ora) resta nel codice"
                              % (nome, num, RE_INSTABILE.search(riga).group(0)))
        if n:
            tot += n
            with open(f, "w", encoding="utf-8", errors="surrogateescape", newline="") as h:
                h.write(nuovo)
    if not tot:
        raise ErroreEquiv("%s: nessun #include di pebble.h in src/c, niente da neutralizzare" % sorgente)
    return avvisi, tot


def cmd_neutra(sorgente, dest, out):
    avvisi, n = fa_neutra(sorgente, dest)
    print("%s: copia neutra, APP_LOG senza numero di riga dopo %d include di pebble.h" % (Path(dest).expanduser().resolve(), n), file=out)
    print("  solo per confrontare: non installarla e non pubblicarla; per ripulirla `rm -rf build`, mai `pebble clean`", file=out)
    for a in avvisi:
        print(a, file=out)
    return EXIT_OK


# ------------------------------------------------------------------ equivalenza

def compila(app, log):
    """`pebble build` in app con l'ambiente ripulito; toglie sempre i .lock-waf* (contengono l'ambiente della shell)."""
    pebble = shutil.which("pebble") or str(Path("~/.local/bin/pebble").expanduser())
    env = {k: v for k, v in os.environ.items() if k not in ENV_VIA}
    try:
        with open(log, "wb") as f:
            r = subprocess.run([pebble, "build"], cwd=app, env=env, stdin=subprocess.DEVNULL, stdout=f,
                               stderr=subprocess.STDOUT, timeout=900)
    except (OSError, subprocess.TimeoutExpired) as e:
        raise ErroreEquiv("pebble build in %s: %s" % (app, e))
    finally:
        for f in Path(app).rglob(".lock-waf*"):
            f.unlink(missing_ok=True)
    if r.returncode:
        coda = Path(log).read_text(encoding="utf-8", errors="replace").splitlines()[-20:]
        raise ErroreEquiv("pebble build fallita (uscita %d) in %s; fine di %s:\n%s" % (r.returncode, app, log, "\n".join(coda)))


def prepara_albero(albero, dove):
    """Cartella, oppure git:<ref> estratto in `dove` -> (percorso, descrizione)."""
    if not albero.startswith("git:"):
        p = Path(albero).expanduser().resolve()
        if not p.is_dir():
            raise ErroreEquiv("%s non e' una cartella (per un commit: git:<ref>)" % p)
        return p, str(p)
    ref = albero[4:]
    if not ref or ref.startswith("-"):
        raise ErroreEquiv("git:<ref> senza un riferimento valido: %r" % albero)
    try:
        commit = esegui(["git", "-C", REPO, "rev-parse", "--verify", "--quiet", ref + "^{commit}"]).decode().strip()
    except ErroreEquiv:
        raise ErroreEquiv("%s: nessun commit con questo nome in %s" % (albero, REPO))
    tar = esegui(["git", "-C", REPO, "archive", "--format=tar", commit, APP_REL])
    dove.mkdir(parents=True)
    with tarfile.open(fileobj=io.BytesIO(tar)) as t:
        t.extractall(dove, filter="data")
    return dove / APP_REL, "%s di %s (%s)" % (APP_REL, commit[:7], albero)


def differenze_c(a, b):
    """Nomi dei file di src/c nuovi, tolti o cambiati da A a B."""
    fa, fb = ({str(f.relative_to(r)): f.read_bytes() for f in sorgenti_c(r)} for r in (a, b))
    return (["+" + n for n in sorted(set(fb) - set(fa))] + ["-" + n for n in sorted(set(fa) - set(fb))]
            + [n for n in sorted(set(fa) & set(fb)) if fa[n] != fb[n]])


def cmd_equivalenza(a, b, lavoro, plats, out, costruisci=compila, include_sdk=None):
    lavoro = fuori_dal_repo(lavoro, "--lavoro")
    for x in (a, b):                          # rsync copierebbe la copia dentro se stessa
        if not x.startswith("git:"):
            p = Path(x).expanduser().resolve()
            if lavoro == p or p in lavoro.parents:
                raise ErroreEquiv("--lavoro %s sta dentro l'albero %s" % (lavoro, p))
    lavoro.mkdir(parents=True, exist_ok=True)
    giro = Path(tempfile.mkdtemp(prefix="equiv-", dir=lavoro))
    alberi, copie, avvisi = [], [], []
    for nome, x in (("A", a), ("B", b)):
        radice, che = prepara_albero(x, giro / ("git-" + nome))
        mancano = [p for p in plats if p not in dichiarate(radice)]
        if mancano:
            raise ErroreEquiv("%s non ha %s fra le targetPlatforms" % (che, ", ".join(mancano)))
        copia = giro / nome
        av, _n = fa_neutra(radice, copia, include_sdk)
        avvisi += [r.replace("ATTENZIONE: ", "ATTENZIONE: %s, " % nome, 1) for r in av]
        alberi.append(radice)
        copie.append(copia)
        print("%s = %s" % (nome, che), file=out)
    diff = differenze_c(*alberi)
    print("src/c, da A a B: %s" % (", ".join(diff) if diff else "NESSUNA differenza: il confronto qui sotto non dice nulla di nuovo"), file=out)
    for nome, copia in zip("AB", copie):
        costruisci(copia, giro / ("build-%s.log" % nome))
    print("copie neutre (APP_LOG senza __LINE__), compilate in %s" % giro, file=out)
    diverse = confronta_build(copie[0], copie[1], plats, True, out)
    for r in avvisi:
        print(r, file=out)
    if diverse:
        print("ESITO: NON EQUIVALENTI (%s)" % ", ".join(diverse), file=out)
        return EXIT_DIVERSO
    print("ESITO: EQUIVALENTI su %s (a meno dei numeri di riga dei log)" % ", ".join(plats), file=out)
    return EXIT_OK


# ------------------------------------------------------------------ riga di comando

def parse_plats(testo):
    nomi = [n.strip() for n in testo.split(",")]
    if not all(re.fullmatch(r"[a-z][a-z0-9]*", n) for n in nomi) or len(set(nomi)) != len(nomi):
        raise ErroreEquiv("--piattaforme: nomi minuscoli separati da virgola, senza doppioni (emery,flint): %r" % testo)
    return nomi


def parse_oggetti(testo, opzione):
    nomi = [n.strip() for n in testo.split(",")]
    if not all(re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_./-]*", n) and not n.endswith((".c", ".o")) for n in nomi) or len(set(nomi)) != len(nomi):
        raise ErroreEquiv("%s: nomi di oggetto senza .c, separati da virgola, senza doppioni (storage,round_geom): %r" % (opzione, testo))
    return nomi


def build_parser():
    p = argparse.ArgumentParser(prog="elf_equiv.py", description="Confronta il codice macchina di due build di un'app Pebble.")
    p.add_argument("--selftest", action="store_true", help="autotest (senza la toolchain salta le prove che compilano)")
    sub = p.add_subparsers(dest="comando", metavar="{sezioni,confronta,oggetti,neutra,equivalenza}")
    s = sub.add_parser("sezioni", help="dimensioni e SHA-256 delle sezioni di una build")
    s.add_argument("build")
    s.add_argument("--json", metavar="FILE", help="scrive gli stessi dati in JSON")
    s = sub.add_parser("confronta", help="identita' stretta di due build gia' fatte")
    s.add_argument("a", metavar="BUILD_A")
    s.add_argument("b", metavar="BUILD_B")
    s.add_argument("--piattaforme", default=PLATS_DEFAULT, metavar="LISTA")
    s.add_argument("--simboli", action="store_true", help="dice in quali funzioni cadono le differenze")
    s = sub.add_parser("oggetti", help="quali file oggetto cambiano fra due build gia' fatte")
    s.add_argument("a", metavar="BUILD_A")
    s.add_argument("b", metavar="BUILD_B")
    s.add_argument("--piattaforme", default=PLATS_DEFAULT, metavar="LISTA")
    s.add_argument("--attesi", metavar="LISTA", help="gli oggetti che devono essere DIVERSI, e nessun altro")
    s.add_argument("--nuovi", metavar="LISTA", help="gli oggetti che devono esserci solo in B, e nessun altro")
    s.add_argument("--simboli", action="store_true", help="per i DIVERSI, le funzioni e i dati che cambiano")
    s = sub.add_parser("neutra", help="copia di un'app con i numeri di riga dei log neutralizzati")
    s.add_argument("app")
    s.add_argument("destinazione")
    s = sub.add_parser("equivalenza", help="compila due copie neutre e le confronta")
    s.add_argument("a", metavar="ALBERO_A", help="cartella dell'app oppure git:<ref>")
    s.add_argument("b", metavar="ALBERO_B")
    s.add_argument("--lavoro", required=True, metavar="CARTELLA", help="fuori dal repo; ogni corsa usa una sottocartella nuova")
    s.add_argument("--piattaforme", default=PLATS_DEFAULT, metavar="LISTA")
    return p


def main(argv=None, out=None):
    out = out or sys.stdout
    parser = build_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as e:
        return EXIT_ERRORE if e.code else EXIT_OK
    if args.selftest:
        return selftest(out)
    try:
        if args.comando == "sezioni":
            return cmd_sezioni(args.build, args.json, out)
        if args.comando == "confronta":
            return cmd_confronta(args.a, args.b, parse_plats(args.piattaforme), args.simboli, out)
        if args.comando == "oggetti":
            attesi, nuovi = ([] if x is None else parse_oggetti(x, o) for x, o in ((args.attesi, "--attesi"), (args.nuovi, "--nuovi")))
            return cmd_oggetti(args.a, args.b, parse_plats(args.piattaforme), attesi, nuovi, args.simboli, out)
        if args.comando == "neutra":
            return cmd_neutra(args.app, args.destinazione, out)
        if args.comando == "equivalenza":
            return cmd_equivalenza(args.a, args.b, args.lavoro, parse_plats(args.piattaforme), out)
    except ErroreEquiv as e:
        out.flush()
        print("elf_equiv.py: ERRORE: %s" % e, file=sys.stderr)
        return EXIT_ERRORE
    parser.print_usage(sys.stderr)
    return EXIT_ERRORE


# ------------------------------------------------------------------ selftest

FINTO_PEBBLE_H = """#pragma once
void app_log(unsigned char log_level, const char *src_filename, int src_line_number, const char *fmt, ...);
#define APP_LOG(level, fmt, args...) app_log(level, __FILE_NAME__, __LINE__, fmt, ##args)
"""
FINTO_C = """/* app finta del selftest */
#include <pebble.h>
#include "b.h"
static volatile unsigned char s_buf[16];
static volatile int s_conta, s_riga;
__attribute__((noipa)) void app_log(unsigned char l, const char *f, int n, const char *fmt, ...) { s_riga = n + l + f[0] + fmt[0]; }
int g_tab[2] = { 3, 4 };
__attribute__((noinline)) static int prv_calcola(int x) { return x * 7 + g_tab[x & 1]; }
__attribute__((noinline)) static void prv_registra(int x) {
  APP_LOG(1, "x=%d", x);
  LOGB("y");
  s_buf[x & 3] = 1;
}
int main(void) { s_conta = prv_calcola(s_conta); prv_registra(s_conta); return 0; }
"""
FINTO_H = "#pragma once\n#include <pebble.h>   /* macro come gal_log.h */\n#define LOGB(fmt, ...) APP_LOG(2, fmt, ##__VA_ARGS__)\n"


def selftest(out=None):
    out = out or sys.stdout
    ok = fail = 0

    def t(nome, cond):
        nonlocal ok, fail
        if cond:
            ok += 1
        else:
            fail += 1
            print("FALLITO: %s" % nome, file=out)

    def errore(f, *a, **k):
        """testo dell'ErroreEquiv, '' se non arriva"""
        try:
            f(*a, **k)
        except ErroreEquiv as e:
            return str(e)
        return ""

    def corri(*argv):
        buf, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stderr(err):
            rc = main([str(x) for x in argv], out=buf)
        return rc, buf.getvalue() + err.getvalue()

    # lettura delle uscite di size e nm
    sez = tabella_sezioni("a.elf  :\nsection  size  addr\n.header  132  0\n.text  29524  168\n.bss  1604  29908\nTotal  206765\n")
    t("size -A: sezioni con dimensione e indirizzo", sez == {".header": (132, 0), ".text": (29524, 168), ".bss": (1604, 29908)})
    t("size: colonna dec", footprint("   text\t   data\t    bss\t    dec\t    hex\tfilename\n  29692\t    216\t   1604\t  31512\t   7b18\tx.elf\n") == 31512)
    t("size: uscita sconosciuta = errore", "non riconosciuta" in errore(footprint, "boh"))
    sim = leggi_simboli("00000010 00000004 t prv_init\n00000004 00000008 T main\n00000020 00000004 t prv_init\n         U app_log\n")
    t("nm: ordinati per indirizzo, senza gli indefiniti", [s[2] for s in sim] == ["main", "prv_init", "prv_init"])
    finto = {"indirizzo": {".text": 4}, "contenuto": {".text": bytes(range(32))}}
    d = simboli_di(finto, ".text", sim + [(0x7000, 4, "altrove"), (0, 8, "prima")])
    t("simboli: nome ripetuto con #2, fuori sezione scartati",
      list(d) == ["main", "prv_init", "prv_init#2"] and d["prv_init#2"] == (0x1c, bytes(range(0x1c, 0x20))))
    # confronto di byte
    t("descrivi_diff: conteggio, offset, indirizzo",
      descrivi_diff(b"abcd", b"aXcY", 0xa8) == "2 byte diversi su 4 in comune; primi scostamenti: 0x1 0x3 (nell'ELF: + 0xa8)")
    x = descrivi_diff(b"a" * 20, b"b" * 22, 0)
    t("descrivi_diff: lunghezza diversa e taglio dei primi", "lunghezza +2" in x and x.count("0x") == MAX_OFFSET + 1 and " ..." in x)
    t("descrivi_diff: solo una coda in piu'", descrivi_diff(b"ab", b"abc", 0).startswith("0 byte diversi su 2 in comune, lunghezza +1"))
    sa = {"f": (0, b"1234"), "g": (4, b"56"), "vecchia": (6, b"7")}
    sb = {"f": (0, b"1235"), "g": (4, b"567"), "nuova": (7, b"8")}
    r = confronta_simboli(sa, sb, b"1234567", b"123556788")
    t("simboli: tolta, nuova, lunghezza, contenuto, in quest'ordine",
      r == ["solo in A: vecchia (1 B)", "solo in B: nuova (1 B)", "g: 2 -> 3 B", "f: 1 byte diversi su 4"])
    r = confronta_simboli({"f": (0, b"12")}, {"f": (0, b"12")}, b"12ab", b"12ac")
    t("simboli: byte fuori dai simboli", r == ["fuori dai simboli (stringhe, allineamento): 1 byte, da 0x3"])
    tanti = {"f%02d" % i: (i, b"a") for i in range(40)}
    r = confronta_simboli(tanti, {}, b"a", b"")
    t("simboli: elenco tagliato con il conto", len(r) == MAX_SIMBOLI + 1 and r[-1] == "... e altre 15 righe")
    # lettura di objdump sugli oggetti
    x = leggi_sezioni_oggetto("Idx Name Size\n  3 .text.f  00000024  00000000  00000000  00000034  2**2  CONTENTS, ALLOC, CODE\n"
                              "  4 .bss.s_b  00000010  00000000  00000000  00000058  2**0  ALLOC\n"
                              "  8 .debug_info  00000364  00000000  00000000  000001a0  2**0  CONTENTS, READONLY\n")
    t("objdump -h: senza debug", x == {".text.f": (36, "2**2", True), ".bss.s_b": (16, "2**0", False)})
    x = leggi_contenuti("Contents of section .rodata.x:\n 0000 61626364 65666768 696a6b6c 6d6e6f70  abcdefghijklmnop\n 0010 7100"
                        + " " * 33 + "q.              \n")
    t("objdump -s: la colonna ASCII non entra", x == {".rodata.x": b"abcdefghijklmnopq\0"})
    x = leggi_rilocazioni("RELOCATION RECORDS FOR [.data.t]:\nOFFSET   TYPE              VALUE\n00000004 R_ARM_ABS32       g\n")
    t("objdump -r", x == {".data.t": [(4, "R_ARM_ABS32", "g")]})
    x = leggi_tabella_simboli("00000000 l     F .text.f\t00000024 f\n00000010       O *COM*\t00000004 g_c\n"
                              "00000000         *UND*\t00000000 app_log\n00000000 l    d  .text\t00000000 .text\n")
    t("objdump -t: funzioni, dati e common", x == [(".text.f", 0, 36, "f"), ("*COM*", 4, 16, "g_c")])
    x = leggi_disassemblato("Disassembly of section .text.f:\n\n00000000 <f>:\n   0:\tbl 0 <g>\t0: R_ARM_THM_CALL\tg\n   4:\tbx lr\n")
    t("objdump -d", list(x) == [(".text.f", "f")] and len(x[".text.f", "f"]) == 2)
    x = {"sezioni": {".text.f": 1, ".rodata.str": 1}, "simboli": {(".text.f", "f"): 1}}
    t("scartato: solo se ogni parte cambiata ha un nome e nessuno e' nell'ELF",
      [scartato([".text.f"], x, {"g"}), scartato([".text.f"], x, {"f"}), scartato([".rodata.str"], x, {"g"}), scartato(["y"], None, set())]
      == [True, False, False, True])
    # APP_LOG neutra
    neutre = app_log_neutro(FINTO_PEBBLE_H)
    t("APP_LOG: __LINE__ diventa 0, il resto no", neutre[0] == "#undef APP_LOG" and
      neutre[1].startswith("#define APP_LOG(level, fmt, args...) app_log(level, __FILE_NAME__, 0, fmt, ##args)"))
    t("APP_LOG su due righe", " 0, " in app_log_neutro("#define APP_LOG(l, f) \\\n  app_log(l, __LINE__, f)\n")[1])
    t("APP_LOG assente, doppia o senza __LINE__ = errore",
      all(errore(app_log_neutro, x) for x in ("", FINTO_PEBBLE_H * 2, "#define APP_LOG(l) app_log(l)\n")))
    agg = ["#undef APP_LOG", "#define APP_LOG(x) 0"]
    for riga in ("#include <pebble.h>", '  #  include "pebble.h"', "#include <pebble.h>  // nota", "#include <pebble.h> /* a */", "#include <pebble.h>\r"):
        t("neutralizza: %r" % riga, neutralizza("a\n%s\nb\n" % riga, agg, "x.c") == ("a\n%s\n%s\nb\n" % (riga, "\n".join(agg)), 1))
    t("neutralizza: due include nello stesso file", neutralizza("#include <pebble.h>\n" * 2, ["X"], "x.c") == ("#include <pebble.h>\nX\n" * 2, 2))
    t("neutralizza: altri include e commenti intatti",
      neutralizza("#include <pebble_worker.h>\n * #include <pebble.h>\n", agg, "x.c") == ("#include <pebble_worker.h>\n * #include <pebble.h>\n", 0))
    t("neutralizza: commento che continua = errore", "x.c:1" in errore(neutralizza, "#include <pebble.h> /* a\n b */\n", agg, "x.c"))
    t("neutralizza: APP_LOG ridefinita nei sorgenti = errore", "x.c:2" in errore(neutralizza, "\n#undef APP_LOG\n", agg, "x.c"))
    # argomenti
    t("--piattaforme", parse_plats("emery, flint") == ["emery", "flint"] and all(errore(parse_plats, x) for x in ("", "emery,", "Emery", "emery,emery")))
    t("--attesi e --nuovi", parse_oggetti("storage, ui_time", "--attesi") == ["storage", "ui_time"]
      and all(errore(parse_oggetti, x, "--attesi") for x in ("", "a,", "a,a", "storage.c")))
    t("ordine delle piattaforme", ordina(["gabbro", "flint", "emery"]) == ["emery", "flint", "gabbro"])
    t("rc 2: senza comando, comando ignoto, --lavoro mancante", [corri()[0], corri("boh")[0], corri("equivalenza", "a", "b")[0]] == [2, 2, 2])
    t("rc 2: lavoro e copia dentro il repo", corri("equivalenza", "git:HEAD", "x", "--lavoro", REPO / "build_x")[0] == 2
      and corri("neutra", REPO / APP_REL, REPO / "tools/x")[0] == 2 and not (REPO / "build_x").exists())

    with tempfile.TemporaryDirectory(prefix="elf_equiv-selftest-") as tmp:
        tmp = Path(tmp)
        (tmp / "sdk").mkdir()
        (tmp / "sdk/pebble.h").write_text(FINTO_PEBBLE_H)

        def include_sdk(_p):
            return tmp / "sdk/pebble.h"

        def albero(nome, c=FINTO_C, h=FINTO_H, plats=("emery", "flint")):
            a = tmp / nome
            (a / "src/c").mkdir(parents=True)
            (a / "src/c/a.c").write_text(c)
            (a / "src/c/b.h").write_text(h)
            (a / "package.json").write_text(json.dumps({"pebble": {"targetPlatforms": list(plats)}}))
            for x in ("build/emery/x", ".lock-waf_linux_build", "vecchio.pbw", "run.log", "src/c/tieni.log"):
                (a / x).parent.mkdir(parents=True, exist_ok=True)
                (a / x).write_text("x")
            return a

        base = albero("base")
        av, n = fa_neutra(base, tmp / "copia", include_sdk)
        fatti = sorted(str(f.relative_to(tmp / "copia")) for f in (tmp / "copia").rglob("*") if f.is_file())
        t("neutra: copia con le esclusioni canoniche", fatti == ["package.json", "src/c/a.c", "src/c/b.h", "src/c/tieni.log"])
        t("neutra: due include, nessun avviso, originale intatto", (av, n) == ([], 2) and (base / "src/c/a.c").read_text() == FINTO_C)
        t("neutra: righe aggiunte", (tmp / "copia/src/c/a.c").read_text().count("__FILE_NAME__, 0, fmt") == 1)
        t("neutra: destinazione non vuota = errore", "esiste gia'" in errore(fa_neutra, base, tmp / "copia", include_sdk))
        t("neutra: destinazione dentro l'originale = errore", "dentro l'originale" in errore(fa_neutra, base, base / "z", include_sdk))
        av, _n = fa_neutra(albero("riga", FINTO_C + "int g_r = __LINE__;\n"), tmp / "copia_riga", include_sdk)
        t("neutra: __LINE__ fuori da APP_LOG = avviso", len(av) == 1 and "src/c/a.c:%d usa __LINE__" % (FINTO_C.count("\n") + 1) in av[0])
        t("neutra: nessun pebble.h = errore", "niente da neutralizzare" in errore(fa_neutra, albero("puro", "int main;\n", ""), tmp / "z1", include_sdk))
        t("rc 2: build senza ELF", corri("sezioni", base)[0] == 2)
        t("--lavoro dentro un albero = errore", "sta dentro l'albero" in errore(
            cmd_equivalenza, str(base), "git:HEAD", base / "w", ["emery"], io.StringIO(), None, include_sdk))
        t("piattaforma non dichiarata = errore", "targetPlatforms" in errore(
            cmd_equivalenza, str(base), str(base), tmp / "w0", ["gabbro"], io.StringIO(), None, include_sdk))

        if not (TOOLCHAIN / "arm-none-eabi-gcc").is_file():
            print("elf_equiv selftest: toolchain dell'SDK assente, prove con il compilatore saltate", file=out)
        else:
            def costruisci(app, _log=None):
                """al posto di pebble build: stesse opzioni che contano dell'SDK, -Werror compresa"""
                for p in dichiarate(app):
                    (app / "build" / p).mkdir(parents=True, exist_ok=True)
                    esegui([strumento("gcc"), "-std=c99", "-mcpu=cortex-m3", "-mthumb", "-ffunction-sections", "-fdata-sections",
                            "-g", "-fPIE", "-Os", "-Wall", "-Wextra", "-Werror", "-nostartfiles", "-nostdlib", "-Wl,-e,main",
                            "-Wl,--gc-sections", "-DPBL_" + p.upper(), "-I", tmp / "sdk", "-o", app / "build" / p / ELF]
                           + sorted((app / "src/c").glob("*.c")))

            def prova(nome, c, h=FINTO_H):
                """(rc stretto, testo, rc neutro, testo) di base contro una variante"""
                a = albero(nome, c, h)
                shutil.rmtree(a / "build")
                costruisci(a)
                rc1, testo1 = corri("confronta", base / "build", a / "build", "--simboli")
                buf = io.StringIO()
                rc2 = cmd_equivalenza(str(base), str(a), tmp / ("w_" + nome), ["emery", "flint"], buf, costruisci, include_sdk)
                return rc1, testo1, rc2, buf.getvalue()

            shutil.rmtree(base / "build")
            costruisci(base)
            rc, testo = corri("sezioni", base / "build", "--json", tmp / "s.json")
            js = json.loads((tmp / "s.json").read_text())
            em = js["piattaforme"]["emery"]
            t("sezioni: rc 0, due piattaforme, SHA nel testo", rc == 0 and list(js["piattaforme"]) == ["emery", "flint"] and em["text"]["sha256"] in testo)
            t("sezioni: .data e .bss dell'app finta", em["data"]["byte"] == 8 and em["bss"]["byte"] >= 20)
            rc1, x1, rc2, x2 = prova("uguale", FINTO_C)
            t("stesso codice in un'altra cartella: identico e equivalente", (rc1, rc2) == (0, 0) and "ESITO: IDENTICI su emery, flint" in x1)
            t("equivalenza: sorgenti uguali dichiarati", "NESSUNA differenza" in x2)
            rc1, x1, rc2, x2 = prova("riga_in_piu", FINTO_C.replace("  APP_LOG", "\n  APP_LOG"))
            t("riga vuota sopra APP_LOG: DIVERSO ma EQUIVALENTE", (rc1, rc2) == (1, 0) and "ESITO: EQUIVALENTI" in x2)
            t("riga vuota: solo prv_registra, e il file nell'elenco", "prv_registra: " in x1 and "prv_calcola: " not in x1 and "da A a B: src/c/a.c\n" in x2)
            t("riga vuota: due byte (le due chiamate)", "emery .text: 2 byte diversi" in x1)
            rc1, x1, rc2, x2 = prova("riga_header", FINTO_C.replace('  LOGB("y");', '\n\n  LOGB("y");'), "\n" + FINTO_H)
            t("riga sopra una macro che passa da APP_LOG: DIVERSO ma EQUIVALENTE", (rc1, rc2) == (1, 0))
            rc1, x1, rc2, x2 = prova("costante", FINTO_C.replace("x * 7", "x * 11"))
            t("costante cambiata: DIVERSO in tutti e due", (rc1, rc2) == (1, 1) and "prv_calcola" in x1 and "prv_calcola" in x2)
            rc1, x1, rc2, x2 = prova("dato", FINTO_C.replace("{ 3, 4 }", "{ 3, 5 }"))
            t("dato cambiato: .data diversa, .text no", (rc1, rc2) == (1, 1) and "ESITO: DIVERSI (emery .data, flint .data)" in x1 and "g_tab: 1 byte" in x1)
            rc1, x1, rc2, x2 = prova("bss", FINTO_C.replace("s_buf[16]", "s_buf[64]"))
            t("array piu' lungo: .text uguale, DIVERSO per .bss", (rc1, rc2) == (1, 1) and "emery .bss" in x1 and "emery .text" not in x1.split("ESITO")[1])
            rc1, x1, rc2, x2 = prova("rotonda", FINTO_C + "#if defined(PBL_ROUND)\nint g_tondo(void) { return 1; }\n#endif\n")
            t("codice sotto PBL_ROUND in fondo: IDENTICO", (rc1, rc2) == (0, 0))
            una = albero("solo_flint", FINTO_C.replace("return 0; }", "\n#ifdef PBL_FLINT\n  s_conta++;\n#endif\n  return 0; }"))
            shutil.rmtree(una / "build")
            costruisci(una)
            rc, x1 = corri("confronta", base, una, "--simboli")
            t("cambia una piattaforma sola: rc 1, l'altra resta fuori dal verdetto",
              rc == 1 and "ESITO: DIVERSI (flint .text)" in x1.replace(", flint .got", "") and corri("confronta", base, una, "--piattaforme", "emery")[0] == 0)
            t("rc 2: stessa cartella, piattaforma senza ELF, cartella assente",
              [corri("confronta", *a)[0] for a in ((base, base / "build"), (base, una, "--piattaforme", "gabbro"), (base, tmp / "no"))] == [2, 2, 2])
            # eta' della build
            f, elf_e = una / "src/c/a.c", una / "build/emery" / ELF
            adesso = elf_e.stat().st_mtime
            os.utime(f, (adesso + 50, adesso + 50))
            rc, x1 = corri("confronta", base, una, "--piattaforme", "emery")
            t("rc 2: sorgente piu' nuovo dell'ELF, mai un verdetto", rc == 2 and "piu' vecchio di src/c/a.c" in x1 and "ESITO" not in x1)
            t("sezioni: la stessa regola", corri("sezioni", una)[0] == 2)
            os.utime(f, (adesso - 50, adesso - 50))
            os.utime(una / "package.json", (adesso + 50, adesso + 50))
            t("rc 2: package.json piu' nuovo dell'ELF", corri("confronta", base, una, "--piattaforme", "emery")[0] == 2)

            # oggetti: stessa forma delle cartelle di waf
            pezzo = ("extern int g_c[]; int g_c[4];\nstatic int prv_uno(void) { return 1; }\nstatic int prv_due(void) { return 2; }\n"
                     "int (*g_fun[2])(void) = { prv_uno, prv_due };\n"
                     "__attribute__((noinline)) int pezzo(int x) { return g_fun[x & 1]() + g_c[x & 3]; }\n")
            principale = "extern int pezzo(int x);\nint main(void) { return pezzo(3); }\n"

            def waf(nome, indice=25, **file):
                """app finta con un .c per argomento, compilata in oggetti e collegata per due piattaforme"""
                a = tmp / nome
                (a / "src/c").mkdir(parents=True)
                for n, c in dict({"main": principale, "pezzo": pezzo}, **file).items():
                    if c is not None:
                        (a / "src/c" / (n + ".c")).write_text(c)
                for i, p in enumerate(("emery", "flint")):
                    (a / "build" / p / "src").mkdir(parents=True)
                    (a / "build/src/c").mkdir(parents=True, exist_ok=True)
                    (a / "build" / p / "appinfo.auto.c").write_text('const char versione[] = "%s";\n' % nome)
                    (a / "build" / p / "src/risorse.auto.c").write_text("const int g_risorse = 1;\n")
                    ogg = []
                    for c in (sorted((a / "src/c").glob("*.c")) + [a / "build" / p / "appinfo.auto.c", a / "build" / p / "src/risorse.auto.c"]):
                        dove = a / "build/src/c" if c.parent.name == "c" else c.parent
                        ogg.append(dove / ("%s.%d.o" % (c.name, indice - i)))
                        esegui([strumento("gcc"), "-c", "-std=c99", "-mcpu=cortex-m3", "-mthumb", "-ffunction-sections", "-fdata-sections",
                                "-fcommon", "-g", "-fPIE", "-Os", "-DPBL_" + p.upper(), "-o", ogg[-1], c])
                    esegui([strumento("gcc"), "-mcpu=cortex-m3", "-mthumb", "-nostartfiles", "-nostdlib", "-Wl,-e,main", "-Wl,--gc-sections",
                            "-o", a / "build" / p / ELF] + ogg)
                return a

            def stato(testo, nome, p="emery"):
                return next((r for r in testo.splitlines() if r.split()[:2] == [p, nome]), "")

            uno = waf("ogg_uno")
            due = waf("ogg_due", 17, pezzo="/* riga in piu' */\n\n" + pezzo)
            rc, x1 = corri("oggetti", uno, due)
            t("oggetti: altra cartella, altro indice, righe spostate = uguali", rc == 0 and "ESITO: OGGETTI UGUALI su emery, flint" in x1)
            t("oggetti: .auto nella tabella, appinfo no", "uguale" in stato(x1, "risorse.auto") and "appinfo" not in x1)
            due = waf("ogg_cost", pezzo=pezzo.replace("return 2;", "return 3;"))
            rc, x1 = corri("oggetti", uno, due, "--simboli")
            t("oggetti: costante cambiata = DIVERSO, rc 1, con la funzione",
              rc == 1 and "DIVERSO" in stato(x1, "pezzo") and "uguale" in stato(x1, "main") and "prv_due: 1 byte diversi" in x1 and "prv_uno" not in x1)
            t("oggetti: --attesi giusto, sbagliato, in eccesso",
              [corri("oggetti", uno, due, "--attesi", x)[0] for x in ("pezzo", "main", "pezzo,main")] == [0, 1, 1])
            t("oggetti: --nuovi non copre un DIVERSO", corri("oggetti", uno, due, "--nuovi", "pezzo")[0] == 1)
            t("oggetti: attesi ma tutti uguali = rc 1", corri("oggetti", uno, tmp / "ogg_due", "--attesi", "pezzo")[0] == 1)
            due = waf("ogg_rel", pezzo=pezzo.replace("{ prv_uno, prv_due }", "{ prv_due, prv_uno }"))
            rc, x1 = corri("oggetti", uno, due, "--simboli")
            t("oggetti: tabella di puntatori, cambiano solo le rilocazioni", rc == 1 and "g_fun: stessi byte" in x1)
            due = waf("ogg_com", pezzo=pezzo.replace("g_c[4]", "g_c[8]"))
            rc, x1 = corri("oggetti", uno, due, "--simboli")
            t("oggetti: array common piu' lungo", rc == 1 and "g_c: 16 -> 32 B (+16)" in x1)
            due = waf("ogg_inutile", pezzo=pezzo + "int inutile(int x) { return x * 3; }\n")
            rc, x1 = corri("oggetti", uno, due, "--simboli")
            t("oggetti: funzione mai chiamata = DIVERSO, ma il binario non cambia",
              rc == 1 and "il binario non cambia" in stato(x1, "pezzo") and "binario finale: IDENTICO" in x1 and "solo in B: inutile" in x1
              and "DIVERSI che non cambiano il binario: emery pezzo, flint pezzo" in x1)
            t("oggetti: e `confronta` dice identici", corri("confronta", uno, due)[0] == 0 and corri("oggetti", uno, due, "--attesi", "pezzo")[0] == 0)
            due = waf("ogg_misto", main=principale.replace("pezzo(3)", "pezzo(2)"), pezzo=pezzo + "int inutile(int x) { return x * 3; }\n",
                      nuovo="int solo_mio(void) { return 5; }\n", vuoto="typedef int niente;\n")
            rc, x1 = corri("oggetti", uno, due, "--attesi", "main,pezzo", "--nuovi", "nuovo,vuoto")
            t("oggetti: binario cambiato per altro, scartati dal linker",
              rc == 0 and "scartato dal linker" in stato(x1, "pezzo") and "scartato" not in stato(x1, "main")
              and "NUOVO" in stato(x1, "nuovo") and "scartato dal linker" in stato(x1, "nuovo") and stato(x1, "vuoto").endswith("vuoto"))
            rc, x1 = corri("oggetti", uno, due, "--attesi", "main,pezzo", "--nuovi", "nuovo")
            t("oggetti: NUOVO non dichiarato, anche se vuoto = rc 1", rc == 1 and "emery vuoto NUOVO non dichiarato" in x1)
            rc, x1 = corri("oggetti", due, uno, "--attesi", "main,pezzo")
            t("oggetti: TOLTO = sempre rc 1", rc == 1 and "TOLTO" in stato(x1, "nuovo") and "flint nuovo TOLTO" in x1)
            due = waf("ogg_flint", main=principale.replace("pezzo(3)", "\n#ifdef PBL_FLINT\n1 +\n#endif\npezzo(3)"))
            rc, x1 = corri("oggetti", uno, due, "--attesi", "main")
            t("oggetti: cambia solo flint, il verdetto e' per piattaforma", rc == 1 and "emery main dichiarato DIVERSO ma non lo e'" in x1 and
              [corri("oggetti", uno, due, "--piattaforme", p, *o)[0] for p, o in (("emery", ()), ("flint", ("--attesi", "main")))] == [0, 0])
            shutil.copy(tmp / "ogg_cost/build/emery" / ELF, due / "build/emery" / ELF)
            rc, x1 = corri("oggetti", uno, due, "--piattaforme", "emery")
            t("oggetti: binario diverso con oggetti uguali = rc 1", rc == 1 and "nessun oggetto lo spiega" in x1)
            # build incoerenti: mai un verdetto
            due = waf("ogg_rotta")
            (due / "src/c/altro.c").write_text("int altro;\n")
            os.utime(due / "src/c/altro.c", (1, 1))
            rc, x1 = corri("oggetti", uno, due)
            t("oggetti rc 2: un .c senza oggetto", rc == 2 and "(altro)" in x1 and "ESITO" not in x1)
            (due / "src/c/altro.c").unlink()
            shutil.copy2(due / "build/src/c/main.c.25.o", due / "build/src/c/tolto.c.25.o")
            rc, x1 = corri("oggetti", uno, due)
            t("oggetti rc 2: oggetto di un sorgente tolto", rc == 2 and "(tolto)" in x1)
            (due / "build/src/c/tolto.c.25.o").unlink()
            shutil.copy2(due / "build/emery/appinfo.auto.c.25.o", due / "build/emery/appinfo.auto.c.9.o")
            t("oggetti rc 2: due indici per una piattaforma", corri("oggetti", uno, due)[0] == 2)
            (due / "build/emery/appinfo.auto.c.9.o").unlink()
            t("oggetti: tolti i guasti torna uguale", corri("oggetti", uno, due)[0] == 0)
            os.utime(due / "src/c/main.c", (adesso + 5000, adesso + 5000))
            rc, x1 = corri("oggetti", uno, due)
            t("oggetti rc 2: ELF piu' vecchio dei sorgenti, stessa cartella", rc == 2 and "piu' vecchio di src/c/main.c" in x1
              and corri("oggetti", uno, uno / "build")[0] == 2)

            def rotta(_app, _log):
                raise ErroreEquiv("pebble build fallita")
            t("build fallita = errore, mai un verdetto", "fallita" in errore(
                cmd_equivalenza, str(base), str(una), tmp / "w1", ["emery"], io.StringIO(), rotta, include_sdk))

    print("elf_equiv selftest: %d ok, %d falliti" % (ok, fail), file=out)
    return EXIT_OK if fail == 0 else EXIT_DIVERSO


if __name__ == "__main__":
    sys.exit(main())
