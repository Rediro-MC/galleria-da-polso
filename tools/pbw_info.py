#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
pbw_info.py - che cosa c'e' dentro un .pbw: timbro dell'SDK, firmware minimo, manifest (D165).

A CHE SERVE
-----------
Il firmware dell'orologio lancia un'app solo se il timbro SDK del suo header ha
lo stesso major e un minor <= al proprio: un .pbw compilato con l'SDK 4.44
(timbro 5.0x6e = 5.110) parte solo da PebbleOS 4.44.3, uno compilato con il
4.33.1 (5.0x6a = 5.106) parte da 4.32.0 (gate del 21-22/11/2026, lenti
fw_minimo e sdk_c_abi: regola letta nel sorgente di ogni tag del firmware). Il
timbro lo decide solo l'SDK con cui si compila, e `pebble publish` compila con
l'SDK ATTIVO: questo strumento legge il .pbw e, con le opzioni --expect-*,
fallisce se il timbro, il manifest o la versione non sono quelli attesi. Dalla
1.1.0 la release di Galleria si compila con il 4.44 (D168, D170: timbro 5.110,
manifest 1, firmware 4.44.3); il 4.33.1 resta la build di RISERVA (D169: timbro
5.106, firmware 4.32.0). Lo usano la CI
(.github/workflows/build.yml, una riga per SDK) e la checklist di pubblicazione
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
ignorati. Poi `appinfo.json` (manifestVersion: assente = app legacy, come la 1;
usesPermissions, capabilities, versionLabel, targetPlatforms, numero di
appKeys) e, dai `<piatt>/manifest.json`, le dimensioni di binario e risorse.

FIRMWARE MINIMO
---------------
Tabella minor del timbro -> prima release di PebbleOS che lo accetta (minor
del firmware: 4.32.0-4.38.4 = 0x6a, 4.39.0-4.42.0 = 0x6b, 4.43.0-4.44.2 =
0x6d, 4.44.3-4.44.4 = 0x6e, 4.45.0-4.47.2 = 0x6f). Un minor fuori tabella, o
un major diverso da 5, da' «ignoto»; con --max-fw-min un firmware ignoto e'
un'attesa non rispettata.

USO
---
    python3 tools/pbw_info.py build/galleria.pbw
    python3 tools/pbw_info.py --json build/galleria.pbw          # lista JSON, un oggetto per file
    # release (SDK 4.44, D170), con la versione da pubblicare
    python3 tools/pbw_info.py --expect-sdk 5.110 --expect-manifest 1 --max-fw-min 4.44.3 --expect-version 1.1.0 build/galleria.pbw
    # riserva (pebble build --sdk 4.33.1, D169)
    python3 tools/pbw_info.py --expect-sdk 5.106 --expect-manifest legacy --max-fw-min 4.32.0 --expect-version 1.1.0 build/galleria.pbw
    python3 tools/pbw_info.py --selftest

--expect-sdk MAJ.MIN (decimale o 0x..: 5.106 = 5.0x6a) vale per ogni binario;
--expect-manifest 1|2|legacy confronta manifestVersion di appinfo.json
(legacy = campo assente oppure 1; 1 e 2 vogliono il campo scritto con quel
valore intero); --max-fw-min X.Y.Z fallisce se il firmware minimo calcolato di
un binario e' piu' alto di X.Y.Z (o ignoto); --expect-version X.Y.Z vuole che
versionLabel di appinfo.json sia esattamente X.Y.Z (campo assente = errore). Le
attese si possono combinare; un'opzione assente non controlla nulla, una con
l'argomento vuoto (variabile di shell non impostata) esce con 2.

