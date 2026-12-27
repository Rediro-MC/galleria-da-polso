#!/usr/bin/env node
/* mutants_preview.js - mutation testing di src/pkjs/config/preview.js (S12/D48; revisione S12, rv) e, da S23, del
 * codice del Pebble Round 2 in src/pkjs/config/pipeline.js (MUT_PIPE, contro test_pipeline.js con GAL_PIPELINE=copia).
 *
 * S14: i mutanti nuovi coprono "ora in basso" (D136: specchio sul riempimento, lumaY, fascia del
 * colore in basso) e la soglia del contorno al 15 % (D140: >= invece di >).
 *
 * D48 chiede che almeno 6 mutanti "a mano" del porting JS (passo D25 senza -2R-S, anello senza
 * dilatazione diagonale, ombra dal solo riempimento, LUMA_SUN spostata, soglia 77 -> 78,
 * campionamento 1 su 1) rendano ROSSO test/test_preview.js. Qui ce ne sono di piu': ogni mutante e'
 * una sostituzione testuale applicata a una COPIA di preview.js scritta in test/build/
 * (preview_mut<N>.js), e test_preview.js viene eseguito con GAL_PREVIEW=copia (la copia trova
 * GalPipeline nel globale: non le serve pipeline.js accanto). Un mutante che sopravvive = un buco
 * nei test: il runner esce con 1 (2 se un pattern non si trova piu' nel sorgente: il mutante va
 * riscritto, non tolto). Le copie dei mutanti uccisi vengono cancellate; quelle dei sopravvissuti
 * restano in test/build/ per il debug (`make -C test clean` le toglie).
 *
 * Uso: `make -C test mutants` (fuori da `all`, come browsertest: ~25 s) oppure
 *      `node test/mutants_preview.js` da qualunque cwd; GAL_MUT_OUT=DIR cambia la cartella delle copie.
 * Mutanti EQUIVALENTI conosciuti e volutamente assenti (sopravviverebbero): `pad = R` in glyphMap
 * (con S <= R lo scorrimento che esce dall'area va comunque fuori casella: stesso ritaglio). */

var fs = require('fs'), path = require('path'), cp = require('child_process');
var APP = path.join(__dirname, '..');
var SRC = path.join(APP, 'src', 'pkjs', 'config', 'preview.js');
var TEST = path.join(__dirname, 'test_preview.js');
var SRC_PIPE = path.join(APP, 'src', 'pkjs', 'config', 'pipeline.js');
var TEST_PIPE = path.join(__dirname, 'test_pipeline.js');
var OUT = process.env.GAL_MUT_OUT ? path.resolve(process.env.GAL_MUT_OUT) : path.join(__dirname, 'build');

