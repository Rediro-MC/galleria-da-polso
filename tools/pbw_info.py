#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
pbw_info.py - che cosa c'e' dentro un .pbw: timbro dell'SDK, firmware minimo, manifest (D165).

A CHE SERVE
-----------
Il firmware dell'orologio lancia un'app solo se il timbro SDK del suo header ha
lo stesso major e un minor <= al proprio: un .pbw compilato con l'SDK 4.44
(timbro 5.0x6e = 5.110) parte solo da PebbleOS 4.44.3 (gate del 21-22/11/2026,
lenti fw_minimo e sdk_c_abi: regola letta nel sorgente di ogni tag del
firmware). Il timbro lo decide solo l'SDK con cui si compila, e `pebble publish`
senza --pbw compila con l'SDK ATTIVO: questo strumento legge il .pbw e, con le
opzioni --expect-*, fallisce se il timbro, il manifest, i permessi, le
piattaforme, la versione o l'UUID non sono quelli attesi. Dalla 1.2.0 la release di
Galleria ha manifest 2 e il solo permesso Health (timbro 5.110, firmware
4.44.3). Storia: fino al 24/12/2026 c'era anche una build di riserva con l'SDK
4.33.1 (D169, timbro 5.106, firmware 4.32.0), tolta con D185. Lo usano la CI
(.github/workflows/build.yml) e la checklist di pubblicazione
(apps/galleria/store/PUBLISH.md). Solo libreria standard, Python >= 3.10,
nessun file scritto.