Codici d'uscita: 0 ok; 1 un'attesa non rispettata; 2 file illeggibile (non e'
uno zip, manca appinfo.json o un binario, header troncato o senza PBLAPP) o
argomenti sbagliati. Con piu' file vale il codice piu' alto.
"""

import argparse
import contextlib
import io
import json
import struct
import sys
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


def _read_json(z, name, label):
    try:
        return json.loads(z.read(name).decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as e:
        raise PbwError("%s: %s non e' JSON valido (%s)" % (label, name, e))


def manifest_state(appinfo):
    """(valore grezzo, stato): stato = 'legacy' (assente), '1', '2' o 'non valido'."""
    if "manifestVersion" not in appinfo:
        return None, "legacy"
    v = appinfo["manifestVersion"]
    if isinstance(v, bool) or not isinstance(v, int) or v < 1:
        return v, "non valido"
    return v, "1" if v == 1 else "2"


def inspect_pbw(source, label=None):
    """Legge un .pbw (percorso o file-like). Solleva PbwError se illeggibile."""
    label = label or str(source)
    try:
        z = zipfile.ZipFile(source)
    except (zipfile.BadZipFile, OSError, ValueError) as e:
        raise PbwError("%s: non leggo lo zip (%s)" % (label, e))
    with z:
        names = z.namelist()
        if "appinfo.json" not in names:
            raise PbwError("%s: manca appinfo.json" % label)
        appinfo = _read_json(z, "appinfo.json", label)
        if not isinstance(appinfo, dict):
            raise PbwError("%s: appinfo.json non e' un oggetto JSON" % label)
        mv_raw, mv_state = manifest_state(appinfo)
        app_keys = appinfo.get("appKeys")
        info = {
            "file": label,
            "appinfo": {
                "manifestVersion": mv_raw,
                "manifest": mv_state,
                "usesPermissions": appinfo.get("usesPermissions"),
                "capabilities": appinfo.get("capabilities"),
                "versionLabel": appinfo.get("versionLabel"),
                "targetPlatforms": appinfo.get("targetPlatforms"),
                "appKeys": len(app_keys) if isinstance(app_keys, (dict, list)) else 0,
            },
            "binaries": [],
        }
        bins = sorted(n for n in names if n.rsplit("/", 1)[-1] in ("pebble-app.bin", "pebble-worker.bin"))
        if not bins:
            raise PbwError("%s: nessun pebble-app.bin" % label)
        for n in bins:
            plat, _, base = n.rpartition("/")
            with z.open(n) as f:
                head = f.read(HEADER_LEN)       # solo l'header: il resto del binario non serve
            b = parse_header(head, "%s:%s" % (label, n))
            b["platform"] = plat or "(radice)"
            b["kind"] = "worker" if base == "pebble-worker.bin" else "app"
            b["path"] = n
            mpath = (plat + "/" if plat else "") + "manifest.json"
            b["manifest_json"] = None
            if mpath in names:
                m = _read_json(z, mpath, label)
                if isinstance(m, dict):
                    section = m.get("worker" if b["kind"] == "worker" else "application") or {}
                    res = m.get("resources") or {}
                    msdk = section.get("sdk_version") or {}
                    b["manifest_json"] = {
                        "binary_size": section.get("size"),
                        "resources_size": res.get("size"),
                        "sdk": ("%s.%s" % (msdk.get("major"), msdk.get("minor"))) if msdk else None,
                    }
            info["binaries"].append(b)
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


def parse_fw(text):
    parts = text.strip().split(".")
    if not 1 <= len(parts) <= 3 or not all(p.isdigit() for p in parts):
        raise ValueError("versione di firmware X.Y.Z attesa: %r" % text)
    nums = [int(p) for p in parts]
    return tuple(nums + [0] * (3 - len(nums)))


def check(info, expect_sdk=None, expect_manifest=None, max_fw_min=None, expect_version=None):
    """Elenco delle attese non rispettate (vuoto = ok)."""
    fails = []
    if expect_version is not None:
        label = info["appinfo"]["versionLabel"]
        if label != expect_version:
            fails.append("appinfo.json: versionLabel %s, atteso %s" % (
                "assente" if label is None else label if isinstance(label, str) and label else repr(label),
                expect_version))
    if expect_manifest is not None:
        state = info["appinfo"]["manifest"]
        raw = info["appinfo"]["manifestVersion"]
        ok = (state in ("legacy", "1")) if expect_manifest == "legacy" else (state == expect_manifest)
        if not ok:
            got = "assente" if state == "legacy" else repr(raw)
            fails.append("appinfo.json: manifestVersion %s, atteso %s" % (got, expect_manifest))
    for b in info["binaries"]:
        where = "%s/%s" % (b["platform"], b["kind"])
        if expect_sdk is not None and tuple(b["sdk_version"]) != tuple(expect_sdk):
            fails.append("%s: SDK %s (%s), atteso %d.%d (%d.0x%02x)" % (
                where, b["sdk"], b["sdk_hex"], expect_sdk[0], expect_sdk[1], expect_sdk[0], expect_sdk[1]))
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
           "targetPlatforms %s, appKeys %d" % (a["versionLabel"] or "assente", mv, _lst(a["usesPermissions"]),
                                               _lst(a["capabilities"]), _lst(a["targetPlatforms"]), a["appKeys"])]
    for b in info["binaries"]:
        flags = ", ".join(b["flag_names"] + ["piattaforma " + b["flag_platform"]])
        out.append("  %s %s: struct %s, SDK %s (%s), firmware minimo %s, versione %s, load %d B, virtual %d B, "
                   "flags %s (%s)" % (b["platform"], b["kind"], b["struct_version"], b["sdk_hex"], b["sdk"],
                                      b["fw_min"], b["app_version"], b["load_size"], b["virtual_size"],
                                      b["flags_hex"], flags))
        m = b["manifest_json"]
        if m is None:
            out.append("    manifest.json: assente")
        else:
            note = ""
            if m["sdk"] is not None and m["sdk"] != b["sdk"]:
                note = " (ATTENZIONE: sdk_version %s diverso dall'header)" % m["sdk"]
            out.append("    manifest.json: binario %s B, risorse %s B%s" % (m["binary_size"], m["resources_size"], note))
    if fails:
        out.extend("  ATTESA NON RISPETTATA: " + f for f in fails)
        out.append("  esito: %d attese non rispettate" % len(fails))
    else:
        out.append("  esito: ok")
    return "\n".join(out)


def build_parser():
    p = argparse.ArgumentParser(
        prog="pbw_info.py",
        description="Header, timbro SDK, firmware minimo e manifest di uno o piu' .pbw (D165).")
    p.add_argument("pbw", nargs="*", help="file .pbw")
    p.add_argument("--json", action="store_true", help="uscita JSON (lista, un oggetto per file)")
    p.add_argument("--expect-sdk", metavar="MAJ.MIN", help="timbro atteso di ogni binario: 5.106 o 5.0x6a")
    p.add_argument("--expect-manifest", choices=("1", "2", "legacy"),
                   help="manifestVersion attesa in appinfo.json (legacy = assente oppure 1)")
    p.add_argument("--max-fw-min", metavar="X.Y.Z", help="errore se il firmware minimo calcolato e' piu' alto")
    p.add_argument("--expect-version", metavar="X.Y.Z",
                   help="versionLabel attesa in appinfo.json, esatta (per esempio 1.1.0)")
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
                print("%s\n  ERRORE: %s" % (name, e), file=out)
            continue
        fails = check(info, exp_sdk, args.expect_manifest, max_fw, exp_ver)
        if fails:
            rc = max(rc, EXIT_ATTESA)
        info["failures"] = fails
        info["ok"] = not fails
        if args.json:
            results.append(info)
        else:
            print(format_text(info, fails), file=out)
    if args.json:
        print(json.dumps(results, indent=1, ensure_ascii=False), file=out)
    return rc


# ------------------------------------------------------------------ selftest

def _header(struct_ver, sdk, app=(1, 0), load=27800, virt=29300, flags=0x149, nreloc=19, pad=b"\0\0"):
    """Header sintetico come lo scrive inject_metadata.py; pad = i 2 byte 0x82-0x83 per la 0x10.0x00."""
    wide = tuple(struct_ver) >= FIRST_WIDE_STRUCT
    lo_load, hi_load = load & 0xFFFF, (load >> 16) & 0xFF
    lo_virt, hi_virt = virt & 0xFFFF, (virt >> 16) & 0xFF
    raw = struct.pack(HEADER_FMT, MAGIC + b"\0\0", struct_ver[0], struct_ver[1], sdk[0], sdk[1], app[0], app[1],
                      lo_load, 0x474, 0xDEADBEEF, b"Galleria", b"Rediro", 0, 0xb8, flags, nreloc,
                      bytes.fromhex("6f2dd646a76a44ff8719b012d04c79a4"), 0xaa32ffec, 1795282800, lo_virt,
                      hi_load if wide else 0, hi_virt if wide else 0)
    if not wide:
        raw = raw[:HEADER_LEN_0x10_00] + pad
    return raw + b"\x03\xa3" * 32        # un po' di «codice» dopo l'header


def _pbw(bins, appinfo=None, manifests=True, extra=None):
    """bins: {percorso: bytes}. Ritorna un BytesIO con lo zip."""
    if appinfo is None:
        appinfo = {"versionLabel": "1.0.0", "targetPlatforms": ["emery", "flint"],
                   "capabilities": ["configurable", "health"], "appKeys": {"MSG": 10000, "PROTO": 10001}}
    bio = io.BytesIO()
    with zipfile.ZipFile(bio, "w") as z:
        if appinfo is not False:
            z.writestr("appinfo.json", appinfo if isinstance(appinfo, (bytes, str)) else json.dumps(appinfo))
        for path, data in bins.items():
            z.writestr(path, data)
            plat = path.rpartition("/")[0]
            if manifests and path.endswith("pebble-app.bin"):
                st, sdk = data[8:10], data[10:12]
                z.writestr((plat + "/" if plat else "") + "manifest.json", json.dumps({
                    "manifestVersion": 2, "type": "application",
                    "application": {"name": "pebble-app.bin", "size": len(data),
                                    "sdk_version": {"major": sdk[0], "minor": sdk[1]}},
                    "resources": {"name": "app_resources.pbpack", "size": 176668}}))
        for path, data in (extra or {}).items():
            z.writestr(path, data)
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
    old_ai = {"versionLabel": "1.0.0", "targetPlatforms": ["emery", "flint"],
              "capabilities": ["health", "configurable"], "appKeys": {"A": 1, "B": 2, "C": 3}}
    new_ai = dict(old_ai, manifestVersion=2, usesPermissions=["Health"])
    one_ai = dict(old_ai, manifestVersion=1)
    files = {
        "old.pbw": _pbw({"emery/pebble-app.bin": old_e, "flint/pebble-app.bin": old_f}, old_ai),
        "new.pbw": _pbw({"emery/pebble-app.bin": new_e, "flint/pebble-app.bin": new_e}, new_ai),
        "one.pbw": _pbw({"emery/pebble-app.bin": new_e}, one_ai),
        "big.pbw": _pbw({"emery/pebble-app.bin": big_e}, new_ai),
        "n6f.pbw": _pbw({"emery/pebble-app.bin": _header((0x10, 0x01), (5, 0x6f))}, one_ai),
        "nover.pbw": _pbw({"emery/pebble-app.bin": new_e},
                          {k: v for k, v in one_ai.items() if k != "versionLabel"}),
        **{"v%s.pbw" % v: _pbw({"emery/pebble-app.bin": new_e}, dict(one_ai, versionLabel=v))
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
      e["manifest_json"]["binary_size"] == len(old_e) and e["manifest_json"]["resources_size"] == 176668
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
    t("manifest.json assente: non fatale", info("nomanifest.pbw")["binaries"][0]["manifest_json"] is None)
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
    t("rc 1: legacy rifiuta true", run("--expect-manifest", "legacy", "bool.pbw")[0] == 1)
    t("rc 1: --expect-sdk su ogni binario (worker 5.107)", run("--expect-sdk", "5.106", "worker.pbw")[0] == 1)
    # release dalla 1.1.0 (D170): SDK 4.44, manifest 1; un SDK futuro (timbro 0x6f) deve essere rifiutato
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
      rc == 1 and "versionLabel 1.0.0, atteso 1.1.0" in txt and "esito: 1 attese non rispettate" in txt)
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
    for bad in ("nozip.pbw", "noappinfo.pbw", "badjson.pbw", "nobin.pbw", "magic.pbw", "short.pbw", "shortwide.pbw"):
        rc, txt = run(bad)
        t("rc 2: %s illeggibile" % bad, rc == 2 and "ERRORE" in txt)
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
    rc, txt = run("old.pbw")
    t("testo: righe attese", rc == 0 and "emery app: struct 0x10.0x00, SDK 5.0x6a (5.106), firmware minimo 4.32.0" in txt
      and "manifestVersion assente (legacy)" in txt and "esito: ok" in txt)

    print("pbw_info selftest: %d ok, %d falliti" % (ok, fail), file=out)
    return EXIT_OK if fail == 0 else EXIT_ATTESA


if __name__ == "__main__":
    sys.exit(main())
