#!/usr/bin/env python3
r"""photo_prep.py — v1 (S2, 27/08/2026): prepara le foto della watchface Galleria.

Produce i formati raw definiti in apps/galleria/src/c/photo_codec.h; di serie i primi due, il terzo
solo se chiesto con --formats:
  raw6   emery 200x228, 4 px -> 3 B (indice 0..63 = r2<<4|g2<<2|b2), riga 150 B, 34.200 B
  raw1   flint 144x168, 1BitPalette MSB-first (1 = bianco), riga 18 B, 3.024 B
  raw6r  gabbro 260x260 rotondo (S21, docs/design/galleria-s21-round2.md §3): gli stessi gruppi da 3 B
         del raw6, ma di ogni riga le sole colonne dentro il cerchio (tools/round_geom.py), 40.680 B

raw6r (D226): ritaglio QUADRATO dentro il rettangolo chiesto (non dentro quello di emery), poi la stessa
catena del raw6 sull'INTERO quadrato 260x260 e solo alla fine l'impacchettamento delle colonne
memorizzate. Mai mascherare prima del dithering: cambierebbero i pixel visibili e il CRC. I 680 pixel
memorizzati ma invisibili tengono il valore vero del dithering.

La pipeline è la trascrizione FEDELE di quella JavaScript di
docs/ricerca/galleria/05-colore-quantizzazione.md §1.3–1.5 e §2 (la pagina di configurazione di
S6 dovrà produrre lo STESSO raw6 dalla stessa immagine 200x228): stesso fixed point x16, stesso
serpentine, stessi pesi 7/3/5/1 con >>4 (floor, come >> in JS), stesso clamp 0..4080, stessa
q(v) = min(3, (v + 42) // 85), stessa LUT 32^3 per lo spazio "sunlight".
Gli arrotondamenti che in JS sono Math.round (che arrotonda .5 verso +inf, non al pari come round()
di Python) passano da _jsround(): non usare round() nei punti della pipeline.

Dipendenze: solo stdlib + round_geom.py (qui accanto) + Pillow (12.1.1; --selftest e --fixture ne
fanno a meno). Niente numpy: i loop sono in Python puro su liste piatte
di interi: ~0,2 s per foto (45.600 px), +0,2 s una volta sola per la LUT di --sunlight.

Uso tipico:
  python3 tools/photo_prep.py --out apps/galleria/resources/photos --name demo_1 \
          --preview --preview-dir /tmp/prep --stats foto.jpg
  python3 tools/photo_prep.py --stats --band-h 228,168 foto.jpg   # fascia = schermo intero (layout B)
  python3 tools/photo_prep.py --formats raw6r --crop X,Y,L,L --stats foto.jpg   # solo <nome>.raw6r

--stats prevede il colore del testo sulla sola fascia dinamica del layout A (106 px su emery,
76 su flint) e, sotto, sulla STESSA fascia ancorata al fondo dello schermo (S14/D136 «Ora in
basso»: y 122..227 su emery, 92..167 su flint). Per gli altri casi la fascia si passa con
--band-h EMERY[,FLINT[,TONDO]]: 228,168 = layout B a tutto schermo, 78,52 = riga singola sotto Quick
View, 110 = layout A con content size ExtraLarge (solo emery: senza gli altri valori flint resta a 76 e
il tondo a 102). Sul tondo contano SOLO i pixel visibili, sulla griglia di luma_compute_raw6r: una riga
su due da y0 e le colonne PARI fra min_x e 259 - min_x; 106,76,260 = schermo intero. Le sue fasce (S22/D248)
non partono dal bordo: y 47..148 «Ora in alto», 108..209 «Ora in basso» (testo grande: 106,76,106).
  python3 tools/photo_prep.py --fixture apps/galleria/test/fixtures   # fixture del test C
  python3 tools/photo_prep.py --selftest                              # autotest (make pyselftest)
"""

import argparse
import hashlib
import math
import os
import re
import sys
import time
import zlib

import round_geom as rg     # geometria del cerchio 260x260; test_cards.py copia i due file insieme

# ---------------------------------------------------------------- costanti ---

TOOL_VERSION = 'v1'         # citata in rt_meta.h al posto della data (output riproducibile)

EMERY_W, EMERY_H = 200, 228
FLINT_W, FLINT_H = 144, 168
RAW6_BYTES = 34200          # photo_codec.h: RAW6_ROW_BYTES(150) * RAW6_H(228)
RAW1_BYTES = 3024           # photo_codec.h: RAW1_ROW_BYTES(18)  * RAW1_H(168)
EMERY_BAND_H = 106          # fascia dinamica del layout A: default di --band-h (design galleria §3.1)
FLINT_BAND_H = 76           # idem su flint (§3.3); altre fasce: --band-h 228,168 / 78,52 / 110
ROUND_BAND_H = 102          # idem su gabbro (S22/D248, ui_time_rnd.h: 147 + 2 - 47); 106 con il testo grande
ROUND_BAND_TOP = 47         # RND_TOP: prima riga della fascia di «Ora in alto» sul tondo
ROUND_BOTTOM_PAD = 3        # RND_BOTTOM_PAD: «Ora in basso» sta 3 righe sopra lo specchio esatto

FORMATS = ('raw6', 'raw1', 'raw6r')     # estensioni dei file, nell'ordine in cui si scrivono
DEFAULT_FORMATS = ('raw6', 'raw1')      # il raw6r solo su richiesta (specifica S21 §6)

# Resa reale dei 64 colori sul pannello ("sunlight correction"), copiata dal dict `mapping` di
# _correct_colours in pebble_tool/commands/screenshot.py: è esattamente ciò che si vede in un
# `pebble screenshot`. Indice = (r//85)<<4 | (g//85)<<2 | b//85, cioè GColor8 & 0x3F.
SUN_RGB = (
    (  0,  0,  0), (  0, 30, 65), (  0, 67,135), (  0,104,202),
    ( 43, 74, 44), ( 39, 81, 79), ( 22, 99,141), (  0,125,206),
    ( 94,152, 96), ( 92,155,114), ( 87,165,162), ( 76,180,219),
    (142,227,145), (142,230,158), (138,235,192), (132,245,241),
    ( 74, 22, 27), ( 72, 39, 72), ( 64, 72,138), ( 47,107,204),
    ( 86, 78, 54), ( 84, 84, 84), ( 79,103,144), ( 65,128,208),
    (117,154,100), (117,157,118), (113,166,164), (105,181,221),
    (158,229,148), (157,231,160), (155,236,194), (149,246,242),
    (153, 53, 63), (152, 62, 90), (149, 86,148), (143,116,210),
    (157, 91, 77), (157, 96,100), (154,112,153), (149,135,213),
    (175,160,114), (174,163,130), (171,171,171), (167,186,226),
    (201,232,157), (201,234,167), (199,240,200), (195,249,247),
    (227, 84, 98), (226, 88,116), (225,106,163), (222,131,220),
    (230,110,107), (230,114,124), (227,127,167), (225,148,223),
    (241,170,134), (241,173,147), (239,181,184), (236,195,235),
    (255,238,171), (255,241,181), (255,246,211), (255,255,255),
)

# Palette RGB222 "cruda" (i valori che il firmware vede davvero): 0/85/170/255 esatti.
PAL_RGB = tuple((((k >> 4) & 3) * 85, ((k >> 2) & 3) * 85, (k & 3) * 85) for k in range(64))

# CRC32 della LUT 32^3 costruita da build_sun_lut(): verificato nel --selftest.
SUN_LUT_CRC32 = 0x48CBD990

LUMA_Y_WHITE_BAD = 77       # luma.h: Y > 77 -> testo bianco sotto 3:1
LUMA_Y_BLACK_BAD = 25       # luma.h: Y < 25 -> testo nero sotto 3:1
LUMA_Y_CROSSOVER = 46       # luma.h: parita' di contrasto bianco/nero
LUMA_HALO_PCT = 15          # luma.h: dal 15 % di pixel in conflitto in su -> contorno (D140)

# Fixture del test C (rt = round trip), vedi --fixture.
RT_W, RT_H = 40, 12
RT1_W, RT1_H = 24, 8

# Valori attesi del raw6r (S21), verificati nel --selftest. I primi due sono anche nel test C (RTR_* di
# rt_meta.h): foto sintetica dell'LCG, payload e pixel visibili espansi. Gli altri: gradiente 260x260, FS.
RTR_CRC32_EXPECTED = 0x05F64C73
RTR_VISIBLE_CRC32_EXPECTED = 0xF6AFB7CD
RTR_FS_RAW_CRC32 = 0xB0E02306
RTR_FS_SUN_CRC32 = 0x043351E5


def _srgb_to_linear(c):
    """Canale sRGB 0..255 -> lineare 0..1 (WCAG)."""
    v = c / 255.0
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def _build_lum_sun():
    """Y percettiva (0..255) della resa sunlight dei 64 colori: la tabella LUMA_SUN di luma.c."""
    out = []
    for r, g, b in SUN_RGB:
        y = 0.2126 * _srgb_to_linear(r) + 0.7152 * _srgb_to_linear(g) + 0.0722 * _srgb_to_linear(b)
        out.append(int(round(255.0 * y)))
    return tuple(out)


LUM_SUN = _build_lum_sun()