/* [nome, testo da cercare, testo sostitutivo, occorrenze attese (default 1)] */
var MUT = [
  /* --- i 6 di D48 --- */
  ['passo D25 senza -2R-S (riempimento = inchiostro)', "f = w - 2 * (sz.ring | 0) - (sz.shadow | 0);", "f = w;"],
  ['anello senza dilatazione diagonale (Manhattan invece di Chebyshev)', "for (dx = -R; dx <= R; dx++) { q = p + dy * W + dx; if (st[q] === 0) { st[q] = 2; } }", "for (dx = -R; dx <= R; dx++) { q = p + dy * W + dx; if (Math.abs(dx) + Math.abs(dy) <= R && st[q] === 0) { st[q] = 2; } }"],
  ['ombra dal solo riempimento (non riempimento u anello)', "if ((st[p] === 1 || st[p] === 2) && st[q] === 0) { st[q] = 3; }", "if (st[p] === 1 && st[q] === 0) { st[q] = 3; }"],
  ['LUMA_SUN spostata di un indice', "l = LUMA_SUN[idx[y * w + x] & 63];", "l = LUMA_SUN[(idx[y * w + x] + 1) & 63];"],
  ['soglia bianco 77 -> 78 (equivalente sulla tabella: muore solo per il pin)', "var Y_WHITE = 77,", "var Y_WHITE = 78,"],
  ['campionamento 1 su 1 in x (luma8 e luma1)', "for (x = b.x; x < b.x + b.w; x += 2) {", "for (x = b.x; x < b.x + b.w; x += 1) {", 2],
  /* --- anello / ombra --- */
  ['anello di raggio R-1', "for (dy = -R; dy <= R; dy++) {", "for (dy = -R + 1; dy <= R - 1; dy++) {"],
  ['ombra di profondita S-1', "for (k = 1; k <= (S | 0); k++) {", "for (k = 1; k < (S | 0); k++) {"],
  ['ombra 3D anche su flint (D26 ignorata)', "sd = (style === 2 || style === 3) && !bw ? bg : null;", "sd = (style === 2 || style === 3) ? bg : null;"],
  /* --- luma --- */
  ['soglia bianco 77 -> 76 (Y 77 diventa ostile)', "var Y_WHITE = 77,", "var Y_WHITE = 76,"],
  ['soglia nero 25 -> 26 (Y 25 diventa ostile)', "Y_BLACK = 25,", "Y_BLACK = 26,"],
  ['crossover 46 -> 47', "Y_CROSS = 46,", "Y_CROSS = 47,"],
  ['campionamento 1 su 1 in y (luma8 e luma1)', "for (y = b.y; y < b.y + b.h; y += 2) {", "for (y = b.y; y < b.y + b.h; y += 1) {", 2],
  ['contorno con > 15 invece di >= 15 (D140)', "r.halo = r.bad_pct >= HALO_PCT;", "r.halo = r.bad_pct > HALO_PCT;"],
  ['contorno della palette con > 15 (D140)', "(light ? lm.bad_white : lm.bad_black) >= HALO_PCT", "(light ? lm.bad_white : lm.bad_black) > HALO_PCT"],
  ['parita: bianco se media <= 46', "(m < Y_CROSS)", "(m <= Y_CROSS)"],
  ['fascia di luma in A +3 invece di +2', "L.info_y + L.info_h + 2", "L.info_y + L.info_h + 3"],
  ['contorno auto su flint come su emery', "(bw || (light ? lm.bad_white : lm.bad_black) >= HALO_PCT)", "((light ? lm.bad_white : lm.bad_black) >= HALO_PCT)"],
  /* --- "ora in basso" (D136) --- */
  ['specchio sulla STRIP invece che sul riempimento', "(bot ? L.h - L.pad - L.a_fill_y - (sz.digit_h | 0) : L.a_fill_y) - R", "(bot ? L.h - L.pad - (L.a_fill_y - R) - (sz.strip_h | 0) + R : L.a_fill_y) - R"],
  ['specchio senza digit_h (stessa riga per tutti i font)', "L.a_fill_y - (sz.digit_h | 0) : L.a_fill_y) - R", "L.a_fill_y : L.a_fill_y) - R"],
  ['lumaY sempre 0 (fascia del colore in alto anche con l ora in basso)', "y: bot ? L.h - L.pad - L.top - h : (B ? 0 : L.top)", "y: B ? 0 : L.top"],
  ['render: fascia come sola altezza (ignora lumaY)', "luma8(px, W, H, band, rnd)", "luma8(px, W, H, band.h, rnd)"],
  ['isBottom senza le forme lasche (C, c)', "function isBottom(l) { return l === 2 || l === 'C' || l === 'c'; }", "function isBottom(l) { return l === 2; }"],
  /* --- griglia e posizioni --- */
  ['FIT_MARGIN 2 -> 3', "FIT_MARGIN = 2,", "FIT_MARGIN = 3,"],
  ['griglia di riserva senza + R', "return gap >= 0 ? v + 2 * R + gap : v + R;", "return gap >= 0 ? v + 2 * R + gap : v;"],
  ['gx senza nucleo (centra l inchiostro intero, ombra compresa)', "c = w - (sz.shadow | 0);", "c = w;"],
  ['centratura con floor invece del troncamento del C', "return (a / b) | 0;", "return Math.floor(a / b);"],
  ['clamp di x0 in A rimosso', "      if (x0 < 0) { x0 = 0; }\n", ""],
  ['griglia sul massimo delle cifre presenti nell ora invece delle 10', "for (g = 0; g < 10; g++) { f = fillWidth(sz, g);", "for (g = 1; g < 5; g++) { f = fillWidth(sz, g);"],
  ['glifo con il solo w escluso dalla griglia', "return (e && e.w > 0) ? e.w | 0 : 0;", "return (e && e.w > 0 && typeof e.bits === 'string') ? e.w | 0 : 0;"],
  ['ore fino al primo : ignorato (tutta la stringa nelle ore)', "if (n < 0) { n = s.length; }", "n = s.length;"],
  ['LECO in B non ripiega su Anton', "if (!fk && B) { fk = FONT_KEYS[0]; }", ""],
  /* --- Pebble Round 2 (S23) --- */
  ['fascia rotonda dalla riga 0', "(B ? 0 : L.top)", "0"],
  ['fascia rotonda alta come se partisse da 0', "L.info_y + L.info_h + 2 - L.top", "L.info_y + L.info_h + 2"],
  ['fascia rotonda in basso senza le 3 righe', "L.h - L.pad - L.top - h", "L.h - L.top - h"],
  ['fascia rotonda in basso senza la testa', "L.h - L.pad - L.top - h", "L.h - L.pad - h"],
  ['cifre in basso senza le 3 righe', "L.h - L.pad - L.a_fill_y", "L.h - L.a_fill_y"],
  ['luma rotonda anche sui pixel fuori dal cerchio', "if (x < m || x >= w - m) { continue; }", ""],
  ['luma rotonda: ultima colonna visibile esclusa', "x >= w - m", "x >= w - m - 1"],
  ['luma rotonda: prima colonna visibile esclusa', "if (x < m ||", "if (x <= m ||"],
  ['luma rotonda: cerchio della riga dopo', "m = P.roundMinX(y); }", "m = P.roundMinX(y + 1); }"],
  ['render: luma senza il cerchio', "luma8(px, W, H, band, rnd)", "luma8(px, W, H, band)"],
  ['margine delle cifre 6 -> 5', "ROUND_MARGIN = 6", "ROUND_MARGIN = 5"],
  ['larghezza utile = schermo intero', "return L.top ? L.w - 2 *", "return L.top < 0 ? L.w - 2 *"],
  ['corda della sola riga in alto', "Math.max(P.roundMinX(y), P.roundMinX(e))", "P.roundMinX(y)"],
  ['corda della sola riga in basso', "Math.max(P.roundMinX(y), P.roundMinX(e))", "P.roundMinX(e)"],
  ['corda una riga piu lunga (riga vuota sotto l ombra)', "+ (sz.shadow | 0) - 1;", "+ (sz.shadow | 0);"],
  ['corda: FIT_MARGIN tolto due volte', "+ ROUND_MARGIN - FIT_MARGIN)", "+ ROUND_MARGIN)"],
  ['riga unica: schermo intero invece della corda', "0, 0, rowMax(L, sz, y))", "0, 0, L.w)"],
  ['ora in basso con la corda di ora in alto', "0, 0, rowMax(L, sz, y))", "0, 0, rowMax(L, sz, L.a_fill_y - R))"],
  ['minuti di ora grande con la corda delle ore', "2, L.b_cell, L.b_cell, L.b_gap, 0, rowMax(L, sz, y))", "2, L.b_cell, L.b_cell, L.b_gap, 0, rowMax(L, sz, L.b_hh_fill_y - R))"],
  ['ore di ora grande con la corda dei minuti', "n, L.b_cell, L.b_cell, L.b_gap, 0, rowMax(L, sz, y))", "n, L.b_cell, L.b_cell, L.b_gap, 0, rowMax(L, sz, L.b_mm_fill_y - R))"],
  ['raw6r: colonne senza arrotondare a 4', "x = P.roundMinX(y) & ~3;", "x = P.roundMinX(y);"],
  ['raw6r: lunghezza non controllata', "!raw || raw.length !== P.RAW6R_BYTES", "!raw"],
  ['maschera del cerchio non applicata', "if (rnd) { P.roundAlpha(rgba, s); }", ""],
  ['maschera del cerchio non scalata', "P.roundAlpha(rgba, s);", "P.roundAlpha(rgba, 1);"],
  ['maschere delle cifre cercate sotto gabbro', "o.masks[rnd ? 'emery' : p]", "o.masks[p]"],
  ['formato 3 letto come raw6', "rnd ? unpack6r(o.raw) :", ""],
  ['w e h ascoltati anche sul rotondo', "W = !rnd && o.w > 0", "W = o.w > 0"],
  /* --- palette e blit --- */
  ['giallo pastello su flint non riportato a bianco', "3: [62, 63, 1]", "3: [62, 62, 1]"],
  ['blit: GColorClear del riempimento disegnato come nero', "c = v === 1 ? pal.fill : v === 2 ? pal.ring : v === 3 ? pal.shadow : null;", "c = v === 1 ? (pal.fill || [0, 0, 0]) : v === 2 ? pal.ring : v === 3 ? pal.shadow : null;"],
  /* --- foto --- */
  ['unpack6 con a = b0 & 63', "out[i] = a >> 2;", "out[i] = a & 63;"],
  ['unpack1 LSB-first', "(raw[r + (x >> 3)] >> (7 - (x & 7))) & 1", "(raw[r + (x >> 3)] >> (x & 7)) & 1"],
  ['unpack6 senza la guardia su raw assente (TypeError su raw.length)', "(raw ? ((raw.length / 3) | 0) * 4 : 0)", "((raw.length / 3) | 0) * 4"]
];