COSA STAMPA
-----------
Per ogni binario (`<piatt>/pebble-app.bin`, `<piatt>/pebble-worker.bin`; un
binario in radice e' del vecchio formato aplite) l'header PebbleProcessInfo
(pebble_process_info.h dell'SDK): versione della struct, timbro SDK in
esadecimale e decimale, firmware minimo, versione dell'app, load size (byte nel
flash, header compreso, senza rilocazioni), virtual size (RAM statica .text +
.data + .bss che il firmware riserva: per Galleria coincide con il «Total
footprint in RAM» della build; per la 1.0.0, 29300 B emery con il 4.33.1; hello-emery con
il 4.33.1 ha 836 B contro 833) e flag. Dalla struct 0x10.0x01 (timbro >=
0x6b; la scrive l'SDK 4.44) le due dimensioni hanno 24 bit: i byte 0x82 e 0x83
sono load_size_hi e virtual_size_hi; nella 0x10.0x00 sono riempimento e vengono
ignorati. Poi l'UUID di appinfo.json (sempre) e, accanto a un binario che nell'header
ne porta un altro, un avviso; `appinfo.json` (manifestVersion: assente = app legacy, come la 1;
usesPermissions, capabilities, versionLabel, targetPlatforms, numero di
appKeys), una riga per ogni permesso dichiarato (nome, motivo, required) e, dai
`<piatt>/manifest.json`, le dimensioni di binario e risorse.

FIRMWARE MINIMO
---------------
Tabella minor del timbro -> prima release di PebbleOS che lo accetta (minor
del firmware: 4.32.0-4.38.4 = 0x6a, 4.39.0-4.42.0 = 0x6b, 4.43.0-4.44.2 =
0x6d, 4.44.3-4.44.4 = 0x6e, 4.45.0-4.47.2 = 0x6f, 4.48.0-4.48.3 = 0x74). Un
minor fuori tabella (0x70-0x73 non sono mai usciti in una release), o un major
diverso da 5, da' «ignoto»; con --max-fw-min un firmware ignoto e' un'attesa
non rispettata.

USO
---
    python3 tools/pbw_info.py apps/galleria/build/galleria.pbw   # dalla radice del repo
    python3 tools/pbw_info.py --json apps/galleria/build/galleria.pbw   # lista JSON, un oggetto per file
    # release 1.2.0 (SDK 4.44, manifest 2, permesso Health), sul file congelato (D192)
    python3 tools/pbw_info.py --expect-sdk 5.110 --expect-manifest 2 --expect-permissions Health --expect-platforms emery,flint --max-fw-min 4.44.3 --expect-version 1.2.0 --expect-uuid 6f2dd646-a76a-44ff-8719-b012d04c79a4 ~/galleria-gate/s20-2026-12-24/release/galleria_1.2.0_candidato.pbw
    python3 tools/pbw_info.py --selftest

--expect-sdk MAJ.MIN (decimale o 0x..: 5.110 = 5.0x6e) vale per ogni binario;
--expect-manifest 1|2|legacy confronta manifestVersion di appinfo.json
(legacy = campo assente oppure 1; 1 e 2 vogliono il campo scritto con quel
valore intero, e un 3 non vale 2); --max-fw-min X.Y.Z fallisce se il firmware minimo calcolato di
un binario e' piu' alto di X.Y.Z (o ignoto); --expect-version X.Y.Z vuole che
versionLabel di appinfo.json sia esattamente X.Y.Z (campo assente = errore) e
che la versione nell'header di ogni binario (solo major.minor) sia X.Y.
--expect-uuid UUID (8-4-4-4-12 cifre esadecimali, maiuscole o minuscole) vuole
quell'UUID in appinfo.json e nell'header di ogni binario, app e worker. Senza
l'opzione un header con un altro UUID e' solo un avviso: l'SDK li scrive sempre
uguali, ma nel pacchetto non manca nulla e i .pbw di prova dell'app Pebble
(variant_*.pbw) sono fatti cosi'.
--expect-permissions LISTA (nomi separati da virgola, oppure none) vuole che i
nomi in usesPermissions siano esattamente quelli, in qualunque ordine: uno in
piu' o uno in meno e' un errore, e anche una voce malformata o ripetuta. Una voce e' una
stringa o un oggetto con name (e reason, required, parameters, facoltativi);
con plugin e' il permesso di un altro plugin, quindi non vale come quello di
sistema con lo stesso nome. none = campo assente o lista vuota (null e' un errore). Il manifestVersion
non viene guardato qui: per l'app Pebble un'app legacy non dichiara nulla, quindi
si usa insieme a --expect-manifest 2.
--expect-platforms LISTA (nomi separati da virgola) vuole che siano esattamente
quelle, in qualunque ordine e senza doppioni, sia le targetPlatforms di
appinfo.json sia le cartelle con un pebble-app.bin dentro il .pbw; la
piattaforma scritta nei flag di ogni binario deve essere quella della sua
cartella, e una cartella in piu' con le sole risorse e' un errore.
Le attese si possono combinare; un'opzione assente non controlla nulla, una con
l'argomento vuoto (variabile di shell non impostata) esce con 2, e cosi' una
scritta due volte, anche con lo stesso valore.

COERENZA CON manifest.json
--------------------------
Controllata sempre, senza opzioni: una cartella con un binario deve avere il
suo manifest.json (in radice per il vecchio formato aplite); ogni binario, e
app_resources.pbpack dove c'e' un manifest, deve avere la sua sezione
(application, worker, resources); il file nominato da ogni sezione deve esistere
ed essere lungo `size` byte; sdk_version, se c'e', deve essere quella
dell'header (se manca, la stampa dice «sdk_version assente»). Altrimenti il
pacchetto e' incoerente: uscita 2.

CHE COSA NON CONTROLLA
----------------------
Le capabilities, il motivo e il required dei permessi, i CRC scritti in
manifest.json (binario e risorse alterati a parita' di lunghezza passano); la
presenza di pebble-js-app.js, anche se i flag dicono «js», e quella delle risorse:
un pacchetto senza app_resources.pbpack e senza la sua sezione, o con risorse di 0
byte dichiarate tali, passa (nella stampa si legge «nessuna risorsa» o «risorse 0 B»).

Codici d'uscita: 0 ok; 1 un'attesa non rispettata; 2 file illeggibile (non e'
uno zip, una voce rovinata (CRC), cifrata o doppia, manca appinfo.json o un
binario, JSON rotto o con una chiave ripetuta, header troncato o senza PBLAPP, binari o risorse che non tornano con
manifest.json) o argomenti sbagliati. Con piu' file vale il codice piu' alto.
"""

import argparse
import contextlib
import io
import json
import re
import struct
import sys
import warnings
import zipfile

# ------------------------------------------------------------------ formato

# PebbleProcessInfo fino a virtual_size_hi (0x84 = 132 byte), little endian.
HEADER_FMT = "<8sBBBBBBHII32s32sIIII16sIIHBB"
HEADER_LEN = struct.calcsize(HEADER_FMT)      # 132
HEADER_LEN_0x10_00 = 0x82                     # la struct 0x10.0x00 finisce con virtual_size
FIRST_WIDE_STRUCT = (0x10, 0x01)              # PROCESS_INFO_FIRST_WIDE_SIZE_STRUCT_VERSION
MAGIC = b"PBLAPP"

# Minor del timbro (major 5) -> prima release di PebbleOS che lo accetta (gate del 21-22/11/2026, lente fw_minimo).
FW_MIN_BY_SDK_MINOR = {
    0x6a: "4.32.0",
    0x6b: "4.39.0",
    0x6d: "4.43.0",
    0x6e: "4.44.3",
    0x6f: "4.45.0",
    0x74: "4.48.0",        # 0x70-0x73: mai usciti in una release, restano ignoti
}
FW_IGNOTO = "ignoto"

# PebbleProcessInfoFlags (pebble_process_info.h).
FLAG_BITS = [
    (1 << 0, "watchface"),
    (1 << 1, "nascosta"),
    (1 << 2, "visibile_con_telefono"),
    (1 << 3, "js"),
    (1 << 4, "worker"),
    (1 << 5, "rocky"),
    (1 << 10, "moddable"),
]
PLATFORM_BY_FLAG = {0: "ignota", 1: "aplite", 2: "basalt", 3: "chalk", 4: "diorite",
                    5: "emery", 6: "flint", 7: "gabbro"}

UUID_RE = re.compile("[0-9a-fA-F]{8}(-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}")

APP_BIN, WORKER_BIN, RESOURCES = "pebble-app.bin", "pebble-worker.bin", "app_resources.pbpack"
# file con un nome fisso -> la sua sezione di <piattaforma>/manifest.json (mkbundle.py dell'SDK)
SECTION_BY_FILE = {APP_BIN: "application", WORKER_BIN: "worker", RESOURCES: "resources"}

EXIT_OK, EXIT_ATTESA, EXIT_ILLEGGIBILE = 0, 1, 2


class PbwError(Exception):
    """File illeggibile (codice d'uscita 2)."""


# ------------------------------------------------------------------ parsing

def fw_min_for(sdk_major, sdk_minor):
    if sdk_major != 5:
        return FW_IGNOTO
    return FW_MIN_BY_SDK_MINOR.get(sdk_minor, FW_IGNOTO)


def decode_flags(flags):
    names = [n for bit, n in FLAG_BITS if flags & bit]
    plat = PLATFORM_BY_FLAG.get((flags >> 6) & 0xF, "?%d" % ((flags >> 6) & 0xF))
    return names, plat


def parse_header(data, label):
    """Header PebbleProcessInfo dai primi byte di un binario."""
    if len(data) < 0x0A or data[:len(MAGIC)] != MAGIC:
        raise PbwError("%s: non e' un binario Pebble (manca PBLAPP in testa)" % label)
    struct_ver = (data[8], data[9])
    wide = struct_ver >= FIRST_WIDE_STRUCT
    need = HEADER_LEN if wide else HEADER_LEN_0x10_00
    if len(data) < need:
        raise PbwError("%s: header troncato (%d byte, ne servono %d per la struct 0x%02x.0x%02x)"
                       % (label, len(data), need, struct_ver[0], struct_ver[1]))
    buf = data[:HEADER_LEN] if len(data) >= HEADER_LEN else data[:need] + b"\0" * (HEADER_LEN - need)
    (_magic, _st_maj, _st_min, sdk_maj, sdk_min, app_maj, app_min, load_lo, _offset, _crc, name, company,
     _icon, _sym, flags, nreloc, uuid, _res_crc, _res_ts, virt_lo, load_hi, virt_hi) = struct.unpack(HEADER_FMT, buf)
    if not wide:
        load_hi = virt_hi = 0          # nella 0x10.0x00 i byte 0x82-0x83 sono riempimento del linker
    flag_names, flag_plat = decode_flags(flags)
    u = uuid.hex()
    return {
        "struct_version": "0x%02x.0x%02x" % struct_ver,
        "struct_wide": wide,
        "sdk_version": [sdk_maj, sdk_min],
        "sdk": "%d.%d" % (sdk_maj, sdk_min),
        "sdk_hex": "%d.0x%02x" % (sdk_maj, sdk_min),
        "fw_min": fw_min_for(sdk_maj, sdk_min),
        "app_version": "%d.%d" % (app_maj, app_min),
        "load_size": load_lo | (load_hi << 16),
        "virtual_size": virt_lo | (virt_hi << 16),
        "flags": flags,
        "flags_hex": "0x%x" % flags,
        "flag_names": flag_names,
        "flag_platform": flag_plat,
        "num_reloc": nreloc,
        "name": name.split(b"\0", 1)[0].decode("utf-8", "replace"),
        "company": company.split(b"\0", 1)[0].decode("utf-8", "replace"),
        "uuid": "%s-%s-%s-%s-%s" % (u[:8], u[8:12], u[12:16], u[16:20], u[20:]),
    }


def valid_uuid(text):
    """Forma canonica 8-4-4-4-12 esadecimale, maiuscole o minuscole."""
    return isinstance(text, str) and UUID_RE.fullmatch(text) is not None


def _no_dup_keys(pairs):
    out = dict(pairs)
    if len(out) != len(pairs):         # json terrebbe l'ultima in silenzio, un altro lettore forse la prima
        keys = [k for k, _ in pairs]
        raise ValueError("chiave ripetuta: %r" % next(k for k in keys if keys.count(k) > 1))
    return out


def _read_json(z, name, label):
    """Oggetto JSON (dict) della voce name; le voci sono gia' passate da testzip()."""
    try:
        obj = json.loads(z.read(name).decode("utf-8"), object_pairs_hook=_no_dup_keys)
    except (ValueError, RecursionError) as e:
        raise PbwError("%s: %s non e' JSON valido (%s)" % (label, name, e))
    if not isinstance(obj, dict):
        raise PbwError("%s: %s non e' un oggetto JSON" % (label, name))
    return obj


def _sub(obj, key, where):
    """Sotto-oggetto facoltativo: {} se manca o e' null."""
    v = obj.get(key)
    if v is not None and not isinstance(v, dict):
        raise PbwError("%s: %s non e' un oggetto" % (where, key))
    return v or {}


def manifest_state(appinfo):
    """(valore grezzo, stato): stato = 'legacy' (assente), '1', '2' o 'non valido' (anche 3)."""
    if "manifestVersion" not in appinfo:
        return None, "legacy"
    v = appinfo["manifestVersion"]
    if isinstance(v, bool) or not isinstance(v, int) or v not in (1, 2):
        return v, "non valido"
    return v, str(v)


def parse_permission(entry):
    """Una voce di usesPermissions -> dict con name, reason, required, plugin, parameters e
    error (None se la voce e' ben fatta). Stessi tipi che l'app Pebble accetta (PluginPermission)."""
    p = {"name": None, "reason": None, "required": None, "plugin": None, "parameters": None, "error": None}
    if isinstance(entry, str):
        p["name"] = entry
    elif isinstance(entry, dict):
        p.update((k, entry.get(k)) for k in ("name", "reason", "required", "plugin", "parameters"))
    else:
        p["error"] = "ne' stringa ne' oggetto"
        return p
    if not isinstance(p["name"], str) or not p["name"].strip():
        p["error"] = "name assente o vuoto"
    elif p["reason"] is not None and not isinstance(p["reason"], str):
        p["error"] = "reason non e' una stringa"
    elif p["required"] is not None and not isinstance(p["required"], bool):
        p["error"] = "required non e' true o false"
    elif p["plugin"] is not None and not isinstance(p["plugin"], str):
        p["error"] = "plugin non e' una stringa"
    elif p["parameters"] is not None and not isinstance(p["parameters"], dict):
        p["error"] = "parameters non e' un oggetto"
    return p


def _show(name):
    """Nome normale com'e'; con spazi, a capo o altro fra virgolette, perche' non finga una riga della stampa."""
    return name if name.isascii() and name.isalnum() else json.dumps(name)


def permission_label(p):
    """Nome da confrontare e da stampare: il permesso di un altro plugin non e' quello di sistema."""
    return _show(p["name"]) if p["plugin"] is None else "%s (plugin %s)" % (_show(p["name"]), _show(p["plugin"]))


def _is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def check_bundle(z, names, plat, binaries, label):
    """Confronta la cartella plat ("" = radice) con il suo manifest.json, come lo scrive l'SDK.
    Ritorna il manifest (None se manca e non ci sono binari); solleva PbwError se non torna."""
    prefix = plat + "/" if plat else ""
    mpath = prefix + "manifest.json"
    where = "%s: %s" % (label, mpath)
    if mpath not in names:
        if binaries:
            raise PbwError("%s manca, ma c'e' %s" % (where, binaries[0]["path"]))
        return None
    m = _read_json(z, mpath, label)
    sections = {key: _sub(m, key, where) for key in SECTION_BY_FILE.values()}
    sdks = {key: _sub(sec, "sdk_version", where) for key, sec in sections.items()}
    for base, key in SECTION_BY_FILE.items():
        sec = sections[key]
        if not sec:
            if prefix + base in names:
                raise PbwError("%s non ha la sezione %s, ma c'e' %s" % (where, key, prefix + base))
            continue
        name, size = sec.get("name"), sec.get("size")
        if not isinstance(name, str) or not _is_int(size):
            raise PbwError("%s: %s senza un name e un size validi" % (where, key))
        if key != "resources" and name != base:
            raise PbwError("%s: %s nomina %r invece di %s" % (where, key, name, base))
        if prefix + name not in names:
            raise PbwError("%s: %s nomina %r, che nel .pbw non c'e'" % (where, key, prefix + name))
        real = z.getinfo(prefix + name).file_size
        if real != size:
            raise PbwError("%s: %s dice %d byte, ma %s ne ha %d" % (where, key, size, prefix + name, real))
    for b in binaries:
        sdk = sdks[SECTION_BY_FILE[b["path"].rpartition("/")[2]]]
        got = [sdk.get("major"), sdk.get("minor")]
        # assente: tollerata (i .pbw di prova dell'app Pebble non l'hanno)
        if sdk and not (all(map(_is_int, got)) and got == b["sdk_version"]):
            raise PbwError("%s: sdk_version %s.%s, ma l'header di %s dice %s" % (where, got[0], got[1], b["path"], b["sdk"]))
    return m


def inspect_pbw(source, label=None):
    """Legge un .pbw (percorso o file-like). Solleva PbwError se illeggibile."""
    label = label or str(source)
    try:
        z = zipfile.ZipFile(source)
    except Exception as e:             # su dati qualsiasi zipfile solleva di tutto, non solo BadZipFile
        raise PbwError("%s: non leggo lo zip (%s)" % (label, e))
    with z:
        names = z.namelist()
        dup = sorted(n for n in set(names) if names.count(n) > 1)
        if dup:
            raise PbwError("%s: voci doppie nello zip: %s" % (label, ", ".join(map(repr, dup))))
        try:
            bad = z.testzip()          # legge tutto: CRC di ogni voce, anche dei binari oltre l'header
        except Exception as e:         # zlib.error, RuntimeError (cifrato), NotImplementedError, EOFError...
            raise PbwError("%s: zip rovinato (%s)" % (label, e))
        if bad is not None:
            raise PbwError("%s: zip rovinato, CRC errato o voce illeggibile: %r" % (label, bad))
        if "appinfo.json" not in names:
            raise PbwError("%s: manca appinfo.json" % label)
        appinfo = _read_json(z, "appinfo.json", label)
        mv_raw, mv_state = manifest_state(appinfo)
        app_keys = appinfo.get("appKeys")
        uses = appinfo.get("usesPermissions")
        info = {
            "file": label,
            "appinfo": {
                "manifestVersion": mv_raw,
                "manifest": mv_state,
                "usesPermissions": uses,
                "usesPermissionsNull": uses is None and "usesPermissions" in appinfo,
                "permissions": [parse_permission(x) for x in uses] if isinstance(uses, list) else [],
                "capabilities": appinfo.get("capabilities"),
                "versionLabel": appinfo.get("versionLabel"),
                "uuid": appinfo.get("uuid"),
                "targetPlatforms": appinfo.get("targetPlatforms"),
                "appKeys": len(app_keys) if isinstance(app_keys, (dict, list)) else 0,
            },
            "binaries": [],
            # cartelle con un pezzo di app dentro, anche senza binario
            "platform_dirs": sorted({n.rpartition("/")[0] for n in names if "/" in n and n.rsplit("/", 1)[-1] in (
                "manifest.json", *SECTION_BY_FILE)}),
        }
        bins = sorted(n for n in names if n.rsplit("/", 1)[-1] in (APP_BIN, WORKER_BIN))
        if not bins:
            raise PbwError("%s: nessun pebble-app.bin" % label)
        for n in bins:
            plat, _, base = n.rpartition("/")
            with z.open(n) as f:
                head = f.read(HEADER_LEN)       # solo l'header: il resto del binario non serve
            b = parse_header(head, "%s:%s" % (label, n))
            b["platform"] = plat or "(radice)"
            b["kind"] = "worker" if base == WORKER_BIN else "app"
            b["path"] = n
            info["binaries"].append(b)
        # Cartelle di piattaforma: quelle con un binario o delle risorse, piu' quelle con un nome noto (un
        # manifest.json altrove puo' essere un file qualsiasi dell'app: mkbundle.py, named_files).
        dirs = {n.rpartition("/")[0] for n in names if n.rpartition("/")[2] in SECTION_BY_FILE}
        dirs.update(d for d in info["platform_dirs"] if d in PLATFORM_BY_FLAG.values())
        for plat in sorted(dirs):
            mine = [b for b in info["binaries"] if b["path"].rpartition("/")[0] == plat]
            m = check_bundle(z, names, plat, mine, label)
            for b in mine:
                section = m["worker" if b["kind"] == "worker" else "application"]
                msdk = section.get("sdk_version")
                b["manifest_json"] = {
                    "binary_size": section["size"],
                    "resources_size": (m.get("resources") or {}).get("size"),
                    "sdk": "%d.%d" % (msdk["major"], msdk["minor"]) if msdk else None,
                }
    return info


# ------------------------------------------------------------------ attese

def parse_sdk_arg(text):
    """'5.106' o '5.0x6a' (anche '0x5.0x6a') -> (5, 106)."""
    parts = text.strip().split(".")
    if len(parts) != 2:
        raise ValueError("atteso MAJ.MIN, per esempio 5.106 o 5.0x6a: %r" % text)
    out = []
    for p in parts:
        p = p.strip().lower()
        out.append(int(p[2:], 16) if p.startswith("0x") else int(p, 10))
    if not all(0 <= x <= 255 for x in out):
        raise ValueError("major e minor stanno in un byte: %r" % text)
    return tuple(out)


def parse_version(text):
    """Versione dell'app come la scrive package.json: X.Y.Z, tre numeri, restituita com'e'."""
    parts = text.split(".")
    if len(parts) != 3 or not all(p.isascii() and p.isdigit() for p in parts):
        raise ValueError("versione dell'app X.Y.Z attesa, per esempio 1.1.0: %r" % text)
    return text


def parse_uuid_arg(text):
    """UUID in forma canonica -> minuscolo, come quello letto dagli header."""
    if not valid_uuid(text):
        raise ValueError("UUID 8-4-4-4-12 esadecimale atteso, per esempio "
                         "6f2dd646-a76a-44ff-8719-b012d04c79a4: %r" % text)
    return text.lower()


def parse_fw(text):
    parts = text.strip().split(".")
    if not 1 <= len(parts) <= 3 or not all(p.isdigit() for p in parts):
        raise ValueError("versione di firmware X.Y.Z attesa: %r" % text)
    nums = [int(p) for p in parts]
    return tuple(nums + [0] * (3 - len(nums)))


def _parse_names(text, what, example, valid):
    """'a,b' -> ['a', 'b'], nell'ordine scritto. Lista vuota, voce vuota, nome strano o doppio = errore."""
    names = [n.strip() for n in text.split(",")]
    for n in names:
        if not (n.isascii() and n.isalnum() and n[0].isalpha() and valid(n)):
            raise ValueError("%s, per esempio %s: %r" % (what, example, text))
    if len(set(names)) != len(names):
        raise ValueError("nome ripetuto: %r" % text)
    return names


def parse_permissions_arg(text):
    """'Health' o 'Health,Location' -> lista di nomi; 'none' -> lista vuota."""
    if text.strip() == "none":
        return []
    return _parse_names(text, "permessi separati da virgola, oppure none da solo", "Health",
                        lambda n: n.lower() != "none")


def parse_platforms_arg(text):
    return _parse_names(text, "piattaforme minuscole separate da virgola", "emery,flint", lambda n: n == n.lower())


def _set_diff(found, expected):
    """Differenza leggibile fra due insiemi di nomi; '' se sono uguali."""
    extra = sorted(set(found) - set(expected))
    missing = sorted(set(expected) - set(found))
    return "; ".join((["in piu': " + ", ".join(extra)] if extra else [])
                     + (["mancanti: " + ", ".join(missing)] if missing else []))


def _repeated(names):
    return ", ".join(sorted({n for n in names if names.count(n) > 1}))


def check_permissions(appinfo, expected):
    uses = appinfo["usesPermissions"]
    if appinfo["usesPermissionsNull"]:
        return ["appinfo.json: usesPermissions e' null (deve mancare o essere una lista)"]
    if uses is not None and not isinstance(uses, list):
        return ["appinfo.json: usesPermissions non e' una lista (%r)" % (uses,)]
    fails = ["appinfo.json: usesPermissions, voce %d malformata (%s): %s"
             % (i, p["error"], json.dumps(uses[i - 1], ensure_ascii=False))
             for i, p in enumerate(appinfo["permissions"], 1) if p["error"]]
    found = [permission_label(p) for p in appinfo["permissions"] if not p["error"]]
    diff = _set_diff(found, expected)
    if diff:
        fails.append("appinfo.json: permessi %s, attesi %s (%s)" % (
            ", ".join(found) or "nessuno", ", ".join(expected) or "nessuno", diff))
    if _repeated(found):
        fails.append("appinfo.json: usesPermissions, voce ripetuta: %s" % _repeated(found))
    return fails


def check_platforms(info, expected):
    fails = []
    target = info["appinfo"]["targetPlatforms"]
    want = ", ".join(expected)
    if not isinstance(target, list) or not all(isinstance(x, str) for x in target):
        fails.append("appinfo.json: targetPlatforms %s, attese %s" % (
            "assente" if target is None else "non valido (%r)" % (target,), want))
    else:
        diff = _set_diff(target, expected)
        if diff:
            fails.append("appinfo.json: targetPlatforms %s, attese %s (%s)" % (
                ", ".join(target) or "vuoto", want, diff))
        if _repeated(target):
            fails.append("appinfo.json: targetPlatforms, voce ripetuta: %s" % _repeated(target))
    # un worker da solo non fa una piattaforma, ma fuori dalle attese e' comunque di troppo
    present = [b["platform"] for b in info["binaries"] if b["kind"] == "app" or b["platform"] not in expected]
    diff = _set_diff(present, expected)
    if diff:
        fails.append("binari nel .pbw: %s, attesi %s (%s)" % (
            ", ".join(sorted(set(present))) or "nessuno", want, diff))
    only_res = [d for d in info["platform_dirs"] if d not in expected and d not in present]
    if only_res:
        fails.append("cartelle in piu' senza pebble-app.bin: %s, attese %s" % (", ".join(only_res), want))
    for b in info["binaries"]:                 # le cartelle fuori dalle attese sono gia' segnalate
        if b["platform"] in expected and b["flag_platform"] != b["platform"]:
            fails.append("%s: binario della piattaforma %s (flags %s)" % (b["path"], b["flag_platform"], b["flags_hex"]))
    return fails


def check(info, expect_sdk=None, expect_manifest=None, max_fw_min=None, expect_version=None,
          expect_permissions=None, expect_platforms=None, expect_uuid=None):
    """Elenco delle attese non rispettate (vuoto = ok)."""
    fails = []
    if expect_version is not None:
        label = info["appinfo"]["versionLabel"]
        if label != expect_version:
            fails.append("appinfo.json: versionLabel %s, atteso %s" % (
                "assente" if label is None else label if isinstance(label, str) and label else repr(label),
                expect_version))
    if expect_uuid is not None:
        got = info["appinfo"]["uuid"]
        if not (isinstance(got, str) and got.lower() == expect_uuid):
            fails.append("appinfo.json: UUID %s, atteso %s" % (_uuid_text(got), expect_uuid))
    if expect_manifest is not None:
        state = info["appinfo"]["manifest"]
        raw = info["appinfo"]["manifestVersion"]
        ok = (state in ("legacy", "1")) if expect_manifest == "legacy" else (state == expect_manifest)
        if not ok:
            got = "assente" if state == "legacy" else repr(raw)
            fails.append("appinfo.json: manifestVersion %s, atteso %s" % (got, expect_manifest))
    if expect_permissions is not None:         # [] = nessun permesso, None = nessun controllo
        fails.extend(check_permissions(info["appinfo"], expect_permissions))
    if expect_platforms is not None:
        fails.extend(check_platforms(info, expect_platforms))
    for b in info["binaries"]:
        where = "%s/%s" % (b["platform"], b["kind"])
        if expect_sdk is not None and tuple(b["sdk_version"]) != tuple(expect_sdk):
            fails.append("%s: SDK %s (%s), atteso %d.%d (%d.0x%02x)" % (
                where, b["sdk"], b["sdk_hex"], expect_sdk[0], expect_sdk[1], expect_sdk[0], expect_sdk[1]))
        if expect_version is not None:         # nell'header ci sono solo major e minor
            want = "%d.%d" % tuple(int(x) for x in expect_version.split(".")[:2])
            if b["app_version"] != want:
                fails.append("%s: versione %s nell'header, attesa %s (da %s)" % (
                    where, b["app_version"], want, expect_version))
        if expect_uuid is not None and b["uuid"] != expect_uuid:
            fails.append("%s: UUID %s nell'header, atteso %s" % (where, b["uuid"], expect_uuid))
        if max_fw_min is not None:
            if b["fw_min"] == FW_IGNOTO:
                fails.append("%s: firmware minimo ignoto (SDK %s), massimo ammesso %s" % (
                    where, b["sdk_hex"], ".".join(map(str, max_fw_min))))
            elif parse_fw(b["fw_min"]) > max_fw_min:
                fails.append("%s: firmware minimo %s, massimo ammesso %s" % (
                    where, b["fw_min"], ".".join(map(str, max_fw_min))))
    return fails


# ------------------------------------------------------------------ uscita

def _lst(v):
    if v is None:
        return "assente"
    if isinstance(v, list):
        return "[" + ", ".join(str(x) for x in v) + "]"
    return repr(v)


def _uuid_text(v):
    """UUID di appinfo.json com'e'; se non e' in forma canonica lo dice (fra virgolette: non finge una riga)."""
    if v is None:
        return "assente"
    return v if valid_uuid(v) else "%s (non valido)" % json.dumps(v)


def _uses(a):
    """usesPermissions in breve: i soli nomi (i dettagli hanno una riga per permesso)."""
    if a["usesPermissionsNull"]:
        return "null"
    if not isinstance(a["usesPermissions"], list):
        return _lst(a["usesPermissions"])
    return _lst([permission_label(p) if not p["error"] else "(malformato)" for p in a["permissions"]])


def format_permission(p, raw):
    if p["error"]:
        return "    permesso MALFORMATO (%s): %s" % (p["error"], json.dumps(raw, ensure_ascii=False))
    req = {None: "non indicato", True: "true", False: "false"}[p["required"]]
    out = "    permesso %s: motivo %s, required %s" % (
        permission_label(p), "non indicato" if p["reason"] is None else json.dumps(p["reason"], ensure_ascii=False), req)
    if p["parameters"]:
        out += ", parameters %s" % json.dumps(p["parameters"], ensure_ascii=False)
    return out


def format_text(info, fails):
    a = info["appinfo"]
    if a["manifest"] == "legacy":
        mv = "assente (legacy)"
    elif a["manifest"] == "1":
        mv = "1 (legacy)"
    else:
        mv = repr(a["manifestVersion"]) + ("" if a["manifest"] == "2" else " (non valido)")
    out = ["%s" % info["file"],
           "  appinfo.json: versionLabel %s, manifestVersion %s, usesPermissions %s, capabilities %s, "
           "targetPlatforms %s, appKeys %d" % (a["versionLabel"] or "assente", mv, _uses(a),
                                               _lst(a["capabilities"]), _lst(a["targetPlatforms"]), a["appKeys"]),
           "  UUID %s" % _uuid_text(a["uuid"])]
    out.extend(format_permission(p, raw) for p, raw in zip(a["permissions"], a["usesPermissions"] or []))
    for b in info["binaries"]:
        flags = ", ".join(b["flag_names"] + ["piattaforma " + b["flag_platform"]])
        out.append("  %s %s: struct %s, SDK %s (%s), firmware minimo %s, versione %s, load %d B, virtual %d B, "
                   "flags %s (%s)" % (b["platform"], b["kind"], b["struct_version"], b["sdk_hex"], b["sdk"],
                                      b["fw_min"], b["app_version"], b["load_size"], b["virtual_size"],
                                      b["flags_hex"], flags))
        if b["uuid"] != str(a["uuid"]).lower():
            out.append("    ATTENZIONE: UUID %s nell'header, diverso da appinfo.json" % b["uuid"])
        m = b["manifest_json"]
        out.append("    manifest.json: binario %d B, %s%s" % (
            m["binary_size"], "nessuna risorsa" if m["resources_size"] is None else "risorse %d B" % m["resources_size"],
            "" if m["sdk"] else ", sdk_version assente (non confrontata con l'header)"))
    if fails:
        out.extend("  ATTESA NON RISPETTATA: " + f for f in fails)
        out.append("  esito: %d attese non rispettate" % len(fails))
    else:
        out.append("  esito: ok")
    return "\n".join(out)


def _emit(text, out):
    """print() che non cade su un surrogato isolato (in JSON un \\udXXX resta un escape valido)."""
    print(text.encode("utf-8", "backslashreplace").decode("utf-8"), file=out)


class _Once(argparse.Action):
    """Opzione con valore da scrivere una volta sola: argparse terrebbe l'ultima in silenzio."""
    def __call__(self, parser, namespace, values, option_string=None):
        if getattr(namespace, self.dest) is not None:      # «is not None»: anche la prima vuota conta
            parser.error("%s ripetuta: va scritta una volta sola" % self.option_strings[0])
        setattr(namespace, self.dest, values)


def build_parser():
    p = argparse.ArgumentParser(
        prog="pbw_info.py",
        description="Header, timbro SDK, firmware minimo e manifest di uno o piu' .pbw (D165).")
    p.add_argument("pbw", nargs="*", help="file .pbw")
    p.add_argument("--json", action="store_true", help="uscita JSON (lista, un oggetto per file)")
    p.add_argument("--expect-sdk", action=_Once, metavar="MAJ.MIN", help="timbro atteso di ogni binario: 5.110 o 5.0x6e")
    p.add_argument("--expect-manifest", action=_Once, choices=("1", "2", "legacy"),
                   help="manifestVersion attesa in appinfo.json (legacy = assente oppure 1)")
    p.add_argument("--max-fw-min", action=_Once, metavar="X.Y.Z", help="errore se il firmware minimo calcolato e' piu' alto")
    p.add_argument("--expect-version", action=_Once, metavar="X.Y.Z",
                   help="versionLabel attesa in appinfo.json, esatta (1.2.0), e X.Y nell'header di ogni binario")
    p.add_argument("--expect-uuid", action=_Once, metavar="UUID",
                   help="UUID atteso in appinfo.json e nell'header di ogni binario (8-4-4-4-12 esadecimale)")
    p.add_argument("--expect-permissions", action=_Once, metavar="LISTA",
                   help="nomi attesi in usesPermissions, tutti e soli, separati da virgola (Health), oppure none")
    p.add_argument("--expect-platforms", action=_Once, metavar="LISTA",
                   help="piattaforme attese, tutte e sole, in targetPlatforms e fra i binari (emery,flint)")
    p.add_argument("--selftest", action="store_true", help="autotest su .pbw sintetici in memoria")
    return p


def main(argv=None, opener=None, out=None):
    """opener(nome) -> percorso o file-like (il selftest passa .pbw in memoria)."""
    out = out or sys.stdout
    parser = build_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as e:
        return EXIT_ILLEGGIBILE if e.code else EXIT_OK
    if args.selftest:
        return selftest(out)
    if not args.pbw:
        print("pbw_info.py: serve almeno un file .pbw (oppure --selftest)", file=sys.stderr)
        return EXIT_ILLEGGIBILE
    try:
        # «is not None»: un argomento vuoto (variabile di shell non impostata) e' un errore, non «nessun controllo»
        exp_sdk = parse_sdk_arg(args.expect_sdk) if args.expect_sdk is not None else None
        max_fw = parse_fw(args.max_fw_min) if args.max_fw_min is not None else None
        exp_ver = parse_version(args.expect_version) if args.expect_version is not None else None
        exp_uuid = parse_uuid_arg(args.expect_uuid) if args.expect_uuid is not None else None
        exp_perm = parse_permissions_arg(args.expect_permissions) if args.expect_permissions is not None else None
        exp_plat = parse_platforms_arg(args.expect_platforms) if args.expect_platforms is not None else None
    except ValueError as e:
        print("pbw_info.py: %s" % e, file=sys.stderr)
        return EXIT_ILLEGGIBILE
    rc = EXIT_OK
    results = []
    for name in args.pbw:
        try:
            info = inspect_pbw(opener(name) if opener else name, label=name)
        except PbwError as e:
            rc = max(rc, EXIT_ILLEGGIBILE)
            if args.json:
                results.append({"file": name, "error": str(e), "ok": False})
            else:
                _emit("%s\n  ERRORE: %s" % (name, e), out)
            continue
        fails = check(info, exp_sdk, args.expect_manifest, max_fw, exp_ver, exp_perm, exp_plat, exp_uuid)
        if fails:
            rc = max(rc, EXIT_ATTESA)
        info["failures"] = fails
        info["ok"] = not fails
        if args.json:
            results.append(info)
        else:
            _emit(format_text(info, fails), out)
    if args.json:
        _emit(json.dumps(results, indent=1, ensure_ascii=False), out)
    return rc


# ------------------------------------------------------------------ selftest

UUID_OK = "6f2dd646-a76a-44ff-8719-b012d04c79a4"
UUID_ALTRO = "78b2285a-2a77-4b5d-aad6-19d6a99e7626"       # «Galleria Test» (D193)
UUID_QUASI = UUID_OK[:-1] + "5"                          # diverso solo nell'ultima cifra
RES = b"pbpack" * 700                                    # risorse sintetiche


def _header(struct_ver, sdk, app=(1, 0), load=27800, virt=29300, flags=0x149, nreloc=19, pad=b"\0\0", uuid=UUID_OK):
    """Header sintetico come lo scrive inject_metadata.py; pad = i 2 byte 0x82-0x83 per la 0x10.0x00."""
    wide = tuple(struct_ver) >= FIRST_WIDE_STRUCT
    lo_load, hi_load = load & 0xFFFF, (load >> 16) & 0xFF
    lo_virt, hi_virt = virt & 0xFFFF, (virt >> 16) & 0xFF
    raw = struct.pack(HEADER_FMT, MAGIC + b"\0\0", struct_ver[0], struct_ver[1], sdk[0], sdk[1], app[0], app[1],
                      lo_load, 0x474, 0xDEADBEEF, b"Galleria", b"Rediro", 0, 0xb8, flags, nreloc,
                      bytes.fromhex(uuid.replace("-", "")), 0xaa32ffec, 1795282800, lo_virt,
                      hi_load if wide else 0, hi_virt if wide else 0)
    if not wide:
        raw = raw[:HEADER_LEN_0x10_00] + pad
    return raw + b"\x03\xa3" * 32        # un po' di «codice» dopo l'header


def _ver(data, major, minor):
    """Lo stesso binario con un'altra versione dell'app nell'header."""
    return data[:12] + bytes((major, minor)) + data[14:]


def _pbw(bins, appinfo, manifests=True, extra=None, res=True, tweak=None, comp=zipfile.ZIP_STORED):
    """bins: {percorso: bytes}. Ritorna i byte dello zip; ogni cartella ha risorse e manifest.json coerenti, come
    quelli di mkbundle.py. tweak(voci) riceve {percorso: bytes o dict} della cartella prima della scrittura."""
    entries = {}
    if appinfo is not False:
        entries["appinfo.json"] = appinfo
    for path, data in bins.items():
        entries[path] = data
        plat, _, base = path.rpartition("/")
        prefix = plat + "/" if plat else ""
        if manifests:
            m = entries.setdefault(prefix + "manifest.json", {"manifestVersion": 2, "type": "application"})
            m[SECTION_BY_FILE[base]] = {"name": base, "size": len(data),
                                        "sdk_version": dict(zip(("major", "minor"), data[10:12]))}
            if res:
                entries[prefix + RESOURCES] = RES
                m["resources"] = {"name": RESOURCES, "size": len(RES)}
    entries.update(extra or {})
    if tweak:
        tweak(entries)
    bio = io.BytesIO()
    with zipfile.ZipFile(bio, "w", comp) as z:
        for path, data in entries.items():
            z.writestr(path, data if isinstance(data, (bytes, str)) else json.dumps(data))
    return bio.getvalue()


def selftest(out=None):
    out = out or sys.stdout
    ok = fail = 0

    def t(name, cond):
        nonlocal ok, fail
        if cond:
            ok += 1
        else:
            fail += 1
            print("FALLITO: %s" % name, file=out)

    old_e = _header((0x10, 0x00), (5, 0x6a), load=27800, virt=29300, flags=0x149, pad=b"\x5a\xa5")
    old_f = _header((0x10, 0x00), (5, 0x6a), load=27688, virt=29188, flags=0x189)
    new_e = _header((0x10, 0x01), (5, 0x6e), load=27904, virt=29408, flags=0x149)
    big_e = _header((0x10, 0x01), (5, 0x6e), load=0x012345, virt=0x01ABCD, flags=0x149)
    old_ai = {"uuid": UUID_OK, "versionLabel": "1.0.0", "targetPlatforms": ["emery", "flint"],
              "capabilities": ["health", "configurable"], "appKeys": {"A": 1, "B": 2, "C": 3}}
    new_ai = dict(old_ai, manifestVersion=2, usesPermissions=["Health"])
    one_ai = dict(old_ai, manifestVersion=1)
    new_f = _header((0x10, 0x01), (5, 0x6e), load=27904, virt=29408, flags=0x189)
    new_g = _header((0x10, 0x01), (5, 0x6e), flags=0x1c9)
    files = {
        "old.pbw": _pbw({"emery/pebble-app.bin": old_e, "flint/pebble-app.bin": old_f}, old_ai),
        "new.pbw": _pbw({"emery/pebble-app.bin": new_e, "flint/pebble-app.bin": new_f}, new_ai),
        "one.pbw": _pbw({"emery/pebble-app.bin": new_e}, one_ai),
        "big.pbw": _pbw({"emery/pebble-app.bin": big_e}, new_ai),
        "n6f.pbw": _pbw({"emery/pebble-app.bin": _header((0x10, 0x01), (5, 0x6f))}, one_ai),
        "s74.pbw": _pbw({"emery/pebble-app.bin": _header((0x10, 0x01), (5, 0x74))}, new_ai),
        "s73.pbw": _pbw({"emery/pebble-app.bin": _header((0x10, 0x01), (5, 0x73))}, new_ai),
        "nover.pbw": _pbw({"emery/pebble-app.bin": new_e},
                          {k: v for k, v in one_ai.items() if k != "versionLabel"}),
        **{"v%s.pbw" % v: _pbw({"emery/pebble-app.bin": _ver(new_e, *map(int, v.split(".")[:2]))}, dict(one_ai, versionLabel=v))
           for v in ("1.1.0", "1.1.0.1", "11.1.0", "1.1.5")},
        "c6c.pbw": _pbw({"emery/pebble-app.bin": _header((0x10, 0x01), (5, 0x6c))}, old_ai),
        "maj4.pbw": _pbw({"emery/pebble-app.bin": _header((0x10, 0x00), (4, 0x6a))}, old_ai),
        "bool.pbw": _pbw({"emery/pebble-app.bin": old_e}, dict(old_ai, manifestVersion=True)),
        "worker.pbw": _pbw({"emery/pebble-app.bin": old_e,
                            "emery/pebble-worker.bin": _header((0x10, 0x00), (5, 0x6b), flags=0x150)}, old_ai),
        "root.pbw": _pbw({"pebble-app.bin": old_e}, old_ai),
        "nozip.pbw": b"questo non e' uno zip",
        "noappinfo.pbw": _pbw({"emery/pebble-app.bin": old_e}, False),
        "badjson.pbw": _pbw({"emery/pebble-app.bin": old_e}, b"{rotto"),
        "nobin.pbw": _pbw({}, old_ai),
        "magic.pbw": _pbw({"emery/pebble-app.bin": b"XXXXXX" + old_e[6:]}, old_ai),
        "short.pbw": _pbw({"emery/pebble-app.bin": old_e[:0x60]}, old_ai),
        "shortwide.pbw": _pbw({"emery/pebble-app.bin": new_e[:0x83]}, old_ai),
        "nomanifest.pbw": _pbw({"emery/pebble-app.bin": old_e}, old_ai, manifests=False),
    }

    both = {"emery/pebble-app.bin": new_e, "flint/pebble-app.bin": new_f}
    both12 = {k: _ver(v, 1, 2) for k, v in both.items()}        # versione 1.2 nell'header, come la 1.2.0
    reason = "To show today's steps on the watchface"
    health = {"name": "Health", "reason": reason}
    for key, uses in {
            "p_obj": [health], "p_req": [dict(health, required=True)], "p_empty": [], "p_lan": ["Health", "LocalNetwork"],
            "p_lanobj": [health, {"name": "LocalNetwork"}], "p_swap": ["Location", "Health"],
            "p_net": [{"name": "Internet", "parameters": {"domains": ["example.com"]}}],
            "p_plugin": [{"name": "Health", "plugin": "abc"}], "p_case": ["health"], "p_nolist": "Health",
            "p_num": ["Health", 5], "p_noname": ["Health", {"reason": "x"}], "p_blank": ["Health", ""],
            "p_badreq": [{"name": "Health", "required": "yes"}], "p_badreason": [{"name": "Health", "reason": 3}],
            "p_badplugin": [{"name": "Health", "plugin": 1}], "p_badpar": [{"name": "Health", "parameters": []}],
            "p_namenum": [{"name": 1}], "p_space": ["Health "], "p_emptyplugin": [{"name": "Health", "plugin": ""}],
            "p_dict": {}, "p_emptystr": "", "p_null": None, "p_false": [dict(health, required=False)],
            "p_dup": ["Health", "Health"], "p_dupmix": ["Health", dict(health, required=True)],
            "p_nullitem": ["Health", None], "p_newline": ["Health", "X\n  esito: ok"],
            "p_surr": ["Health", "\ud800", {"name": "Y", "reason": "\ud800"}]}.items():
        files[key + ".pbw"] = _pbw(both12, dict(new_ai, versionLabel="1.2.0", usesPermissions=uses))
    for key, target, bins in (
            ("t_swap", ["flint", "emery"], both),
            ("t_extra", ["emery", "flint", "gabbro"], both),
            ("t_less", ["emery"], both),
            ("gabbro", ["emery", "flint", "gabbro"], dict(both, **{"gabbro/pebble-app.bin": new_g})),
            ("t_none", None, both),
            ("t_items", [["emery"], "flint"], both),
            ("t_empty", [], both),
            ("t_dup", ["emery", "flint", "flint"], both),
            ("b_swap", ["emery", "flint"], dict(both, **{"flint/pebble-app.bin": new_e})),
            ("b_gabbroinflint", ["emery", "flint"], dict(both, **{"flint/pebble-app.bin": new_g})),
            ("t_nolist", "emery,flint", both),
            ("b_less", ["emery", "flint"], {"emery/pebble-app.bin": new_e}),
            ("b_extra", ["emery", "flint"], dict(both, **{"gabbro/pebble-app.bin": new_g})),
            ("b_root", ["emery", "flint"], dict(both, **{"pebble-app.bin": old_e})),
            ("b_worker", ["emery", "flint"], {"emery/pebble-app.bin": new_e, "flint/pebble-worker.bin": new_f}),
            ("b_workflint", ["emery", "flint"], dict(both, **{"emery/pebble-worker.bin": new_f})),
            ("b_workok", ["emery", "flint"], dict(both, **{"emery/pebble-worker.bin": new_e})),
            ("b_noflag", ["emery", "flint"], dict(both, **{"emery/pebble-app.bin": _header((0x10, 0x01), (5, 0x6e), flags=0x9)})),
            ("b_strayworker", ["emery", "flint"], dict(both, **{"gabbro/pebble-worker.bin": new_g}))):
        ai = dict(new_ai, targetPlatforms=target)
        if target is None:
            del ai["targetPlatforms"]
        files[key + ".pbw"] = _pbw(bins, ai)
    files["b_resonly.pbw"] = _pbw(both, new_ai, extra={"gabbro/app_resources.pbpack": "x"})
    files["b_manonly.pbw"] = _pbw(both, new_ai, extra={"gabbro/manifest.json": "{}"})
    # UUID: in appinfo.json, nell'header di un'app e in quello di un worker
    ai12 = dict(new_ai, versionLabel="1.2.0", usesPermissions=[health])
    alt_e, alt_f = (_ver(_header((0x10, 0x01), (5, 0x6e), flags=f, uuid=UUID_ALTRO), 1, 2) for f in (0x149, 0x189))
    last_f = _ver(_header((0x10, 0x01), (5, 0x6e), flags=0x189, uuid=UUID_QUASI), 1, 2)
    for key, uid, bins in (
            ("u_upper", UUID_OK.upper(), both12),
            ("u_info", UUID_ALTRO, both12),
            ("u_head", UUID_OK, dict(both12, **{"flint/pebble-app.bin": alt_f})),
            ("u_work", UUID_OK, dict(both12, **{"emery/pebble-worker.bin": alt_e})),
            ("u_test", UUID_ALTRO, {"emery/pebble-app.bin": alt_e, "flint/pebble-app.bin": alt_f}),
            ("u_last", UUID_OK, dict(both12, **{"flint/pebble-app.bin": last_f})),
            ("u_infolast", UUID_QUASI, both12), ("u_space", " " + UUID_OK, both12), ("u_brace", "{%s}" % UUID_OK, both12),
            ("u_bad", UUID_OK.replace("-", ""), both12), ("u_num", 5, both12), ("u_nl", "x\n  esito: ok", both12)):
        files[key + ".pbw"] = _pbw(bins, dict(ai12, uuid=uid))
    files["u_none.pbw"] = _pbw(both12, {k: v for k, v in ai12.items() if k != "uuid"})
    # versione dell'header diversa da versionLabel
    files["h_flint.pbw"] = _pbw(dict(both12, **{"flint/pebble-app.bin": _ver(new_f, 1, 1)}), ai12)
    files["h_120.pbw"] = _pbw(dict(both12, **{"flint/pebble-app.bin": _ver(new_f, 1, 20)}), ai12)
    files["h_major.pbw"] = _pbw(dict(both12, **{"emery/pebble-app.bin": _ver(new_e, 2, 2)}), ai12)
    files["h_work.pbw"] = _pbw(dict(both12, **{"emery/pebble-worker.bin": _ver(new_e, 1, 1)}), ai12)
    # coerenza con manifest.json: pacchetti legittimi particolari...
    work = dict(both, **{"emery/pebble-worker.bin": new_e + b"\0" * 100})
    files["m_work.pbw"] = _pbw(work, new_ai)
    files["m_nores.pbw"] = _pbw(both, new_ai, res=False)
    files["m_nosdk.pbw"] = _pbw(both, new_ai, tweak=lambda e: e["emery/manifest.json"]["application"].pop("sdk_version"))
    files["m_nullsdk.pbw"] = _pbw(both, new_ai, tweak=lambda e: e["emery/manifest.json"]["application"].update(sdk_version=None))
    files["m_deflate.pbw"] = _pbw(both12, ai12, comp=zipfile.ZIP_DEFLATED)      # compresso, come i .pbw veri
    files["m_resname.pbw"] = _pbw(both, new_ai, tweak=lambda e: (
        e.update({"emery/altre.pbpack": e.pop("emery/app_resources.pbpack")}),
        e["emery/manifest.json"]["resources"].update(name="altre.pbpack")))
    files["m_other.pbw"] = _pbw(both, new_ai, extra={"config/manifest.json": '{"name": "pagina", "resources": "x"}'})
    # ...e pacchetti incoerenti: {nome: (voci, modifica, testo atteso)}
    em, fm = "emery/manifest.json", "flint/manifest.json"
    ea, er, fr = "emery/pebble-app.bin", "emery/app_resources.pbpack", "flint/app_resources.pbpack"
    broken = {
        "x_noman": (both, lambda e: e.pop(fm), "flint/manifest.json manca, ma c'e' flint/pebble-app.bin"),
        "x_rootnoman": ({"pebble-app.bin": old_e}, lambda e: e.pop("manifest.json"), "manifest.json manca, ma c'e' pebble-app.bin"),
        "x_empty": (both, lambda e: e.update({em: {}}), "non ha la sezione application, ma c'e' emery/pebble-app.bin"),
        "x_nowork": (work, lambda e: e[em].pop("worker"), "non ha la sezione worker, ma c'e' emery/pebble-worker.bin"),
        "x_noressec": (both, lambda e: e[em].pop("resources"), "non ha la sezione resources, ma c'e' emery/app_resources.pbpack"),
        "x_binlen": (both, lambda e: e.update({ea: new_e[:-1]}), "application dice %d byte, ma emery/pebble-app.bin ne ha %d" % (len(new_e), len(new_e) - 1)),
        "x_worklen": (work, lambda e: e[em]["worker"].update(size=len(new_e)), "worker dice %d byte" % len(new_e)),
        "x_reslen": (both, lambda e: e.update({er: RES + b"x"}), "resources dice %d byte, ma emery/app_resources.pbpack ne ha %d" % (len(RES), len(RES) + 1)),
        "x_nores": (both, lambda e: e.pop(fr), "resources nomina 'flint/app_resources.pbpack', che nel .pbw non c'e'"),
        "x_nowbin": (work, lambda e: e.pop("emery/pebble-worker.bin"), "worker nomina 'emery/pebble-worker.bin', che nel .pbw non c'e'"),
        "x_nobin": (both, lambda e: e.pop("flint/pebble-app.bin"), "application nomina 'flint/pebble-app.bin', che nel .pbw non c'e'"),
        "x_onlyman": (both, lambda e: (e.pop("flint/pebble-app.bin"), e.pop(fr)), "application nomina 'flint/pebble-app.bin'"),
        "x_binname": (both, lambda e: e[em]["application"].update(name=RESOURCES, size=len(RES)), "application nomina 'app_resources.pbpack' invece di pebble-app.bin"),
        "x_noname": (both, lambda e: e[em]["resources"].pop("name"), "resources senza un name e un size validi"),
        "x_size": (both, lambda e: e[em]["resources"].update(size=str(len(RES))), "resources senza un name e un size validi"),
        "x_sizebool": (both, lambda e: (e.update({er: b"x"}), e[em]["resources"].update(size=True)), "resources senza un name e un size validi"),
        "x_newdir": (both, lambda e: e.update({"nuova/app_resources.pbpack": RES, "nuova/manifest.json": {
            "resources": {"name": RESOURCES, "size": 1}}}), "nuova/manifest.json: resources dice 1 byte"),
        "x_sdk": (both, lambda e: e[fm]["application"].update(sdk_version={"major": 5, "minor": 0x6a}), "sdk_version 5.106, ma l'header di flint/pebble-app.bin dice 5.110"),
        "x_sdkmaj": (both, lambda e: e[fm]["application"].update(sdk_version={"major": 4, "minor": 0x6e}), "sdk_version 4.110"),
        "x_sdkhalf": (both, lambda e: e[em]["application"].update(sdk_version={"major": 5}), "sdk_version 5.None"),
        "x_sdkwork": (work, lambda e: e[em]["worker"].update(sdk_version={"major": 5, "minor": 0x6a}), "l'header di emery/pebble-worker.bin dice 5.110"),
    }
    files.update((k + ".pbw", _pbw(bins, new_ai, tweak=tw)) for k, (bins, tw, _msg) in broken.items())
    files["mv3.pbw"] = _pbw(both, dict(new_ai, manifestVersion=3))
    # file rovinati: tutti uscita 2, mai un traceback
    good = files["new.pbw"]
    cd = good.index(b"PK\x01\x02")           # prima voce della directory centrale = appinfo.json
    rotten = {"r_crcinfo": good.replace(b"versionLabel", b"versionLabeX", 1),
              "r_crcbin": good.replace(b"\x03\xa3" * 32, b"\x03\xa3" * 31 + b"\x03\xa2", 1)}
    for key, local, central, val in (("r_crypt", 6, 8, 1), ("r_method", 8, 10, 99)):
        raw = bytearray(good)
        raw[local] = raw[cd + central] = val
        rotten[key] = bytes(raw)
    bio = io.BytesIO()
    with zipfile.ZipFile(bio, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("appinfo.json", json.dumps(new_ai))
        z.writestr("emery/pebble-app.bin", new_e)
    raw = bytearray(bio.getvalue())
    raw[45:60] = b"\xff" * 15                 # dentro i dati compressi di appinfo.json (header locale 30 + 12)
    rotten["r_deflate"] = bytes(raw)
    bio = io.BytesIO(good)
    with warnings.catch_warnings(), zipfile.ZipFile(bio, "a") as z:
        warnings.simplefilter("ignore")
        z.writestr("appinfo.json", json.dumps(new_ai))
    rotten["r_dupentry"] = bio.getvalue()
    rotten["r_dupkey"] = _pbw(both, '{"usesPermissions": ["LocalNetwork"], ' + json.dumps(new_ai)[1:])
    rotten["r_dupver"] = _pbw(both, '{"versionLabel": "1.2.0", ' + json.dumps(new_ai)[1:])
    rotten["r_dupman"] = _pbw(both, new_ai, extra={"flint/manifest.json": '{"type": "a", "type": "b"}'})
    rotten["r_deep"] = _pbw(both, "[" * 200000)
    rotten["r_list"] = _pbw(both, "[]")
    for key, text in (("r_mansect", '{"application": "x"}'), ("r_manres", '{"resources": [1]}'),
                      ("r_mansdk", '{"application": {"sdk_version": "5.110"}}'), ("r_manlist", "[]")):
        rotten[key] = _pbw(both, new_ai, manifests=False, extra={"emery/manifest.json": text})
    files.update((k + ".pbw", v) for k, v in rotten.items())

    def opener(name):
        return io.BytesIO(files[name])

    def run(*argv):
        buf = io.StringIO()
        with contextlib.redirect_stderr(io.StringIO()):
            rc = main(list(argv), opener=opener, out=buf)
        return rc, buf.getvalue()

    def info(name):
        return inspect_pbw(io.BytesIO(files[name]), label=name)

    # parsing: struct 0x10.0x00 (SDK 4.33.1)
    o = info("old.pbw")
    e = o["binaries"][0]
    t("old: due binari in ordine emery, flint", [b["platform"] for b in o["binaries"]] == ["emery", "flint"])
    t("old: struct 0x10.0x00 non larga", e["struct_version"] == "0x10.0x00" and not e["struct_wide"])
    t("old: timbro 5.106 = 5.0x6a", e["sdk"] == "5.106" and e["sdk_hex"] == "5.0x6a")
    t("old: firmware minimo 4.32.0", e["fw_min"] == "4.32.0")
    t("old: load 27800, byte 0x82 di riempimento ignorato", e["load_size"] == 27800)
    t("old: virtual 29300, byte 0x83 di riempimento ignorato", e["virtual_size"] == 29300)
    t("old: flags 0x149 = watchface + js + emery",
      e["flags_hex"] == "0x149" and e["flag_names"] == ["watchface", "js"] and e["flag_platform"] == "emery")
    t("old: flint 0x189 = piattaforma flint", o["binaries"][1]["flag_platform"] == "flint")
    t("old: versione 1.0, nome, ditta, uuid, 19 rilocazioni",
      e["app_version"] == "1.0" and e["name"] == "Galleria" and e["company"] == "Rediro"
      and e["uuid"] == "6f2dd646-a76a-44ff-8719-b012d04c79a4" and e["num_reloc"] == 19)
    t("old: manifestVersion assente = legacy", o["appinfo"]["manifest"] == "legacy"
      and o["appinfo"]["manifestVersion"] is None)
    t("old: usesPermissions assente, 3 appKeys, capabilities",
      o["appinfo"]["usesPermissions"] is None and o["appinfo"]["appKeys"] == 3
      and o["appinfo"]["capabilities"] == ["health", "configurable"])
    t("old: manifest.json con binario e risorse",
      e["manifest_json"]["binary_size"] == len(old_e) and e["manifest_json"]["resources_size"] == len(RES)
      and e["manifest_json"]["sdk"] == "5.106")
    # parsing: struct 0x10.0x01 (SDK 4.44)
    n = info("new.pbw")["binaries"][0]
    t("new: struct 0x10.0x01 larga", n["struct_version"] == "0x10.0x01" and n["struct_wide"])
    t("new: timbro 5.110 = 5.0x6e, firmware 4.44.3",
      n["sdk"] == "5.110" and n["sdk_hex"] == "5.0x6e" and n["fw_min"] == "4.44.3")
    t("new: load 27904 e virtual 29408", n["load_size"] == 27904 and n["virtual_size"] == 29408)
    b = info("big.pbw")["binaries"][0]
    t("big: load a 24 bit (0x012345)", b["load_size"] == 0x012345)
    t("big: virtual a 24 bit (0x01abcd)", b["virtual_size"] == 0x01ABCD)
    t("new: manifestVersion 2 e usesPermissions [Health]",
      info("new.pbw")["appinfo"]["manifest"] == "2" and info("new.pbw")["appinfo"]["usesPermissions"] == ["Health"])
    t("tabella: 0x6a 0x6b 0x6d 0x6e 0x6f",
      [fw_min_for(5, m) for m in (0x6a, 0x6b, 0x6d, 0x6e, 0x6f)] == ["4.32.0", "4.39.0", "4.43.0", "4.44.3", "4.45.0"])
    t("tabella: minor 0x6c e major 4 = ignoto",
      info("c6c.pbw")["binaries"][0]["fw_min"] == FW_IGNOTO and info("maj4.pbw")["binaries"][0]["fw_min"] == FW_IGNOTO)
    w = info("worker.pbw")["binaries"]
    t("worker: app e worker letti, worker 5.107 -> 4.39.0",
      [x["kind"] for x in w] == ["app", "worker"] and w[1]["sdk"] == "5.107" and w[1]["fw_min"] == "4.39.0"
      and "worker" in w[1]["flag_names"])
    t("radice: binario aplite senza cartella", info("root.pbw")["binaries"][0]["platform"] == "(radice)")
    rc, txt = run("nomanifest.pbw")
    t("rc 2: manifest.json assente accanto a un binario", rc == 2 and "emery/manifest.json manca" in txt)
    w = info("m_work.pbw")["binaries"]
    t("manifest.json: application e worker di size diversa, ognuno la sua",
      [(x["kind"], x["manifest_json"]["binary_size"]) for x in w[:2]] == [("app", len(new_e)), ("worker", len(new_e) + 100)])
    for name in ("m_work", "m_nores", "m_nosdk", "m_nullsdk", "m_deflate", "m_resname", "m_other", "root", "b_workok"):
        t("rc 0: pacchetto coerente %s" % name, run(name + ".pbw")[0] == 0)
    t("testo: pacchetto senza risorse", "manifest.json: binario %d B, nessuna risorsa" % len(new_e) in run("m_nores.pbw")[1])
    for name, n in (("m_nosdk", 1), ("m_nullsdk", 1), ("new", 0)):
        t("testo: sdk_version assente detto %d volte in %s" % (n, name), run(name + ".pbw")[1].count("B, sdk_version assente") == n)
    for name, (_bins, _tw, msg) in broken.items():
        rc, txt = run(name + ".pbw")
        t("rc 2: pacchetto incoerente %s" % name, rc == 2 and "ERRORE" in txt and msg in txt)
    t("bool: manifestVersion true non vale 1", info("bool.pbw")["appinfo"]["manifest"] == "non valido")
    # argomenti
    t("--expect-sdk: 5.106 = 5.0x6a = 0x5.0x6A",
      parse_sdk_arg("5.106") == parse_sdk_arg("5.0x6a") == parse_sdk_arg("0x5.0x6A") == (5, 106))
    t("--max-fw-min: 4.32 = 4.32.0", parse_fw("4.32") == (4, 32, 0))
    # attese e codici d'uscita
    t("rc 0 senza attese", run("old.pbw")[0] == 0)
    t("rc 0: old con 5.106, legacy, fw <= 4.32.0",
      run("--expect-sdk", "5.106", "--expect-manifest", "legacy", "--max-fw-min", "4.32.0", "old.pbw")[0] == 0)
    t("rc 0: old con 5.0x6a", run("--expect-sdk", "5.0x6a", "old.pbw")[0] == 0)
    rc, txt = run("--expect-sdk", "5.106", "new.pbw")
    t("rc 1: new con --expect-sdk 5.106, messaggio", rc == 1 and "ATTESA NON RISPETTATA" in txt and "5.110" in txt)
    t("rc 0: new con 5.110 e manifest 2", run("--expect-sdk", "5.110", "--expect-manifest", "2", "new.pbw")[0] == 0)
    t("rc 1: new con --max-fw-min 4.32.0", run("--max-fw-min", "4.32.0", "new.pbw")[0] == 1)
    t("rc 0: new con --max-fw-min 4.44.3", run("--max-fw-min", "4.44.3", "new.pbw")[0] == 0)
    t("rc 1: firmware ignoto con --max-fw-min", run("--max-fw-min", "4.47.2", "c6c.pbw")[0] == 1)
    t("rc 0: legacy accetta manifestVersion 1", run("--expect-manifest", "legacy", "one.pbw")[0] == 0)
    t("rc 0: 1 accetta manifestVersion 1", run("--expect-manifest", "1", "one.pbw")[0] == 0)
    t("rc 1: 1 rifiuta il campo assente", run("--expect-manifest", "1", "old.pbw")[0] == 1)
    t("rc 1: legacy rifiuta 2", run("--expect-manifest", "legacy", "new.pbw")[0] == 1)
    t("rc 1: 2 rifiuta legacy", run("--expect-manifest", "2", "old.pbw")[0] == 1)
    for lst in ("2", "1", "legacy"):
        rc, txt = run("--expect-manifest", lst, "mv3.pbw")
        t("rc 1: %s rifiuta manifestVersion 3" % lst, rc == 1 and "manifestVersion 3, atteso %s" % lst in txt)
    t("rc 1: legacy rifiuta true", run("--expect-manifest", "legacy", "bool.pbw")[0] == 1)
    t("rc 1: --expect-sdk su ogni binario (worker 5.107)", run("--expect-sdk", "5.106", "worker.pbw")[0] == 1)
    # release 1.1.0 (D170, storica): SDK 4.44, manifest 1 (dalla 1.2.0 vale rel120, piu' sotto); un SDK futuro (timbro 0x6f) deve essere rifiutato
    release = ("--expect-sdk", "5.110", "--expect-manifest", "1", "--max-fw-min", "4.44.3")
    t("rc 0: release 4.44 (5.110, manifest 1, fw <= 4.44.3)", run(*release, "one.pbw")[0] == 0)
    rc, txt = run("--max-fw-min", "4.44.3", "n6f.pbw")
    t("rc 1: timbro 0x6f (fw 4.45.0) con --max-fw-min 4.44.3",
      rc == 1 and "firmware minimo 4.45.0, massimo ammesso 4.44.3" in txt)
    # --expect-version
    t("rc 0: --expect-version uguale, con le attese della release",
      run(*release, "--expect-version", "1.0.0", "one.pbw")[0] == 0)
    rc, txt = run(*release, "--expect-version", "1.1.0", "one.pbw")
    t("rc 1: --expect-version diversa, atteso e trovato nel messaggio",
      rc == 1 and "versionLabel 1.0.0, atteso 1.1.0" in txt
      and "emery/app: versione 1.0 nell'header, attesa 1.1 (da 1.1.0)" in txt and "esito: 2 attese non rispettate" in txt)
    for name, msg in (("h_flint", "flint/app: versione 1.1 nell'header, attesa 1.2 (da 1.2.0)"),
                      ("h_major", "emery/app: versione 2.2 nell'header"),
                      ("h_120", "flint/app: versione 1.20 nell'header, attesa 1.2 "), ("h_work", "emery/worker: versione 1.1 nell'header")):
        rc, txt = run("--expect-version", "1.2.0", name + ".pbw")
        t("rc 1: --expect-version, header diverso %s" % name, rc == 1 and msg in txt and "esito: 1 attese" in txt)
        t("rc 0: %s senza --expect-version" % name, run(name + ".pbw")[0] == 0)
    t("rc 0: --expect-version 1.1.0 con versionLabel 1.1.0", run("--expect-version", "1.1.0", "v1.1.0.pbw")[0] == 0)
    for v in ("1.1.0.1", "11.1.0", "1.1.5"):       # confronto esatto: ne' prefisso, ne' suffisso, ne' sottostringa
        rc, txt = run("--expect-version", "1.1.0", "v%s.pbw" % v)
        t("rc 1: --expect-version 1.1.0 rifiuta %s" % v, rc == 1 and "versionLabel %s, atteso 1.1.0" % v in txt)
    rc, txt = run("--expect-version", "1.1.0", "nover.pbw")
    t("rc 1: --expect-version con versionLabel assente",
      rc == 1 and "versionLabel assente, atteso 1.1.0" in txt)
    t("rc 0: versionLabel assente senza --expect-version", run("nover.pbw")[0] == 0)
    t("rc 2: --expect-version malformata o vuota",
      [run("--expect-version", v, "one.pbw")[0] for v in ("1.1", "v1.1.0", "")] == [2, 2, 2])
    # timbro della 4.48 (0x74); 0x70-0x73 mai usciti in una release
    t("tabella: 0x74 = 4.48.0, 0x70-0x73 e 0x75 ignoti",
      [fw_min_for(5, m) for m in (0x70, 0x71, 0x72, 0x73, 0x74, 0x75)] == [FW_IGNOTO] * 4 + ["4.48.0", FW_IGNOTO])
    rc, txt = run("--expect-sdk", "5.116", "--max-fw-min", "4.48.0", "s74.pbw")
    t("rc 0: timbro 5.116 con --max-fw-min 4.48.0", rc == 0 and "SDK 5.0x74 (5.116), firmware minimo 4.48.0" in txt)
    rc, txt = run("--max-fw-min", "4.44.3", "s74.pbw")
    t("rc 1: timbro 5.116 con --max-fw-min 4.44.3", rc == 1 and "firmware minimo 4.48.0, massimo ammesso 4.44.3" in txt)
    rc, txt = run("--max-fw-min", "4.48.3", "s73.pbw")
    t("rc 1: timbro 0x73 ignoto con --max-fw-min", rc == 1 and "firmware minimo ignoto" in txt)
    # --expect-uuid e riga dell'UUID
    for arg, name in ((UUID_OK, "p_obj"), (UUID_OK.upper(), "p_obj"), (UUID_OK, "u_upper"), (UUID_ALTRO, "u_test"),
                      (UUID_OK, "b_workok")):
        t("rc 0: --expect-uuid %s su %s" % (arg, name), run("--expect-uuid", arg, name + ".pbw")[0] == 0)
    wrong = "UUID %s nell'header, atteso %s" % (UUID_ALTRO, UUID_OK)
    for name, n, msgs in (
            ("u_info", 1, ["appinfo.json: UUID %s, atteso %s" % (UUID_ALTRO, UUID_OK)]),
            ("u_head", 1, ["flint/app: " + wrong]), ("u_work", 1, ["emery/worker: " + wrong]),
            ("u_test", 3, ["appinfo.json: UUID " + UUID_ALTRO, "emery/app: " + wrong, "flint/app: " + wrong]),
            ("u_none", 1, ["appinfo.json: UUID assente, atteso"]), ("u_num", 1, ["appinfo.json: UUID 5 (non valido)"]),
            ("u_last", 1, ["flint/app: UUID %s nell'header" % UUID_QUASI]), ("u_infolast", 1, ["appinfo.json: UUID " + UUID_QUASI]),
            ("u_space", 1, ['appinfo.json: UUID " %s" (non valido)' % UUID_OK]),
            ("u_brace", 1, ['appinfo.json: UUID "{%s}" (non valido)' % UUID_OK]),
            ("u_bad", 1, ['appinfo.json: UUID "%s" (non valido)' % UUID_OK.replace("-", "")])):
        rc, txt = run("--expect-uuid", UUID_OK, name + ".pbw")
        t("rc 1: --expect-uuid su %s" % name, rc == 1 and all(m in txt for m in msgs) and "esito: %d attese" % n in txt)
    for arg in ("", " ", UUID_OK.replace("-", ""), UUID_OK[:-1], UUID_OK + "0", " " + UUID_OK, UUID_OK + "\n",
                "{%s}" % UUID_OK, UUID_OK.replace("6f2d", "6g2d"), "6f2dd64-6a76a-44ff-8719-b012d04c79a4",
                "6f2dd646-a76a-44ff-8719-8719-b012d04c79a4", "6f2dd646-a76a-44ff-b012d04c79a4"):
        t("rc 2: --expect-uuid %r malformato" % arg, run("--expect-uuid", arg, "p_obj.pbw")[0] == 2)
    rc, txt = run("p_obj.pbw")
    t("testo: riga dell'UUID, nessun avviso", rc == 0 and "\n  UUID %s\n" % UUID_OK in txt and "ATTENZIONE" not in txt)
    t("testo: UUID in maiuscolo in appinfo.json, nessun avviso", "ATTENZIONE" not in run("u_upper.pbw")[1])
    for name, n in (("u_head", 1), ("u_work", 1), ("u_info", 2), ("u_none", 2)):
        rc, txt = run(name + ".pbw")
        t("testo: %s, avviso per ogni header diverso, rc 0" % name, rc == 0 and "esito: ok" in txt
          and txt.count("nell'header, diverso da appinfo.json") == n)
    t("testo: UUID assente", "\n  UUID assente\n" in run("u_none.pbw")[1])
    t("testo: un a capo nell'UUID non finge un esito", '  UUID "x\\n  esito: ok" (non valido)' in run("u_nl.pbw")[1])
    t("--json: uuid di appinfo.json", json.loads(run("--json", "u_info.pbw")[1])[0]["appinfo"]["uuid"] == UUID_ALTRO)
    # --expect-permissions
    t("testo: usesPermissions null", "usesPermissions null," in run("p_null.pbw")[1])
    for lst, name in (("Health", "new"), ("Health", "p_obj"), ("Health", "p_req"), (" Health ", "p_obj"),
                      ("Health,LocalNetwork", "p_lan"), ("Health, Location", "p_swap"),
                      ("none", "old"), ("none", "one"), ("none", "p_empty")):
        t("rc 0: --expect-permissions %r su %s" % (lst, name), run("--expect-permissions", lst, name + ".pbw")[0] == 0)
    for lst, name, msg in (
            ("Health", "p_lan", "(in piu': LocalNetwork)"),
            ("Health", "p_lanobj", "(in piu': LocalNetwork)"),
            ("Health", "p_net", "(in piu': Internet; mancanti: Health)"),
            ("Health", "old", "permessi nessuno, attesi Health (mancanti: Health)"),
            ("Health", "p_empty", "(mancanti: Health)"),
            ("Health,Location", "new", "(mancanti: Location)"),
            ("Health", "p_case", "(in piu': health; mancanti: Health)"),
            ("Health", "p_plugin", "(in piu': Health (plugin abc); mancanti: Health)"),
            ("none", "new", "permessi Health, attesi nessuno (in piu': Health)"),
            ("none", "p_obj", "(in piu': Health)"),
            ("Health", "p_nolist", "usesPermissions non e' una lista"),
            ("none", "p_nolist", "usesPermissions non e' una lista"),
            ("Health", "p_num", "voce 2 malformata (ne' stringa ne' oggetto): 5"),
            ("Health", "p_noname", "voce 2 malformata (name assente o vuoto)"),
            ("Health", "p_blank", "voce 2 malformata (name assente o vuoto)"),
            ("Health", "p_badreq", "voce 1 malformata (required non e' true o false)"),
            ("Health", "p_badreason", "voce 1 malformata (reason non e' una stringa)"),
            ("Health", "p_badplugin", "voce 1 malformata (plugin non e' una stringa)"),
            ("Health", "p_badpar", "voce 1 malformata (parameters non e' un oggetto)"),
            ("Health", "p_namenum", "voce 1 malformata (name assente o vuoto)"),
            ("Health", "p_space", 'permessi "Health ", attesi Health'),
            ("Health", "p_emptyplugin", '(in piu\': Health (plugin ""); mancanti: Health)'),
            ("none", "p_dict", "usesPermissions non e' una lista"),
            ("none", "p_emptystr", "usesPermissions non e' una lista"),
            ("none", "p_null", "usesPermissions e' null"),
            ("Health", "p_null", "usesPermissions e' null"),
            ("Health", "p_dup", "voce ripetuta: Health"),
            ("Health", "p_dupmix", "voce ripetuta: Health")):
        rc, txt = run("--expect-permissions", lst, name + ".pbw")
        t("rc 1: --expect-permissions %s su %s" % (lst, name), rc == 1 and msg in txt)
    for lst in ("", " ", ",", "Health,", ",Health", "Health,,Location", "Health Location", "Health;Location",
                "Health,none", "None", "Health,Health", "1Health", "Healthé"):
        t("rc 2: --expect-permissions %r malformata" % lst, run("--expect-permissions", lst, "new.pbw")[0] == 2)
    rc, txt = run("p_req.pbw")
    t("testo: permesso con motivo e required true", rc == 0 and "usesPermissions [Health]" in txt
      and '    permesso Health: motivo "%s", required true' % reason in txt)
    t("testo: permesso a oggetto senza required", '"%s", required non indicato' % reason in run("p_obj.pbw")[1])
    t("testo: permesso a stringa", "    permesso Health: motivo non indicato, required non indicato" in run("new.pbw")[1])
    t("testo: parameters di Internet", 'parameters {"domains": ["example.com"]}' in run("p_net.pbw")[1])
    t("testo: required false", 'required false' in run("p_false.pbw")[1])
    t("testo: permesso di un altro plugin", "    permesso Health (plugin abc): motivo" in run("p_plugin.pbw")[1])
    rc, txt = run("--expect-permissions", "Health", "p_newline.pbw")
    t("testo: un a capo nel nome non finge un esito", rc == 1 and "\n  esito: ok" not in txt
      and '"X\\n  esito: ok"' in txt)
    for opt in ((), ("--json",)):
        rc, txt = run(*opt, "--expect-permissions", "Health", "p_surr.pbw")
        t("surrogato isolato stampabile %s" % (opt,), rc == 1 and "\\ud800" in txt
          and not any("\ud800" <= c <= "\udfff" for c in txt) and (not opt or json.loads(txt)[0]["ok"] is False))
    rc, txt = run("p_noname.pbw")
    t("testo: voce malformata mostrata, rc 0 senza attese",
      rc == 0 and "usesPermissions [Health, (malformato)]" in txt and 'MALFORMATO (name assente o vuoto): {"reason": "x"}' in txt)
    t("testo: nessuna riga di permesso se il campo manca", "permesso " not in run("old.pbw")[1])
    # --expect-platforms
    for lst, name in (("emery,flint", "new"), ("flint,emery", "new"), ("emery, flint", "t_swap"),
                      ("emery,flint,gabbro", "gabbro"), ("emery,flint", "b_workok")):
        t("rc 0: --expect-platforms %r su %s" % (lst, name), run("--expect-platforms", lst, name + ".pbw")[0] == 0)
    for lst, name, msgs, n in (
            ("emery,flint", "t_extra", ["targetPlatforms emery, flint, gabbro, attese emery, flint (in piu': gabbro)"], 1),
            ("emery,flint", "t_less", ["targetPlatforms emery, attese emery, flint (mancanti: flint)"], 1),
            ("emery,flint", "t_none", ["targetPlatforms assente"], 1),
            ("emery,flint", "t_nolist", ["targetPlatforms non valido"], 1),
            ("emery,flint", "t_items", ["targetPlatforms non valido"], 1),
            ("emery,flint", "t_empty", ["targetPlatforms vuoto, attese emery, flint"], 1),
            ("emery,flint", "t_dup", ["targetPlatforms, voce ripetuta: flint"], 1),
            ("emery,flint", "b_swap", ["flint/pebble-app.bin: binario della piattaforma emery (flags 0x149)"], 1),
            ("emery,flint", "b_gabbroinflint", ["flint/pebble-app.bin: binario della piattaforma gabbro (flags 0x1c9)"], 1),
            ("emery,flint", "b_resonly", ["cartelle in piu' senza pebble-app.bin: gabbro"], 1),
            ("emery,flint", "b_manonly", ["cartelle in piu' senza pebble-app.bin: gabbro"], 1),
            ("emery,flint", "b_less", ["binari nel .pbw: emery, attesi emery, flint (mancanti: flint)"], 1),
            ("emery,flint", "b_extra", ["binari nel .pbw: emery, flint, gabbro, attesi emery, flint (in piu': gabbro)"], 1),
            ("emery,flint", "b_root", ["(in piu': (radice))"], 1),
            ("emery,flint", "b_worker", ["binari nel .pbw: emery, attesi emery, flint (mancanti: flint)"], 1),
            ("emery,flint", "b_workflint", ["emery/pebble-worker.bin: binario della piattaforma flint (flags 0x189)"], 1),
            ("emery,flint", "b_noflag", ["emery/pebble-app.bin: binario della piattaforma ignota (flags 0x9)"], 1),
            ("emery,flint", "b_strayworker", ["(in piu': gabbro)"], 1),
            ("emery", "new", ["targetPlatforms emery, flint, attese emery", "binari nel .pbw: emery, flint, attesi emery"], 2),
            ("emery,flint,gabbro", "new", ["targetPlatforms", "binari nel .pbw"], 2)):
        rc, txt = run("--expect-platforms", lst, name + ".pbw")
        t("rc 1: --expect-platforms %s su %s" % (lst, name),
          rc == 1 and all(m in txt for m in msgs) and "esito: %d attese" % n in txt)
    for lst in ("", ",", "emery,", "emery,,flint", "emery flint", "Emery,flint", "emery,emery", "emerý,flint"):
        t("rc 2: --expect-platforms %r malformata" % lst, run("--expect-platforms", lst, "new.pbw")[0] == 2)
    # tutte le attese della release 1.2.0 insieme
    rel120 = ("--expect-sdk", "5.110", "--expect-manifest", "2", "--expect-permissions", "Health",
              "--expect-platforms", "emery,flint", "--max-fw-min", "4.44.3", "--expect-version", "1.2.0",
              "--expect-uuid", UUID_OK)
    t("rc 0: attese della 1.2.0", run(*rel120, "p_obj.pbw")[0] == 0)
    t("rc 1: attese della 1.2.0 con LocalNetwork accanto a Health", run(*rel120, "p_lanobj.pbw")[0] == 1)
    t("rc 1: attese della 1.2.0 su una release con manifest 1", run(*rel120, "one.pbw")[0] == 1)
    t("rc 1: attese della 1.2.0 su «Galleria Test»", run(*rel120, "u_test.pbw")[0] == 1)
    t("rc 0: attese della 1.2.0 su un .pbw compresso", run(*rel120, "m_deflate.pbw")[0] == 0)
    # un'opzione scritta due volte: errore, non «vale l'ultima»
    for opt, val in zip(rel120[::2], rel120[1::2]):
        t("rc 2: %s ripetuta" % opt, run(*rel120, opt, val, "p_obj.pbw")[0] == 2)
    t("rc 2: --expect-uuid ripetuta, la prima sbagliata o vuota",
      [run("--expect-uuid", v, "--expect-uuid", UUID_OK, "p_obj.pbw")[0] for v in (UUID_ALTRO, "")] == [2, 2])
    for bad in ("nozip.pbw", "noappinfo.pbw", "badjson.pbw", "nobin.pbw", "magic.pbw", "short.pbw", "shortwide.pbw"):
        rc, txt = run(bad)
        t("rc 2: %s illeggibile" % bad, rc == 2 and "ERRORE" in txt)
    for bad, msg in (("r_crcinfo", "CRC errato"), ("r_crcbin", "emery/pebble-app.bin"), ("r_crypt", "zip rovinato"),
                     ("r_method", "zip rovinato"), ("r_deflate", "zip rovinato"), ("r_dupentry", "voci doppie nello zip: 'appinfo.json'"),
                     ("r_dupkey", "chiave ripetuta: 'usesPermissions'"), ("r_dupver", "chiave ripetuta: 'versionLabel'"),
                     ("r_dupman", "flint/manifest.json non e' JSON valido (chiave ripetuta: 'type')"), ("r_deep", "non e' JSON valido"),
                     ("r_list", "non e' un oggetto JSON"), ("r_mansect", "application non e' un oggetto"),
                     ("r_manres", "resources non e' un oggetto"), ("r_mansdk", "sdk_version non e' un oggetto"),
                     ("r_manlist", "emery/manifest.json non e' un oggetto JSON")):
        try:
            rc, txt = run(bad + ".pbw", "old.pbw")
        except Exception as e:             # un traceback qui e' proprio il difetto cercato
            rc, txt = None, repr(e)
        t("rc 2: %s rovinato, e il file dopo viene letto" % bad,
          rc == 2 and "ERRORE" in txt and msg in txt and "old.pbw" in txt and "esito: ok" in txt)
    t("rc 2: file inesistente su disco", main(["/nonesiste/x.pbw"], out=io.StringIO()) == 2)
    t("rc 2: --expect-sdk malformato", run("--expect-sdk", "5", "old.pbw")[0] == 2)
    t("rc 2: --expect-sdk vuoto non salta il controllo", run("--expect-sdk", "", "old.pbw")[0] == 2)
    t("rc 2: --max-fw-min vuoto non salta il controllo", run("--max-fw-min", "", "old.pbw")[0] == 2)
    t("rc 2: --expect-manifest fuori elenco o vuoto", run("--expect-manifest", "", "old.pbw")[0] == 2 and run("--expect-manifest", "3", "old.pbw")[0] == 2)
    t("rc 2: nessun file", run()[0] == 2)
    t("piu' file: vale il codice piu' alto", run("--expect-sdk", "5.106", "old.pbw", "new.pbw", "nozip.pbw")[0] == 2)
    rc, txt = run("--json", "--expect-sdk", "5.110", "old.pbw", "new.pbw")
    try:
        js = json.loads(txt)
    except ValueError:
        js = None
    t("--json: lista con ok/failures e virtual_size", rc == 1 and isinstance(js, list) and len(js) == 2
      and js[0]["ok"] is False and js[1]["ok"] is True and js[1]["binaries"][0]["virtual_size"] == 29408)
    js = json.loads(run("--json", "p_obj.pbw")[1])[0]["appinfo"]
    t("--json: usesPermissions grezzo e permissions normalizzato",
      js["usesPermissions"] == [health] and js["permissions"][0]["name"] == "Health"
      and js["permissions"][0]["reason"] == reason and js["permissions"][0]["required"] is None)
    js = json.loads(run("--json", "p_nullitem.pbw")[1])[0]["appinfo"]["permissions"]
    t("--json: la voce null resta, con il suo errore",
      len(js) == 2 and js[0]["error"] is None and js[1]["error"] == "ne' stringa ne' oggetto")
    js = json.loads(run("--json", "r_crcinfo.pbw", "old.pbw")[1])
    t("--json: file rovinato con error, il seguente ok", js[0]["ok"] is False and "CRC" in js[0]["error"] and js[1]["ok"] is True)
    rc, txt = run("old.pbw")
    t("testo: righe attese", rc == 0 and "emery app: struct 0x10.0x00, SDK 5.0x6a (5.106), firmware minimo 4.32.0" in txt
      and "manifestVersion assente (legacy)" in txt and "esito: ok" in txt)

    print("pbw_info selftest: %d ok, %d falliti" % (ok, fail), file=out)
    return EXIT_OK if fail == 0 else EXIT_ATTESA


if __name__ == "__main__":
    sys.exit(main())