# Valore atteso (deve coincidere con LUMA_SUN[] di src/c/luma.c): controllato nel --selftest.
LUM_SUN_EXPECTED = (
    0, 3, 15, 36, 14, 18, 28, 49, 65, 69, 80, 100, 160, 165, 175, 195,
    5, 8, 19, 39, 20, 23, 34, 54, 71, 74, 85, 105, 167, 170, 181, 201,
    25, 28, 39, 59, 39, 42, 53, 73, 90, 94, 104, 125, 185, 189, 201, 219,
    60, 62, 74, 94, 74, 77, 87, 108, 125, 129, 140, 160, 218, 223, 234, 255,
)


# ------------------------------------------------------------- primitive ----

def _jsround(x):
    """Math.round di JS: .5 arrotondato verso +infinito (round() di Python arrotonda al pari)."""
    return math.floor(x + 0.5)


def tone_lut(gamma=1.0, lift=0.0):
    """LUT di tono per il MiP (§1.3): t[i] = round(255 * (min(1, lift + (1-lift)*i/255))^gamma).
    gamma 1.0 e lift 0.0 danno l'identità."""
    return [_jsround(255.0 * math.pow(min(1.0, lift + (1.0 - lift) * i / 255.0), gamma))
            for i in range(256)]


def pack6(idx, npix=None):
    """Indici 0..63 -> raw6 (§1.5): 4 px -> 3 B MSB-first. Un ultimo gruppo incompleto viene
    completato con 0 (come raw6_pack di photo_codec.c)."""
    if npix is None:
        npix = len(idx)
    out = bytearray(((npix + 3) // 4) * 3)
    o = 0
    for i in range(0, npix, 4):
        a = idx[i] & 63
        b = idx[i + 1] & 63 if i + 1 < npix else 0
        c = idx[i + 2] & 63 if i + 2 < npix else 0
        d = idx[i + 3] & 63 if i + 3 < npix else 0
        out[o] = (a << 2) | (b >> 4)
        out[o + 1] = ((b & 15) << 4) | (c >> 2)
        out[o + 2] = ((c & 3) << 6) | d
        o += 3
    return bytes(out)


def unpack6(data, npix):
    """Inverso di pack6 (serve solo al --selftest e come riferimento di raw6_unpack)."""
    out = bytearray(npix)
    i = 0
    for o in range(0, (npix + 3) // 4 * 3, 3):
        b0, b1, b2 = data[o], data[o + 1], data[o + 2]
        quad = (b0 >> 2, ((b0 & 3) << 4) | (b1 >> 4), ((b1 & 15) << 2) | (b2 >> 6), b2 & 63)
        for v in quad:
            if i < npix:
                out[i] = v
                i += 1
    return bytes(out)


def pack6r(idx):
    """Indici 0..63 di un quadrato 260x260 -> raw6r: riga per riga pack6 delle sole colonne memorizzate."""
    if len(idx) != rg.SIDE * rg.SIDE:
        raise ValueError('pack6r: %d indici invece di %d' % (len(idx), rg.SIDE * rg.SIDE))
    out = bytearray()
    for y in range(rg.SIDE):
        cols = rg.stored_range(y)
        row = y * rg.SIDE
        out += pack6(idx[row + cols[0]:row + cols[-1] + 1])
    return bytes(out)


def unpack6r(data):
    """Inverso di pack6r: 67.600 indici, 0 dove il formato non memorizza nulla."""
    if len(data) != rg.BYTES:
        raise ValueError('unpack6r: %d byte invece di %d' % (len(data), rg.BYTES))
    out = bytearray(rg.SIDE * rg.SIDE)
    for y in range(rg.SIDE):
        cols = rg.stored_range(y)
        row = y * rg.SIDE
        out[row + cols[0]:row + cols[-1] + 1] = unpack6(data[rg.row_offset(y):rg.row_offset(y + 1)], len(cols))
    return bytes(out)


def visible_indices(idx):
    """I 53.560 indici visibili di un quadrato 260x260, riga per riga da min_x a max_x."""
    out = bytearray()
    for y in range(rg.SIDE):
        row = y * rg.SIDE
        out += idx[row + rg.min_x(y):row + rg.max_x(y) + 1]
    return bytes(out)


def pack1(bits, w, h):
    """Pixel 0/1 -> raw1: 1BitPalette MSB-first, pixel x nel bit 0x80 >> (x & 7) del byte x//8,
    riga (w+7)//8 byte, 1 = bianco (design §4.4). NON è il packing LSB-first di
    GBitmapFormat1Bit."""
    stride = (w + 7) // 8
    out = bytearray(stride * h)
    for y in range(h):
        base = y * stride
        row = y * w
        for x in range(w):
            if bits[row + x]:
                out[base + (x >> 3)] |= 0x80 >> (x & 7)
    return bytes(out)


def build_sun_lut():
    """LUT 32x32x32 (§1.4): per ogni colore a 5 bit per canale l'indice di palette la cui RESA
    è più vicina. Aritmetica in double come nel JS di riferimento (R = r * 255 / 31): due celle su
    32.768 sono pareggi che l'aritmetica intera romperebbe in modo diverso."""
    lut = bytearray(32768)
    sun = SUN_RGB
    for r in range(32):
        rr = r * 255 / 31
        base_r = r << 10
        for g in range(32):
            gg = g * 255 / 31
            base_g = base_r | (g << 5)
            for b in range(32):
                bb = b * 255 / 31
                best, bd = 0, 1e12
                for k in range(64):
                    p = sun[k]
                    dr = p[0] - rr
                    dg = p[1] - gg
                    db = p[2] - bb
                    d = dr * dr + dg * dg + db * db
                    if d < bd:
                        bd = d
                        best = k
                lut[base_g | b] = best
    return bytes(lut)


_SUN_LUT_CACHE = None


def sun_lut():
    """La LUT 32^3 costruita una volta sola (0,2 s)."""
    global _SUN_LUT_CACHE
    if _SUN_LUT_CACHE is None:
        _SUN_LUT_CACHE = build_sun_lut()
    return _SUN_LUT_CACHE


def _quant_raw(r, g, b):
    """Colore di palette più vicino in RGB: per canale, nessuna ricerca (§1.4)."""
    qr = 3 if r + 42 >= 255 else (r + 42) // 85
    qg = 3 if g + 42 >= 255 else (g + 42) // 85
    qb = 3 if b + 42 >= 255 else (b + 42) // 85
    return (qr << 4) | (qg << 2) | qb


# --------------------------------------------------------- dithering 64 ----

def dither_fs(px, w, h, lut=None):
    """Floyd-Steinberg serpentine, fixed point x16, errore su due righe (§1.4).
    px = byte RGB piatti (w*h*3). lut = None -> quantizzazione nello spazio RGB crudo;
    altrimenti LUT 32^3 e diffusione dell'errore rispetto alla RESA (--sunlight)."""
    idx = bytearray(w * h)
    tgt = SUN_RGB if lut is not None else PAL_RGB
    cur = [0] * ((w + 2) * 3)
    nxt = [0] * ((w + 2) * 3)
    for y in range(h):
        ltr = (y & 1) == 0
        d = 1 if ltr else -1
        row = y * w
        for i in range(w):
            x = i if ltr else w - 1 - i
            p = (row + x) * 3
            e = (x + 1) * 3
            r = px[p] * 16 + cur[e]
            g = px[p + 1] * 16 + cur[e + 1]
            b = px[p + 2] * 16 + cur[e + 2]
            if r < 0:
                r = 0
            elif r > 4080:
                r = 4080
            if g < 0:
                g = 0
            elif g > 4080:
                g = 4080
            if b < 0:
                b = 0
            elif b > 4080:
                b = 4080
            rr = r >> 4
            gg = g >> 4
            bb = b >> 4
            if lut is not None:
                k = lut[((rr >> 3) << 10) | ((gg >> 3) << 5) | (bb >> 3)]
            else:
                k = _quant_raw(rr, gg, bb)
            idx[row + x] = k
            t = tgt[k]
            er = r - t[0] * 16
            eg = g - t[1] * 16
            eb = b - t[2] * 16
            a = (x + 1 + d) * 3
            c = (x + 1 - d) * 3
            cur[a] += er * 7 >> 4
            cur[a + 1] += eg * 7 >> 4
            cur[a + 2] += eb * 7 >> 4
            nxt[c] += er * 3 >> 4
            nxt[c + 1] += eg * 3 >> 4
            nxt[c + 2] += eb * 3 >> 4
            nxt[e] += er * 5 >> 4
            nxt[e + 1] += eg * 5 >> 4
            nxt[e + 2] += eb * 5 >> 4
            nxt[a] += er >> 4
            nxt[a + 1] += eg >> 4
            nxt[a + 2] += eb >> 4
        cur, nxt = nxt, cur
        nxt = [0] * ((w + 2) * 3)
    return idx


_BAYER4 = (0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5)


def dither_bayer(px, w, h, lut=None):
    """Bayer 4x4 ordinato (§1.4): pattern regolare, nessuna diffusione. Con lut la soglia si
    applica al colore e la scelta passa dalla LUT della resa."""
    idx = bytearray(w * h)
    for y in range(h):
        row = y * w
        for x in range(w):
            t = ((_BAYER4[((y & 3) << 2) | (x & 3)] + 0.5) / 16 - 0.5) * 85
            p = (row + x) * 3
            if lut is not None:
                v = []
                for c in range(3):
                    q = _jsround(px[p + c] + t)
                    v.append(0 if q < 0 else 255 if q > 255 else q)
                idx[row + x] = lut[((v[0] >> 3) << 10) | ((v[1] >> 3) << 5) | (v[2] >> 3)]
            else:
                q = []
                for c in range(3):
                    n = _jsround((px[p + c] + t) / 85)
                    q.append(0 if n < 0 else 3 if n > 3 else n)
                idx[row + x] = (q[0] << 4) | (q[1] << 2) | q[2]
    return idx


def dither_none(px, w, h, lut=None):
    """Nessun dithering: colore più vicino pixel per pixel (posterizza, ma comprime bene)."""
    idx = bytearray(w * h)
    for i in range(w * h):
        p = i * 3
        r, g, b = px[p], px[p + 1], px[p + 2]
        if lut is not None:
            idx[i] = lut[((r >> 3) << 10) | ((g >> 3) << 5) | (b >> 3)]
        else:
            idx[i] = _quant_raw(r, g, b)
    return idx


def dither_color(px, w, h, mode, lut=None):
    """Il dithering a 64 colori scelto con --dither: lo stesso per raw6 e raw6r."""
    fn = {'fs': dither_fs, 'bayer': dither_bayer, 'none': dither_none}[mode]
    return fn(px, w, h, lut)


# ----------------------------------------------------------- dithering 1 ----

def to_gray16(px, w, h, tone):
    """Grigio Rec.709 intero ((54R + 183G + 19B) >> 8, i pesi sommano a 256), LUT di tono, x16
    (§2)."""
    g = [0] * (w * h)
    for i in range(w * h):
        p = i * 3
        g[i] = tone[(54 * px[p] + 183 * px[p + 1] + 19 * px[p + 2]) >> 8] * 16
    return g


def dither1_fs(g, w, h):
    """Floyd-Steinberg serpentine a 1 bit, fixed point x16, soglia 2048 (§2). g è modificata."""
    bits = bytearray(w * h)
    for y in range(h):
        ltr = (y & 1) == 0
        d = 1 if ltr else -1
        row = y * w
        nrow = row + w
        for i in range(w):
            x = i if ltr else w - 1 - i
            k = row + x
            v = g[k]
            if v >= 2048:
                bits[k] = 1
                e = v - 4080
            else:
                e = v
            xa = x + d
            xc = x - d
            if 0 <= xa < w:
                g[row + xa] += e * 7 >> 4
            if y + 1 < h:
                if 0 <= xc < w:
                    g[nrow + xc] += e * 3 >> 4
                g[nrow + x] += e * 5 >> 4
                if 0 <= xa < w:
                    g[nrow + xa] += e >> 4
    return bits


_ATKINSON = ((1, 0), (2, 0), (-1, 1), (0, 1), (1, 1), (0, 2))


def dither1_atkinson(g, w, h):
    """Atkinson a 1 bit: stessi 6 vicini con peso 1/8 ciascuno (§2), più contrasto delle FS.
    Serpentine come le FS (dx specchiato quando si va da destra a sinistra)."""
    bits = bytearray(w * h)
    for y in range(h):
        ltr = (y & 1) == 0
        d = 1 if ltr else -1
        row = y * w
        for i in range(w):
            x = i if ltr else w - 1 - i
            k = row + x
            v = g[k]
            if v >= 2048:
                bits[k] = 1
                e = v - 4080
            else:
                e = v
            e8 = e >> 3
            for dx, dy in _ATKINSON:
                xx = x + dx * d
                yy = y + dy
                if 0 <= xx < w and yy < h:
                    g[yy * w + xx] += e8
    return bits


def dither1_none(g, w, h):
    """Sola soglia a 2048: nessuna diffusione dell'errore."""
    bits = bytearray(w * h)
    for i in range(w * h):
        if g[i] >= 2048:
            bits[i] = 1
    return bits


# --------------------------------------------------------------- ritagli ----

def fit_rect(sw, sh, aw, ah):
    """Rettangolo più grande con rapporto aw:ah che sta in sw x sh (si riduce il lato lungo)."""
    if sw * ah >= sh * aw:
        h = sh
        w = sh * aw // ah
    else:
        w = sw
        h = sw * ah // aw
    return max(1, min(w, sw)), max(1, min(h, sh))


def crop_rect(sw, sh, arg, aw=EMERY_W, ah=EMERY_H):
    """Rettangolo di crop con rapporto aw:ah (di serie quello di emery, 200:228). arg = None ->
    centrato e più grande possibile; arg = (X, Y, W, H) in pixel sorgente -> ritagliato
    all'immagine, rapporto forzato riducendo il lato lungo e ricentrato dentro il rettangolo chiesto."""
    if arg is None:
        w, h = fit_rect(sw, sh, aw, ah)
        return (sw - w) // 2, (sh - h) // 2, w, h
    x, y, w, h = arg
    x = max(0, min(x, sw - 1))
    y = max(0, min(y, sh - 1))
    w = max(1, min(w, sw - x))
    h = max(1, min(h, sh - y))
    fw, fh = fit_rect(w, h, aw, ah)
    return x + (w - fw) // 2, y + (h - fh) // 2, fw, fh


def round_rect(sw, sh, arg):
    """Quadrato di crop per gabbro, preso dal rettangolo CHIESTO: dentro quello di emery (200:228)
    si perderebbe il 12 % dell'altezza."""
    return crop_rect(sw, sh, arg, 1, 1)


def flint_rect(rect):
    """Sotto-rettangolo centrato con rapporto 144:168 dentro il rettangolo di crop di emery."""
    x, y, w, h = rect
    fw, fh = fit_rect(w, h, FLINT_W, FLINT_H)
    return x + (w - fw) // 2, y + (h - fh) // 2, fw, fh


# ----------------------------------------------------------------- stats ----

def stats_emery(idx, w, band_h, y0=0):
    """Previsione del colore del testo con la regola di luma.h (campionamento 1 px su 2 dalla
    riga y0: 0 = fascia in alto, 122 = fascia in basso di D136)."""
    tot = nw = nb = acc = 0
    for y in range(y0, y0 + band_h, 2):
        row = y * w
        for x in range(0, w, 2):
            yy = LUM_SUN[idx[row + x]]
            acc += yy
            tot += 1
            if yy > LUMA_Y_WHITE_BAD:
                nw += 1
            elif yy < LUMA_Y_BLACK_BAD:
                nb += 1
    return _decide(nw, nb, acc // tot if tot else 0, tot, halo_always=False)


def stats_flint(bits, w, band_h, y0=0):
    """Come stats_emery ma su 1 bit: bad_white = % pixel bianchi, bad_black = % neri, halo sempre."""
    tot = nw = 0
    for y in range(y0, y0 + band_h, 2):
        row = y * w
        for x in range(0, w, 2):
            nw += bits[row + x]
            tot += 1
    nb = tot - nw
    return _decide(nw, nb, nw * 255 // tot if tot else 0, tot, halo_always=True)


def stats_round(idx, band_h, y0=0):
    """Come stats_emery su un quadrato 260x260, contando i soli pixel visibili: la griglia di
    luma_compute_raw6r con band.x = 0 (righe y0, y0+2, ...; colonne pari fra min_x e 259 - min_x)."""
    tot = nw = nb = acc = 0
    for y in range(y0, min(y0 + band_h, rg.SIDE), 2):
        row = y * rg.SIDE
        for x in range((rg.min_x(y) + 1) & ~1, rg.max_x(y) + 1, 2):
            yy = LUM_SUN[idx[row + x]]
            acc += yy
            tot += 1
            if yy > LUMA_Y_WHITE_BAD:
                nw += 1
            elif yy < LUMA_Y_BLACK_BAD:
                nb += 1
    return _decide(nw, nb, acc // tot if tot else 0, tot, halo_always=False)


def _decide(nw, nb, mean, tot, halo_always):
    """bad_white/bad_black in percentuale intera come in C; bianco se bad_white < bad_black,
    a parita' se Y medio < 46 (luma.h, nessuna isteresi: previsione a freddo). Contorno dal 15 %
    di pixel in conflitto in su (D140: >=, come luma.c e preview.js)."""
    bad_white = nw * 100 // tot if tot else 0
    bad_black = nb * 100 // tot if tot else 0
    if bad_white != bad_black:
        white = bad_white < bad_black
    else:
        white = mean < LUMA_Y_CROSSOVER
    bad_pct = bad_white if white else bad_black
    return {'bad_white': bad_white, 'bad_black': bad_black, 'mean': mean, 'samples': tot,
            'white': white, 'bad_pct': bad_pct, 'halo': halo_always or bad_pct >= LUMA_HALO_PCT}


def stats_rows(band_e, band_f):
    """Righe che --stats deve stampare: [(piattaforma, y0)].

    Prima la fascia in alto (y0 = 0) di tutte e due le piattaforme, poi la STESSA fascia ancorata
    al fondo (D136 «Ora in basso»), decisa PER PIATTAFORMA: la riga in basso c'e' solo dove resta
    spazio sotto la fascia. Con --band-h misto (228,76) emery e' gia' tutto lo schermo e la seconda
    riga e' solo di flint; con 228,168 non ce ne sono.
    """
    rows = [('emery', 0), ('flint', 0)]
    if EMERY_H - band_e > 0:
        rows.append(('emery', EMERY_H - band_e))
    if FLINT_H - band_f > 0:
        rows.append(('flint', FLINT_H - band_f))
    return rows


def round_stats_rows(band_r):
    """Le y0 delle righe di --stats sul tondo, come prv_round_pick (ui_time_rnd.h): «Ora in alto» comincia alla riga 47,
    «Ora in basso» a 260 - 3 - 47 - fascia (108 con 102 righe, 104 con 106). Una fascia che non ci sta due volte (oltre
    163 righe) da' una riga sola; 260 = tutto lo schermo, «Ora grande»."""
    low = rg.SIDE - ROUND_BOTTOM_PAD - ROUND_BAND_TOP - band_r
    if low < ROUND_BAND_TOP:
        return [min(ROUND_BAND_TOP, rg.SIDE - band_r)]
    return [ROUND_BAND_TOP, low] if low > ROUND_BAND_TOP else [ROUND_BAND_TOP]


# ----------------------------------------------------------- utilità I/O ----

def _it(n):
    """Numero con il punto come separatore delle migliaia."""
    return '{:,}'.format(n).replace(',', '.')


def _pct(n, tot):
    return 100.0 * n / tot if tot else 0.0


def _write(path, data):
    with open(path, 'wb') as f:
        f.write(data)
    return len(data)


def _safe_name(path):
    base = os.path.splitext(os.path.basename(path))[0]
    return ''.join(c if (c.isalnum() or c in '._-') else '_' for c in base) or 'foto'


def output_names(paths, forced=None, formats=DEFAULT_FORMATS):
    """(nomi, errore): nome base di uscita per ogni input. Errore se due input darebbero gli
    stessi file (finirebbero sovrascritti in silenzio), cfr. --name con più input."""
    names = [forced if forced else _safe_name(p) for p in paths]
    visti = {}
    for path, name in zip(paths, names):
        if name in visti:
            return names, ('ERRORE: "%s" e "%s" scriverebbero gli stessi %s: '
                           'rinomina un input, oppure elaborali uno alla volta con --name'
                           % (visti[name], path, '/'.join('%s.%s' % (name, f) for f in formats)))
        visti[name] = path
    return names, None


def validate_ranges(gamma, lift):
    """Messaggio d'errore per gamma/lift fuori intervallo, o None. Condizioni scritte in
    negativo apposta: con `gamma <= 0` un NaN passerebbe (ogni confronto con NaN è falso) e
    schianterebbe più avanti in _jsround()."""
    if not 0.0 <= lift <= 1.0:
        return 'ERRORE: --lift deve stare fra 0 e 1'
    if not gamma > 0.0:
        return 'ERRORE: --gamma deve essere positivo'
    return None


def _preview_emery(idx, path):
    from PIL import Image
    px = bytearray(EMERY_W * EMERY_H * 3)
    for i, k in enumerate(idx):
        r, g, b = SUN_RGB[k]
        px[i * 3] = r
        px[i * 3 + 1] = g
        px[i * 3 + 2] = b
    img = Image.frombytes('RGB', (EMERY_W, EMERY_H), bytes(px))
    img.resize((EMERY_W * 2, EMERY_H * 2), Image.Resampling.NEAREST).save(path)


def _preview_flint(bits, path):
    from PIL import Image
    img = Image.frombytes('L', (FLINT_W, FLINT_H), bytes(255 if b else 0 for b in bits))
    img.resize((FLINT_W * 2, FLINT_H * 2), Image.Resampling.NEAREST).save(path)


def _preview_round(idx, path):
    """Il quadrato 260x260 x2: dentro il cerchio la resa del pannello, fuori gli stessi pixel a un
    quarto della luce. Il bordo è quello della tabella, non un'ellisse disegnata."""
    from PIL import Image
    px = bytearray(rg.SIDE * rg.SIDE * 3)
    p = 0
    for y in range(rg.SIDE):
        a, b = rg.min_x(y), rg.max_x(y)
        for x in range(rg.SIDE):
            rgb = SUN_RGB[idx[y * rg.SIDE + x]]
            px[p:p + 3] = bytes(rgb) if a <= x <= b else bytes(c // 4 for c in rgb)
            p += 3
    img = Image.frombytes('RGB', (rg.SIDE, rg.SIDE), bytes(px))
    img.resize((rg.SIDE * 2, rg.SIDE * 2), Image.Resampling.NEAREST).save(path)


# -------------------------------------------------------------- pipeline ----

def process(path, name, args):
    """Converte una foto: scrive un <name>.<formato> per ogni voce di --formats (+ anteprime e .idx)
    e stampa il resoconto."""
    from PIL import Image, ImageOps
    t0 = time.time()
    formats = getattr(args, 'formats', None) or DEFAULT_FORMATS
    do6, do1, do6r = (f in formats for f in FORMATS)
    src = Image.open(path)
    src = ImageOps.exif_transpose(src) or src
    src = src.convert('RGB')
    sw, sh = src.size

    rect = crop_rect(sw, sh, args.crop)
    frect = flint_rect(rect)
    rrect = round_rect(sw, sh, args.crop)
    tone = bytes(tone_lut(args.gamma, args.lift))
    lut = sun_lut() if args.sunlight else None

    def scaled(rc, w, h):
        """Pixel RGB del ritaglio rc portato a w x h con LANCZOS."""
        im = src.crop((rc[0], rc[1], rc[0] + rc[2], rc[1] + rc[3]))
        return im.resize((w, h), Image.Resampling.LANCZOS).tobytes()

    out = []                # (formato, byte del file, lunghezza attesa)
    if do6:                 # emery: crop -> 200x228 LANCZOS -> LUT di tono per canale -> dithering -> pack6
        idx = dither_color(scaled(rect, EMERY_W, EMERY_H).translate(tone), EMERY_W, EMERY_H,
                           args.dither, lut)
        raw6 = pack6(idx)
        out.append(('raw6', raw6, RAW6_BYTES))
    if do1:                 # flint: sotto-rettangolo 144:168 -> 144x168 LANCZOS -> grigio + tono -> 1 bit -> pack1
        gray = to_gray16(scaled(frect, FLINT_W, FLINT_H), FLINT_W, FLINT_H, tone)
        if args.bw_dither == 'fs':
            bits = dither1_fs(gray, FLINT_W, FLINT_H)
        elif args.bw_dither == 'atkinson':
            bits = dither1_atkinson(gray, FLINT_W, FLINT_H)
        else:
            bits = dither1_none(gray, FLINT_W, FLINT_H)
        raw1 = pack1(bits, FLINT_W, FLINT_H)
        out.append(('raw1', raw1, RAW1_BYTES))
    if do6r:                # gabbro: quadrato -> 260x260 LANCZOS -> tono e dithering sull'INTERO quadrato -> pack6r
        ridx = dither_color(scaled(rrect, rg.SIDE, rg.SIDE).translate(tone), rg.SIDE, rg.SIDE,
                            args.dither, lut)
        raw6r = pack6r(ridx)
        out.append(('raw6r', raw6r, rg.BYTES))

    os.makedirs(args.out, exist_ok=True)
    for ext, data, expected in out:
        if len(data) != expected:
            print('ERRORE: %s.%s di %d byte (attesi %d)' % (name, ext, len(data), expected))
            return False
        _write(os.path.join(args.out, '%s.%s' % (name, ext)), data)
    if args.emit_idx:
        if do6:
            _write(os.path.join(args.out, name + '.idx'), bytes(idx))
        if do6r:
            # estensione sua: "foto_round.idx" sarebbe anche l'indice emery di un input foto_round
            _write(os.path.join(args.out, name + '.ridx'), bytes(ridx))

    crops = [(p, r) for p, r, wanted in (('emery', rect, do6), ('flint', frect, do1), ('round', rrect, do6r))
             if wanted]
    print('%s  <-  %s  (%dx%d)' % (name, path, sw, sh))
    print('  crop %s   gamma %.2f  lift %.2f  spazio %s'
          % ('   '.join('%s %d,%d %dx%d' % ((p,) + tuple(r)) for p, r in crops),
             args.gamma, args.lift, 'sunlight' if args.sunlight else 'raw'))
    if do6:
        print('  emery  %-14s %s B  CRC32 0x%08X  dither %-8s colori usati %d/64'
              % (name + '.raw6', _it(len(raw6)), zlib.crc32(raw6), args.dither, len(set(idx))))
    if do1:
        print('  flint  %-14s %s B   CRC32 0x%08X  dither %-8s bianchi %.1f %%'
              % (name + '.raw1', _it(len(raw1)), zlib.crc32(raw1), args.bw_dither,
                 _pct(sum(bits), FLINT_W * FLINT_H)))
    if do6r:
        print('  round  %-14s %s B  CRC32 0x%08X  dither %-8s colori usati %d/64 (pixel visibili)'
              % (name + '.raw6r', _it(len(raw6r)), zlib.crc32(raw6r), args.dither,
                 len(set(visible_indices(ridx)))))

    if args.stats:
        band_e, band_f, band_r = getattr(args, 'band_h', None) or (EMERY_BAND_H, FLINT_BAND_H, ROUND_BAND_H)
        # Fascia in alto e, se resta spazio sotto di lei, la stessa fascia ancorata al fondo
        # (D136 «Ora in basso»: y0 = altezza - fascia, 122 su emery e 92 su flint con i default).
        # La seconda riga si decide per piattaforma, vedi stats_rows e round_stats_rows.
        for (plat, y0) in stats_rows(band_e, band_f):
            if plat == 'emery' and do6:
                se = stats_emery(idx, EMERY_W, band_e, y0)
                print('  stats emery fascia y %d..%d (%d campioni): bad_white %d %%  bad_black %d %%  '
                      'Y medio %d  ->  testo %s, contorno %s'
                      % (y0, y0 + band_e - 1, se['samples'], se['bad_white'], se['bad_black'],
                         se['mean'], 'BIANCO' if se['white'] else 'NERO', 'SI' if se['halo'] else 'no'))
            elif plat == 'flint' and do1:
                sf = stats_flint(bits, FLINT_W, band_f, y0)
                print('  stats flint fascia y %d..%d (%d campioni): bianchi %d %%  neri %d %%  '
                      'Y medio %d  ->  testo %s, contorno %s'
                      % (y0, y0 + band_f - 1, sf['samples'], sf['bad_white'], sf['bad_black'],
                         sf['mean'], 'BIANCO' if sf['white'] else 'NERO', 'SI' if sf['halo'] else 'no'))
        for y0 in round_stats_rows(band_r) if do6r else ():
            sr = stats_round(ridx, band_r, y0)
            print('  stats round fascia y %d..%d (%d campioni visibili): bad_white %d %%  bad_black %d %%  '
                  'Y medio %d  ->  testo %s, contorno %s'
                  % (y0, y0 + band_r - 1, sr['samples'], sr['bad_white'], sr['bad_black'],
                     sr['mean'], 'BIANCO' if sr['white'] else 'NERO', 'SI' if sr['halo'] else 'no'))

    if args.preview:
        pdir = args.preview_dir or args.out
        os.makedirs(pdir, exist_ok=True)
        made = []
        for wanted, suffix, draw, pixels in ((do6, '_emery_x2.png', _preview_emery, idx if do6 else None),
                                             (do1, '_flint_x2.png', _preview_flint, bits if do1 else None),
                                             (do6r, '_round_x2.png', _preview_round, ridx if do6r else None)):
            if wanted:
                made.append(os.path.join(pdir, name + suffix))
                draw(pixels, made[-1])
        print('  anteprime  %s' % '   '.join(made))
    print('  %.1f s' % (time.time() - t0))
    return True


# -------------------------------------------------------------- fixture ----

def _lcg_indices(n, seed=1):
    """LCG deterministico condiviso con il test C: un avanzamento per pixel, poi (x >> 16) & 63."""
    x = seed
    out = bytearray(n)
    for i in range(n):
        x = (x * 1103515245 + 12345) & 0x7FFFFFFF
        out[i] = (x >> 16) & 63
    return out


def make_fixture_data():
    """(idx, raw6, bits, raw1) delle fixture di test/fixtures/."""
    npix = RT_W * RT_H
    idx = bytearray(npix)
    for i in range(64):
        idx[i] = i
    idx[64:] = _lcg_indices(npix - 64)
    bits = bytearray(RT1_W * RT1_H)
    for y in range(RT1_H):
        for x in range(RT1_W):
            if y == 0:
                v = 1
            elif y == 1:
                v = 0
            else:
                v = 1 if ((x * 7 + y * 3) % 5) < 2 else 0
            bits[y * RT1_W + x] = v
    return bytes(idx), pack6(idx), bytes(bits), pack1(bits, RT1_W, RT1_H)


def make_round_fixture():
    """(idx, raw6r) della foto rotonda sintetica condivisa con il C: 67.600 indici, tutti dall'LCG con seme 1
    (senza la rampa 0..63 di rt.idx). Nessun file: il test C rifà gli indici e confronta i CRC di rt_meta.h."""
    idx = bytes(_lcg_indices(rg.SIDE * rg.SIDE))
    return idx, pack6r(idx)


def visible_crc(idx):
    """CRC-32 dei 53.560 pixel visibili come GColor8 opachi (0xC0 | indice), riga per riga."""
    return zlib.crc32(bytes(0xC0 | v for v in visible_indices(idx)))


RT_META_TEMPLATE = """\
/* rt_meta.h — metadati delle fixture dei test host di photo_codec.c e round_geom.c. FILE GENERATO: non
 * modificarlo a mano, si rigenera con photo_prep.py %s (dalla radice del repo)
 *   python3 tools/photo_prep.py --fixture apps/galleria/test/fixtures
 * Non contiene la data: rigenerandolo si deve riottenere lo stesso file byte per byte (cmp).
 * I test girano con cwd = apps/galleria/test, quindi i percorsi sono "fixtures/rt.*".
 *
 *  rt.idx   %d×%d = %d indici 0..63, 1 byte per pixel: i primi 64 sono 0..63 in sequenza, così
 *           ogni valore a 6 bit compare almeno una volta nel file; NON però in ogni posizione del
 *           gruppo da 4 (in quei primi 64 la posizione k vede solo i valori congrui a k mod 4).
 *           I restanti vengono da un LCG: sull'intero file ciascuna delle 4 posizioni del gruppo
 *           vede %d..%d valori distinti su 64. LCG: x0 = 1; a ogni pixel
 *           x = (x * 1103515245 + 12345) & 0x7fffffff, idx = (x >> 16) & 63.
 *  rt.raw6  raw6_pack(rt.idx): 4 px → 3 B, b0 = p0<<2|p1>>4, b1 = (p1&15)<<4|p2>>2, b2 = (p2&3)<<6|p3.
 *  rt.bits  %d×%d = %d pixel 0/1, 1 byte per pixel: riga 0 tutta 1, riga 1 tutta 0, poi
 *           bit = ((x*7 + y*3) %% 5) < 2.
 *  rt.raw1  pack1(rt.bits): 1BitPalette MSB-first, pixel x nel bit 0x80 >> (x & 7) del byte x/8,
 *           riga (W+7)/8 = %d B, 1 = bianco.
 *
 *  RTR_*    foto raw6r sintetica del Round 2 (S21), SENZA file: %d×%d indici dall'LCG qui sopra, x0 = 1, un
 *           avanzamento per pixel, riga per riga e senza la rampa iniziale. Il test li rifà, li impacchetta con la
 *           sua tabella (colonne x0(y)..259-x0(y) di ogni riga) e confronta lunghezza e CRC32 del payload;
 *           RTR_VISIBLE_CRC32 è il CRC32 dei %d pixel visibili espansi (0xC0 | idx, da min_x a max_x).
 *
 * I CRC32 sono zlib.crc32 sui byte del file, cioè crc32_update(0, dati, len) di src/c/crc.c. */
#ifndef GALLERIA_RT_META_H
#define GALLERIA_RT_META_H

#define RT_W            %d
#define RT_H            %d
#define RT_RAW6_LEN     %d
#define RT_RAW6_CRC32   0x%08Xu

#define RT1_W           %d
#define RT1_H           %d
#define RT_RAW1_LEN     %d
#define RT_RAW1_CRC32   0x%08Xu

#define RTR_LEN %du
#define RTR_CRC32 0x%08Xu
#define RTR_VISIBLE_CRC32 0x%08Xu

#endif /* GALLERIA_RT_META_H */
"""


def idx_pos_coverage(idx):
    """(min, max) dei valori 0..63 distinti visti da ciascuna delle 4 posizioni del gruppo da 4."""
    counts = [len(set(idx[k::4])) for k in range(4)]
    return min(counts), max(counts)


def render_rt_meta(idx, raw6, raw1, ridx, raw6r):
    """Testo di rt_meta.h. Dipende SOLO dalle fixture: nessuna data, nessun percorso assoluto,
    così `--fixture` in un altro giorno riproduce il file byte per byte (verificabile con cmp)."""
    lo, hi = idx_pos_coverage(idx)
    return RT_META_TEMPLATE % (
        TOOL_VERSION,
        RT_W, RT_H, RT_W * RT_H, lo, hi,
        RT1_W, RT1_H, RT1_W * RT1_H, (RT1_W + 7) // 8,
        rg.SIDE, rg.SIDE, rg.VISIBLE,
        RT_W, RT_H, len(raw6), zlib.crc32(raw6),
        RT1_W, RT1_H, len(raw1), zlib.crc32(raw1),
        len(raw6r), zlib.crc32(raw6r), visible_crc(ridx))


def write_fixtures(dirpath):
    idx, raw6, bits, raw1 = make_fixture_data()
    ridx, raw6r = make_round_fixture()
    os.makedirs(dirpath, exist_ok=True)
    _write(os.path.join(dirpath, 'rt.idx'), idx)
    _write(os.path.join(dirpath, 'rt.raw6'), raw6)
    _write(os.path.join(dirpath, 'rt.bits'), bits)
    _write(os.path.join(dirpath, 'rt.raw1'), raw1)
    with open(os.path.join(dirpath, 'rt_meta.h'), 'w') as f:
        f.write(render_rt_meta(idx, raw6, raw1, ridx, raw6r))
    print('fixture in %s:' % dirpath)
    print('  rt.idx   %5d B  (%dx%d indici 0..63)' % (len(idx), RT_W, RT_H))
    print('  rt.raw6  %5d B  CRC32 0x%08X' % (len(raw6), zlib.crc32(raw6)))
    print('  rt.bits  %5d B  (%dx%d pixel 0/1)' % (len(bits), RT1_W, RT1_H))
    print('  rt.raw1  %5d B  CRC32 0x%08X' % (len(raw1), zlib.crc32(raw1)))
    print('  rt_meta.h        (con la foto rotonda sintetica: %d B, CRC32 0x%08X, visibili 0x%08X)'
          % (len(raw6r), zlib.crc32(raw6r), visible_crc(ridx)))
    return True


# ------------------------------------------------------------- selftest ----

class _T(object):
    """Contatore pass/fail in stile test/test_*.c."""

    def __init__(self):
        self.ok = 0
        self.fail = 0

    def check(self, cond, what):
        if cond:
            self.ok += 1
        else:
            self.fail += 1
            print('FAIL %s' % what)


def selftest():
    t = _T()

    # --- pack6/unpack6: tutti i 64 valori, in ogni posizione del gruppo da 4
    seq = bytes(range(64))
    p = pack6(seq)
    t.check(len(p) == 48, 'pack6(64 px) = 48 B (ha dato %d)' % len(p))
    t.check(unpack6(p, 64) == seq, 'unpack6(pack6(0..63)) identità')
    # vettore calcolato a mano: 0x3F,0x00,0x2A,0x15 -> FC 0A 95
    t.check(pack6(bytes((0x3F, 0x00, 0x2A, 0x15))) == b'\xFC\x0A\x95', 'pack6 vettore a mano')
    t.check(pack6(bytes((0x01, 0x02, 0x03, 0x04))) == b'\x04\x20\xC4', 'pack6 vettore a mano 2')
    lcg = _lcg_indices(480)
    p = pack6(lcg)
    t.check(len(p) == 360, 'pack6(480 px) = 360 B (ha dato %d)' % len(p))
    t.check(unpack6(p, 480) == bytes(lcg), 'unpack6(pack6(LCG 480)) identità')
    t.check(max(lcg) <= 63, 'indici LCG in 0..63')
    # gruppo incompleto completato con 0
    t.check(pack6(bytes((0x3F, 0x3F))) == b'\xFF\xF0\x00', 'pack6 gruppo incompleto')

    # --- pack1: ordine dei bit MSB-first, byte per byte
    one = bytearray(8)
    one[0] = 1
    t.check(pack1(one, 8, 1) == b'\x80', 'pack1 pixel 0 -> bit 0x80')
    one = bytearray(8)
    one[7] = 1
    t.check(pack1(one, 8, 1) == b'\x01', 'pack1 pixel 7 -> bit 0x01')
    row = bytearray(24)
    for x in (0, 1, 8, 15, 16, 23):
        row[x] = 1
    t.check(pack1(row, 24, 1) == b'\xC0\x81\x81', 'pack1 riga 24 px (3 B)')
    two = bytearray(48)
    two[0] = 1
    two[24 + 23] = 1
    t.check(pack1(two, 24, 2) == b'\x80\x00\x00\x00\x00\x01', 'pack1 due righe, stride 3 B')
    _, _, bits, raw1 = make_fixture_data()
    t.check(len(raw1) == 24 and raw1[0:3] == b'\xFF\xFF\xFF' and raw1[3:6] == b'\x00\x00\x00',
            'fixture rt.raw1: riga 0 bianca, riga 1 nera')
    t.check(len(bits) == RT1_W * RT1_H, 'fixture rt.bits = %d B' % (RT1_W * RT1_H))

    # --- rt_meta.h: riproducibile (niente data) e coerente con le fixture
    idx, raw6, _, raw1 = make_fixture_data()
    ridx, raw6r = make_round_fixture()
    meta = render_rt_meta(idx, raw6, raw1, ridx, raw6r)
    t.check(meta == render_rt_meta(idx, raw6, raw1, ridx, raw6r), 'render_rt_meta deterministico')
    t.check(re.search(r'\d{1,2}/\d{1,2}/\d{4}', meta) is None,
            'rt_meta.h non contiene una data (sarebbe un diff spurio a ogni rigenerazione)')
    orig_strftime = time.strftime
    try:      # nessun campo deve venire dall'orologio
        time.strftime = lambda *a, **k: 'DATA-FINTA'
        t.check(render_rt_meta(idx, raw6, raw1, ridx, raw6r) == meta, 'render_rt_meta non usa time.strftime')
    finally:
        time.strftime = orig_strftime
    t.check(('0x%08Xu' % zlib.crc32(raw6)) in meta and ('0x%08Xu' % zlib.crc32(raw1)) in meta,
            'rt_meta.h riporta i CRC32 delle fixture')

    # --- fixture rt.idx: la copertura dichiarata nel commento è quella vera
    t.check(set(idx) == set(range(64)), 'rt.idx: tutti i 64 valori presenti almeno una volta')
    t.check(bytes(idx[:64]) == bytes(range(64)), 'rt.idx: i primi 64 sono 0..63 in sequenza')
    lo, hi = idx_pos_coverage(idx)
    t.check(1 <= lo <= hi <= 64, 'idx_pos_coverage in 1..64 (ha dato %d..%d)' % (lo, hi))
    t.check(hi < 64, 'nessuna posizione del gruppo da 4 vede tutti i 64 valori (max %d)' % hi)
    t.check(('%d..%d valori distinti' % (lo, hi)) in meta,
            'rt_meta.h dichiara la copertura misurata (%d..%d)' % (lo, hi))
    t.check(idx_pos_coverage(bytes(range(64)) * 4) == (16, 16),
            'idx_pos_coverage su 0..63 ripetuto = 16 per posizione')

    # --- output_names: due input con lo stesso basename non si sovrascrivono in silenzio
    names, err = output_names(['a/foto.png', 'b/altra.jpg'])
    t.check(names == ['foto', 'altra'] and err is None, 'output_names: basename distinti')
    names, err = output_names(['a/foto.png', 'b/foto.jpg'])
    t.check(err is not None and 'foto.raw6' in err, 'output_names: collisione rifiutata')
    t.check(output_names(['a/x y.png'])[0] == ['x_y'], 'output_names: caratteri non alfanumerici')
    t.check(output_names(['a/foto.png'], 'demo_1')[0] == ['demo_1'], 'output_names: --name')

    # --- validate_ranges: NaN respinto con un messaggio, non con un traceback
    t.check(validate_ranges(1.0, 0.0) is None, 'validate_ranges: default validi')
    t.check(validate_ranges(2.2, 1.0) is None, 'validate_ranges: gamma 2.2 / lift 1 validi')
    nan = float('nan')
    t.check('gamma' in (validate_ranges(nan, 0.0) or ''), 'validate_ranges: --gamma nan respinto')
    t.check('lift' in (validate_ranges(1.0, nan) or ''), 'validate_ranges: --lift nan respinto')
    t.check(validate_ranges(0.0, 0.0) is not None, 'validate_ranges: --gamma 0 respinto')
    t.check(validate_ranges(-1.0, 0.0) is not None, 'validate_ranges: --gamma negativo respinto')
    t.check(validate_ranges(1.0, 1.5) is not None, 'validate_ranges: --lift 1.5 respinto')

    # --- CRC32 (stesso di src/c/crc.c e della config page)
    t.check(zlib.crc32(b'123456789') == 0xCBF43926, 'crc32("123456789") = 0xCBF43926')

    # --- stats: contorno dal 15 % (D140) e fascia con y0 > 0 (D136)
    t.check(_decide(15, 20, 30, 100, False)['bad_pct'] == 15
            and _decide(15, 20, 30, 100, False)['halo'] is True,
            'alone acceso a 15 % di conflitto col bianco (D140: >=)')
    t.check(_decide(14, 20, 30, 100, False)['halo'] is False,
            'alone spento a 14 % di conflitto col bianco')
    t.check(_decide(20, 15, 200, 100, False)['white'] is False
            and _decide(20, 15, 200, 100, False)['halo'] is True,
            'alone acceso a 15 % di conflitto col nero')
    t.check(_decide(20, 14, 200, 100, False)['halo'] is False,
            'alone spento a 14 % di conflitto col nero')
    t.check(_decide(0, 0, 200, 100, True)['halo'] is True, 'flint: alone sempre acceso')
    # immagine sintetica: fascia in alto tutta scura (Y 14), fascia in basso tutta chiara (Y 80)
    synth = bytearray([4]) * (EMERY_W * EMERY_H)
    for yy in range(EMERY_H - EMERY_BAND_H, EMERY_H):
        for xx in range(EMERY_W):
            synth[yy * EMERY_W + xx] = 10
    top = stats_emery(synth, EMERY_W, EMERY_BAND_H)
    bot = stats_emery(synth, EMERY_W, EMERY_BAND_H, EMERY_H - EMERY_BAND_H)
    t.check(top['samples'] == 5300 and bot['samples'] == 5300,
            'stats_emery: 5.300 campioni con y0 0 e con y0 122 (ha dato %d/%d)'
            % (top['samples'], bot['samples']))
    t.check(top['white'] is True and top['bad_black'] == 100, 'stats_emery y0 0: fascia scura -> BIANCO')
    t.check(bot['white'] is False and bot['bad_white'] == 100, 'stats_emery y0 122: fascia chiara -> NERO')
    t.check(stats_emery(synth, EMERY_W, EMERY_BAND_H, 0) != bot, 'stats_emery: y0 cambia il risultato')
    # 795 pixel chiari su 5.300 campioni nella sola fascia in basso = 15 % esatto -> contorno
    n = 0
    for yy in range(EMERY_H - EMERY_BAND_H, EMERY_H):
        for xx in range(EMERY_W):
            synth[yy * EMERY_W + xx] = 0
    for yy in range(EMERY_H - EMERY_BAND_H, EMERY_H, 2):
        for xx in range(0, EMERY_W, 2):
            if n < 795:
                synth[yy * EMERY_W + xx] = 63
                n += 1
    s15 = stats_emery(synth, EMERY_W, EMERY_BAND_H, EMERY_H - EMERY_BAND_H)
    t.check(s15['bad_white'] == 15 and s15['white'] is True and s15['halo'] is True,
            'stats_emery fascia in basso: 795/5.300 = 15 %% -> BIANCO con contorno (ha dato %d %%, %s)'
            % (s15['bad_white'], s15['halo']))
    synth[(EMERY_H - EMERY_BAND_H) * EMERY_W] = 0
    s14 = stats_emery(synth, EMERY_W, EMERY_BAND_H, EMERY_H - EMERY_BAND_H)
    t.check(s14['bad_white'] == 14 and s14['halo'] is False,
            'stats_emery fascia in basso: 794/5.300 = 14 % -> senza contorno')
    fbits = bytearray(FLINT_W * FLINT_H)
    for yy in range(FLINT_H - FLINT_BAND_H, FLINT_H):
        for xx in range(FLINT_W):
            fbits[yy * FLINT_W + xx] = 1
    ftop = stats_flint(fbits, FLINT_W, FLINT_BAND_H)
    fbot = stats_flint(fbits, FLINT_W, FLINT_BAND_H, FLINT_H - FLINT_BAND_H)
    t.check(ftop['bad_white'] == 0 and fbot['bad_white'] == 100 and fbot['samples'] == 2736,
            'stats_flint: y0 92 vede la sola fascia in basso (%d campioni)' % fbot['samples'])
    # righe di --stats: la fascia in basso si decide per PIATTAFORMA (mai una riga ripetuta)
    t.check(stats_rows(EMERY_BAND_H, FLINT_BAND_H)
            == [('emery', 0), ('flint', 0), ('emery', 122), ('flint', 92)],
            '--stats fasce di default: 4 righe, in basso y0 122 su emery e 92 su flint')
    t.check(stats_rows(EMERY_H, FLINT_H) == [('emery', 0), ('flint', 0)],
            '--stats --band-h 228,168: nessuna fascia in basso (2 righe)')
    t.check(stats_rows(EMERY_H, FLINT_BAND_H) == [('emery', 0), ('flint', 0), ('flint', 92)],
            '--stats --band-h 228,76: la riga in basso e solo di flint')
    t.check(stats_rows(EMERY_BAND_H, FLINT_H) == [('emery', 0), ('flint', 0), ('emery', 122)],
            '--stats --band-h 106,168 (gen_test_cards emery): la riga in basso e solo di emery')

    # --- raw6r (S21): valori ATTESI scritti qui, gli stessi che confronta il test C (RTR_* di rt_meta.h)
    side = rg.SIDE
    t.check(not rg.table_problems(), 'round_geom: tabella del cerchio (%s)' % '; '.join(rg.table_problems()[:2]))
    t.check(len(raw6r) == 40680, 'raw6r: 40.680 B (ha dato %d)' % len(raw6r))
    t.check(zlib.crc32(raw6r) == RTR_CRC32_EXPECTED,
            'raw6r della foto sintetica: CRC32 0x%08X (ha dato 0x%08X)' % (RTR_CRC32_EXPECTED, zlib.crc32(raw6r)))
    t.check(len(visible_indices(ridx)) == 53560 and visible_crc(ridx) == RTR_VISIBLE_CRC32_EXPECTED,
            'raw6r: CRC32 dei 53.560 visibili 0x%08X (ha dato 0x%08X)'
            % (RTR_VISIBLE_CRC32_EXPECTED, visible_crc(ridx)))
    t.check(all('#define %s %s\n' % d in meta for d in (('RTR_LEN', '40680u'),
                                                        ('RTR_CRC32', '0x%08Xu' % RTR_CRC32_EXPECTED),
                                                        ('RTR_VISIBLE_CRC32', '0x%08Xu' % RTR_VISIBLE_CRC32_EXPECTED))),
            'rt_meta.h riporta lunghezza e CRC32 della foto rotonda')
    back = unpack6r(raw6r)
    t.check(all(back[y * side + x] == (ridx[y * side + x] if x in rg.stored_range(y) else 0)
                for y in range(side) for x in range(side)),
            'unpack6r(pack6r()): colonne memorizzate identiche, le altre a 0')
    t.check(raw6r[:27] == pack6(ridx[112:148]) and raw6r[27:27 + 39] == pack6(ridx[260 + 104:260 + 156]),
            'raw6r: riga 0 = colonne 112..147 (27 B), riga 1 = colonne 104..155 (39 B)')
    for bad, fn in ((bytes(200 * 228), pack6r), (bytes(34200), unpack6r)):
        try:
            fn(bad)
            t.check(False, '%s: misura sbagliata accettata' % fn.__name__)
        except ValueError:
            t.check(True, '%s: misura sbagliata rifiutata' % fn.__name__)

    # --- ritaglio quadrato: dal rettangolo chiesto, non da quello di emery
    t.check(round_rect(6000, 4000, (1750, 0, 4000, 4000)) == (1750, 0, 4000, 4000), 'round_rect: quadrato intatto')
    t.check(round_rect(6000, 4000, None) == (1000, 0, 4000, 4000), 'round_rect: centrato, orizzontale')
    t.check(round_rect(1000, 1500, None) == (0, 250, 1000, 1000), 'round_rect: centrato, verticale')
    t.check(round_rect(2000, 2000, (100, 200, 1000, 600)) == (300, 200, 600, 600),
            'round_rect: quadrato ricentrato dentro il rettangolo chiesto')
    t.check(crop_rect(6000, 4000, None) == (1246, 0, 3508, 4000), 'crop_rect: emery invariato')

    # --- stats sul tondo: la griglia di luma_compute_raw6r, solo i visibili
    ext = bytearray([63]) * (side * side)           # tutto bianco, poi il cerchio nero
    for y in range(side):
        ext[y * side + rg.min_x(y):y * side + rg.max_x(y) + 1] = bytes(rg.max_x(y) - rg.min_x(y) + 1)
    for band, y0, n in ((260, 0, 13390), (147, 0, 7836), (147, 113, 7836), (106, 0, 5111), (106, 154, 5167),
                        (102, 47, 6254), (102, 108, 6308), (106, 104, 6564), (77, 47, 4695)):
        sr = stats_round(ext, band, y0)
        t.check(sr['samples'] == n and sr['bad_white'] == 0 and sr['bad_black'] == 100 and sr['white'] is True,
                'stats_round %d da y %d: %d campioni, il bianco fuori dal cerchio non si vede (ha dato %d, %d %%)'
                % (band, y0, n, sr['samples'], sr['bad_white']))
        # lo stesso conto fatto a mano sugli indici sintetici, pixel per pixel
        lum = [LUM_SUN[ridx[y * side + x]] for y in range(y0, y0 + band) if (y - y0) % 2 == 0
               for x in range(0, side, 2) if rg.min_x(y) <= x <= rg.max_x(y)]
        t.check(stats_round(ridx, band, y0)
                == _decide(sum(v > 77 for v in lum), sum(v < 25 for v in lum), sum(lum) // len(lum), len(lum), False),
                'stats_round %d da y %d = conteggio ingenuo dei visibili' % (band, y0))
    odd = bytearray(side * side)
    for y in range(side):
        for x in range(1, side, 2):
            odd[y * side + x] = 63
    t.check(stats_round(odd, side)['bad_white'] == 0, 'stats_round: contano le sole colonne pari')
    t.check(round_stats_rows(ROUND_BAND_H) == [47, 108] and round_stats_rows(106) == [47, 104],
            '--stats tondo: le fasce di «Ora in alto» e «Ora in basso» (S22/D248), anche con il testo grande')
    t.check(round_stats_rows(260) == [0] and round_stats_rows(163) == [47] and round_stats_rows(164) == [47]
            and round_stats_rows(214) == [46], '--stats tondo: una riga sola se la fascia non ci sta due volte')
    t.check(all(0 <= y and y + b <= side for b in range(1, side + 1) for y in round_stats_rows(b)),
            '--stats tondo: nessuna fascia esce dallo schermo')

    # --- opzioni: di serie tutto come prima del raw6r
    t.check(_parse_formats('raw6,raw1') == DEFAULT_FORMATS == ('raw6', 'raw1'), '--formats di serie raw6,raw1')
    t.check(_parse_formats('raw6r, raw6,raw6r') == ('raw6', 'raw6r'), '--formats: ordine fisso, doppioni tolti')
    for bad in ('', 'raw6,', 'raw7', 'RAW6R'):
        try:
            _parse_formats(bad)
            t.check(False, '--formats %r accettato' % bad)
        except argparse.ArgumentTypeError:
            t.check(True, '--formats %r rifiutato' % bad)
    t.check(_parse_band_h('110') == (110, 76, 102) and _parse_band_h('228,168') == (228, 168, 102)
            and _parse_band_h('106,76,260') == (106, 76, 260), '--band-h: uno, due o tre valori')
    for bad in ('229', '106,169', '106,76,261', '106,76,0', '1,2,3,4', '106,76,'):
        try:
            _parse_band_h(bad)
            t.check(False, '--band-h %r accettato' % bad)
        except argparse.ArgumentTypeError:
            t.check(True, '--band-h %r rifiutato' % bad)
    err = output_names(['a/foto.png', 'b/foto.jpg'], None, ('raw6r',))[1] or ''
    t.check('foto.raw6r' in err and 'raw1' not in err, 'output_names: nomina i file dei formati chiesti')

    # --- tabelle
    t.check(tuple(LUM_SUN) == LUM_SUN_EXPECTED, 'LUM_SUN uguale a LUMA_SUN[] di luma.c')
    t.check(len(SUN_RGB) == 64 and SUN_RGB[0] == (0, 0, 0) and SUN_RGB[63] == (255, 255, 255),
            'SUN_RGB estremi')
    t.check(tone_lut(1.0, 0.0) == list(range(256)), 'toneLUT(1.0, 0) = identità')
    t.check(tone_lut(1.0, 1.0) == [255] * 256, 'toneLUT(*, lift 1) = tutto bianco')
    t.check(len(sun_lut()) == 32768 and zlib.crc32(sun_lut()) == SUN_LUT_CRC32,
            'LUT 32^3 sunlight CRC32 = 0x%08X (ha dato 0x%08X)' % (SUN_LUT_CRC32,
                                                                   zlib.crc32(sun_lut())))
    t.check(sun_lut()[0] == 0 and sun_lut()[32767] == 63, 'LUT sunlight estremi')
    t.check(_quant_raw(0, 42, 43) == 0x01 and _quant_raw(255, 255, 255) == 0x3F,
            'q(v) = min(3, (v + 42) // 85)')
    t.check(_jsround(0.5) == 1 and _jsround(1.5) == 2 and _jsround(-0.5) == 0,
            '_jsround = Math.round di JS')

    # --- Floyd-Steinberg deterministico su un gradiente sintetico
    def gradient(w, h):
        px = bytearray(w * h * 3)
        for y in range(h):
            for x in range(w):
                p = (y * w + x) * 3
                px[p] = x * 255 // (w - 1)
                px[p + 1] = y * 255 // (h - 1)
                px[p + 2] = (x + y) * 255 // (w + h - 2)
        return bytes(px)

    w, h = EMERY_W, EMERY_H
    px = gradient(w, h)
    a = pack6(dither_fs(px, w, h, None))
    b = pack6(dither_fs(px, w, h, None))
    t.check(a == b, 'FS raw deterministico')
    t.check(len(a) == RAW6_BYTES, 'FS raw -> %d B (ha dato %d)' % (RAW6_BYTES, len(a)))
    s = pack6(dither_fs(px, w, h, sun_lut()))
    t.check(s != a, 'FS sunlight diverso da FS raw')
    g = to_gray16(px, w, h, bytes(tone_lut(1.0, 0.0)))
    b1 = pack1(dither1_fs(list(g), w, h), w, h)
    b2 = pack1(dither1_fs(list(g), w, h), w, h)
    t.check(b1 == b2, 'FS 1 bit deterministico')
    at = pack1(dither1_atkinson(list(g), w, h), w, h)
    t.check(at != b1, 'Atkinson diverso da FS')
    # la catena del raw6r sull'INTERO quadrato, senza Pillow: valori attesi, non solo stampati
    rpx = gradient(side, side)
    for what, table, want in (('raw', None, RTR_FS_RAW_CRC32), ('sunlight', sun_lut(), RTR_FS_SUN_CRC32)):
        got = zlib.crc32(pack6r(dither_color(rpx, side, side, 'fs', table)))
        t.check(got == want, 'raw6r del gradiente 260x260, FS %s: CRC32 0x%08X (ha dato 0x%08X)' % (what, want, got))
    print('sha256 gradiente 200x228: FS raw      %s' % hashlib.sha256(a).hexdigest())
    print('                          FS sunlight %s' % hashlib.sha256(s).hexdigest())
    print('                          FS 1 bit    %s' % hashlib.sha256(b1).hexdigest())
    print('                          Atkinson    %s' % hashlib.sha256(at).hexdigest())

    print('photo_prep selftest: %d ok, %d falliti' % (t.ok, t.fail))
    return t.fail == 0


# ------------------------------------------------------------------ main ----

def _parse_crop(s):
    parts = s.split(',')
    if len(parts) != 4:
        raise argparse.ArgumentTypeError('formato atteso X,Y,W,H (pixel sorgente)')
    try:
        v = [int(p) for p in parts]
    except ValueError:
        raise argparse.ArgumentTypeError('X,Y,W,H devono essere interi')
    if v[2] <= 0 or v[3] <= 0:
        raise argparse.ArgumentTypeError('W e H devono essere positivi')
    return tuple(v)


def _parse_formats(spec):
    """--formats: voci di FORMATS separate da virgole -> tupla nell'ordine di FORMATS, senza doppioni."""
    parts = [p.strip() for p in str(spec).split(',')]
    for p in parts:
        if p not in FORMATS:
            raise argparse.ArgumentTypeError('formato %r sconosciuto: voci ammesse %s' % (p, ', '.join(FORMATS)))
    return tuple(f for f in FORMATS if f in parts)


def _parse_band_h(spec):
    """--band-h EMERY[,FLINT[,TONDO]]: altezza della fascia su cui --stats prevede il colore del testo."""
    fields = (('EMERY', EMERY_H, EMERY_BAND_H), ('FLINT', FLINT_H, FLINT_BAND_H), ('TONDO', rg.SIDE, ROUND_BAND_H))
    parts = [p.strip() for p in str(spec).split(',')]
    if len(parts) > len(fields) or any(p == '' for p in parts):
        raise argparse.ArgumentTypeError('formato atteso EMERY[,FLINT[,TONDO]] (es. 106,76 oppure 110)')
    try:
        v = [int(p) for p in parts]
    except ValueError:
        raise argparse.ArgumentTypeError('EMERY, FLINT e TONDO devono essere interi')
    v += [default for _, _, default in fields[len(v):]]
    for n, (label, top, _) in zip(v, fields):
        if not 1 <= n <= top:
            raise argparse.ArgumentTypeError('%s fuori intervallo 1..%d' % (label, top))
    return tuple(v)


def main(argv=None):
    ap = argparse.ArgumentParser(
        description='Prepara foto raw6 (emery 200x228), raw1 (flint 144x168) e, su richiesta, raw6r '
                    '(gabbro 260x260 rotondo) per Galleria.',
        epilog='Formati: apps/galleria/src/c/photo_codec.h. Pipeline: '
               'docs/ricerca/galleria/05-colore-quantizzazione.md §1.3–1.5 e §2.')
    ap.add_argument('inputs', nargs='*', metavar='FOTO', help='immagini sorgente (jpg/png/...)')
    ap.add_argument('--out', default='.', metavar='DIR', help='cartella dei file raw (default: .)')
    ap.add_argument('--formats', type=_parse_formats, default=DEFAULT_FORMATS, metavar='F[,F]',
                    help='formati da scrivere fra %s (default %s)' % (', '.join(FORMATS), ','.join(DEFAULT_FORMATS)))
    ap.add_argument('--name', metavar='NOME', help='nome base dei file (solo con un input)')
    ap.add_argument('--crop', type=_parse_crop, metavar='X,Y,W,H',
                    help='ritaglio in pixel sorgente; il rapporto viene forzato a 200:228 '
                         '(raw6r: 1:1, sempre dentro il rettangolo chiesto)')
    ap.add_argument('--gamma', type=float, default=1.0, metavar='G', help='LUT di tono (default 1.0)')
    ap.add_argument('--lift', type=float, default=0.0, metavar='L',
                    help='sollevamento dei neri 0..1 (default 0)')
    ap.add_argument('--dither', choices=('fs', 'bayer', 'none'), default='fs',
                    help='dithering a colori, emery e tondo (default fs)')
    ap.add_argument('--bw-dither', choices=('fs', 'atkinson', 'none'), default='fs',
                    help='dithering flint (default fs)')
    ap.add_argument('--sunlight', action='store_true',
                    help='quantizza nello spazio della resa del pannello (LUT 32^3)')
    ap.add_argument('--preview', action='store_true', help='scrive le anteprime PNG x2')
    ap.add_argument('--preview-dir', metavar='DIR', help='cartella delle anteprime (default: --out)')
    ap.add_argument('--emit-idx', action='store_true', help='scrive anche <nome>.idx (1 byte/px; per il raw6r <nome>.ridx, 260x260)')
    ap.add_argument('--stats', action='store_true',
                    help='previsione del colore del testo con la regola di luma.h (fascia del '
                         'layout A, vedi --band-h)')
    ap.add_argument('--band-h', type=_parse_band_h, default=(EMERY_BAND_H, FLINT_BAND_H, ROUND_BAND_H),
                    metavar='EMERY[,FLINT[,TONDO]]',
                    help='altezza della fascia di --stats in px (default %d,%d,%d = layout A); '
                         '228,168,260 = schermo intero (layout B), 78,52 = riga singola sotto Quick '
                         'View, 110 = layout A con content size ExtraLarge (gli altri restano %d e %d)'
                         % (EMERY_BAND_H, FLINT_BAND_H, ROUND_BAND_H, FLINT_BAND_H, ROUND_BAND_H))
    ap.add_argument('--fixture', metavar='DIR', help='scrive le fixture del test C e esce')
    ap.add_argument('--selftest', action='store_true', help='autotest del tool e esce')
    args = ap.parse_args(argv)

    if args.selftest:
        return 0 if selftest() else 1
    if args.fixture:
        return 0 if write_fixtures(args.fixture) else 1
    if not args.inputs:
        ap.print_help()
        return 1
    if args.name and len(args.inputs) > 1:
        print('ERRORE: --name vale solo con un input (con più foto il nome viene dal file)')
        return 1
    err = validate_ranges(args.gamma, args.lift)
    if err:
        print(err)
        return 1
    names, err = output_names(args.inputs, args.name, args.formats)
    if err:
        print(err)
        return 1

    rc = 0
    for path, name in zip(args.inputs, names):
        if not process(path, name, args):
            rc = 1
    return rc


if __name__ == '__main__':
    sys.exit(main())