/* S23: il codice del Round 2 in pipeline.js, contro test_pipeline.js. */
var MUT_PIPE = [
  ['cerchio: una colonna in meno per riga', "return 130 - k;", "return 131 - k;"],
  ['cerchio: una colonna in piu per riga', "return 130 - k;", "return 129 - k;"],
  ['cerchio: radice arrotondata oltre', "while (k * k < 16900", "while (k * k <= 16900"],
  ['cerchio: centro spostato', "var d = 129 - Math.min(y, 259 - y)", "var d = 128 - Math.min(y, 259 - y)"],
  ['cerchio: meta inferiore non specchiata', "Math.min(y, 259 - y)", "Math.min(y, 129)"],
  ['raw6r: colonne senza arrotondare a 4', "roundMinX(y) & ~3", "roundMinX(y)"],
  ['raw6r: arrotondate a 8', "roundMinX(y) & ~3", "roundMinX(y) & ~7"],
  ['raw6r: riga che finisce un gruppo prima', "(y + 1) * ROUND_SIDE - x)", "(y + 1) * ROUND_SIDE - x - 4)"],
  ['raw6r: lunghezza', "RAW6R_BYTES = 40680", "RAW6R_BYTES = 40684"],
  ['sunlight ignorato (Floyd-Steinberg)', "idx = ditherFs(px, w, h, lut)", "idx = ditherFs(px, w, h, null)"],
  ['sunlight ignorato (Bayer)', "idx = ditherBayer(px, w, h, lut)", "idx = ditherBayer(px, w, h, null)"],
  ['sunlight ignorato (nessun dithering)', "idx = ditherNone(px, w, h, lut)", "idx = ditherNone(px, w, h, null)"],
  ['encodeRound impacchetta come raw6', "ROUND_SIDE, ROUND_SIDE, pack6r, rgb", "ROUND_SIDE, ROUND_SIDE, pack6, rgb"],
  ['encodeRound: nome di emery negli errori', "encode64('encodeRound'", "encode64('encodeEmery'"],
  ['encodeEmery: nome del Round 2 negli errori', "encode64('encodeEmery'", "encode64('encodeRound'"],
  ['immagine di ingresso modificata', "px = new Uint8Array(rgb);", "px = rgb;"],
  ['photo_id senza la maschera a 31 bit', "photo_id: (crc & 0x7FFFFFFF) || 1 };\n  }\n\n  /* encodeEmery", "photo_id: crc || 1 };\n  }\n\n  /* encodeEmery"],
  ['ritaglio: ah ignorato', "ah = ah || EMERY_H;", "ah = EMERY_H;"],
  ['ritaglio: aw ignorato', "aw = aw || EMERY_W;", "aw = EMERY_W;"],
  ['ritaglio centrato sempre 200:228', "f = fitRect(sw, sh, aw, ah);", "f = fitRect(sw, sh, EMERY_W, EMERY_H);"],
  ['ritaglio chiesto sempre 200:228', "f = fitRect(w, h, aw, ah);", "f = fitRect(w, h, EMERY_W, EMERY_H);"],
  ['alfa: una colonna di troppo', "for (x = 0; x < m; x++) { rgba", "for (x = 0; x <= m; x++) { rgba"],
  ['alfa: solo il lato sinistro', "rgba[(y * W + x) * 4 + 3] = rgba[(y * W + W - 1 - x) * 4 + 3] = 0;", "rgba[(y * W + x) * 4 + 3] = 0;"],
  ['alfa: scala dimenticata', "m = roundMinX((y / s) | 0) * s;", "m = roundMinX((y / s) | 0);"],
  ['alfa: senza scala non fa niente', "Math.max(scale | 0, 1)", "(scale | 0)"]
];

if (!fs.existsSync(OUT)) { fs.mkdirSync(OUT, { recursive: true }); }
var killed = 0, survived = [], total = 0;
/* applica i mutanti di `list` a copie di `srcFile` e lancia `test` con la copia nella variabile d'ambiente `envName` */
function runAll(srcFile, test, envName, prefix, list) {
  var src = fs.readFileSync(srcFile, 'utf8');
  list.forEach(function (m, i) {
    var name = m[0], from = m[1], to = m[2], times = m[3] || 1, n = src.split(from).length - 1, id = prefix + (i + 1), mut, file, res, line, env;
    if (n !== times) {
      console.log('ERRORE mutante ' + id + ' (' + name + '): pattern trovato ' + n + ' volte, attese ' + times);
      process.exit(2);
    }
    mut = src.split(from).join(to);
    if (mut === src) { console.log('ERRORE mutante ' + id + ' (' + name + '): sorgente invariato'); process.exit(2); }
    file = path.join(OUT, id + '.js');
    fs.writeFileSync(file, mut);
    env = Object.assign({}, process.env);
    env[envName] = file;
    res = cp.spawnSync(process.execPath, [test], { env: env, encoding: 'utf8' });
    line = ((res.stdout || '').trim().split('\n').pop() || '').replace(/ \(modulo.*$/, '');
    total++;
    if (res.status !== 0) {
      killed++;
      console.log('UCCISO        ' + id + '. ' + name + '  [' + (line || ('exit ' + res.status)) + ']');
      fs.unlinkSync(file);
    } else {
      survived.push(name);
      console.log('SOPRAVVISSUTO ' + id + '. ' + name + '  (copia: ' + file + ')');
    }
  });
}
/* prima di tutto i sorgenti veri devono essere verdi: con un test gia' rosso ogni mutante sembrerebbe ucciso */
[TEST, TEST_PIPE].forEach(function (t) {
  if (cp.spawnSync(process.execPath, [t], { encoding: 'utf8' }).status !== 0) { console.log('ERRORE: ' + path.basename(t) + ' e\' rosso senza mutanti'); process.exit(2); }
});
runAll(SRC, TEST, 'GAL_PREVIEW', 'preview_mut', MUT);
runAll(SRC_PIPE, TEST_PIPE, 'GAL_PIPELINE', 'pipeline_mut', MUT_PIPE);
console.log('mutants_preview: ' + total + ' mutanti, ' + killed + ' uccisi, ' + survived.length + ' sopravvissuti');
process.exit(survived.length ? 1 : 0);
