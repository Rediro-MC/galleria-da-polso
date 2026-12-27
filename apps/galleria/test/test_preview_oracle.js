#!/usr/bin/env node
/* test_preview_oracle.js — l'anteprima della pagina e' uguale all'orologio, pixel per pixel (S23, D266).
 *
 * Da una parte src/pkjs/config/preview.js, dall'altra preview_oracle.c, cioe' ui_time.c, ui_digits.c e luma.c veri compilati su PC
 * (uno per piattaforma: Pebble Time 2, Pebble 2 Duo, Pebble Round 2). Per ogni caso si confrontano tutti i pixel e poi la riga
 * `luma(...)` del log: fascia del colore, percentuali, media, colore del testo e bordo. Se il C dell'ora cambia e l'anteprima
 * no, questo test diventa rosso da solo, senza numeri da aggiornare.
 *
 * Casi (casi() qui sotto): 3 disposizioni x 6 font x 4 stili = 72 per foto, con colore, bordo e ora che girano: su ogni foto ogni
 * terna stile x colore x bordo capita almeno una volta. Tre foto (le due demo e una a caso) piu' il caso senza foto: 264 disegni a piattaforma.
 * Senza foto si guardano solo i pixel e il bordo automatico resta fuori: li' le due regole sono diverse apposta (D46: la pagina dice
 * «colore non valido» su fondo grigio, l'orologio 100 % scuro su nero).
 *
 * L'allarme deve suonare: dopo il confronto si guasta l'anteprima in un punto per volta (GUASTI) e si pretende che esca rosso.
 *
 * Uso: `make -C test previewtest`, oppure `node test/test_preview_oracle.js [cartella dei programmi]` (di serie test/build). */

var fs = require('fs'), path = require('path'), cp = require('child_process');
var APP = path.join(__dirname, '..');
var OUT = path.resolve(process.argv[2] || path.join(__dirname, 'build'));
var P = require(path.join(APP, 'src', 'pkjs', 'config', 'pipeline.js'));
global.GalPipeline = P;                                  /* come nella pagina, e per una copia data con GAL_PREVIEW */
var V = require(process.env.GAL_PREVIEW ? path.resolve(process.env.GAL_PREVIEW) : path.join(APP, 'src', 'pkjs', 'config', 'preview.js'));
var M = require(path.join(APP, 'src', 'pkjs', 'digit_masks.js'));

var PLAT = {
  emery: { fmt: 1, ext: 'raw6', bin: 'preview_oracle', w: 200, h: 228, bytes: 34200 },
  flint: { fmt: 2, ext: 'raw1', bin: 'preview_oracle_flint', w: 144, h: 168, bytes: 3024 },
  gabbro: { fmt: 3, ext: 'raw6r', bin: 'preview_oracle_round', w: 260, h: 260, bytes: 40680 }
};
var ORE = ['12:34', '00:00', '23:59', '08:47', '16:05', '20:36', '11:11'];     /* ogni cifra, anche nel posto delle decine */
var MAX_RIGHE = 8;                                       /* differenze stampate per piattaforma */

var INDICE = {};                                         /* RGB nominale -> indice GColor8 & 63 */
P.PAL_RGB.forEach(function (c, i) { INDICE[(c[0] << 16) | (c[1] << 8) | c[2]] = i; });

var ok = 0, ko = 0;
function check(cond, what) { if (cond) { ok++; } else { ko++; console.log('FAIL ' + what); } }

/* i casi di una foto: [ore, minuti, layout, font, stile, colore, bordo]; `giro` sposta le combinazioni da una foto all'altra */
function casi(giro, senzaFoto) {
  var out = [], l, f, s, n = 0, t;
  for (l = 0; l < 3; l++) { for (f = 0; f < 6; f++) { for (s = 0; s < 4; s++) {
    t = ORE[(n + giro) % ORE.length].split(':');
    out.push([+t[0], +t[1], l, f, s, (n + giro) % 5, (n + giro) % 3]);
    n++;
  } } }
  return senzaFoto ? out.filter(function (c) { return c[6] !== 0; }) : out;
}

/* gli schermi dell'orologio per una foto (percorso, null = senza): [{ testa, px }] */
function orologio(plat, foto, elenco) {
  var p = PLAT[plat], n = p.w * p.h, o = 0;
  var r = cp.spawnSync(path.join(OUT, p.bin), [foto || '-'],
                       { input: elenco.map(function (c) { return c.join(' '); }).join('\n') + '\n', maxBuffer: 1 << 28 });
  if (r.error || r.status !== 0) {
    throw new Error(p.bin + ': ' + (r.error ? r.error.message : 'uscita ' + r.status + ' ' + r.stderr));
  }
  return elenco.map(function () {
    var fine = r.stdout.indexOf(10, o), v = { testa: r.stdout.toString('utf8', o, fine), px: r.stdout.subarray(fine + 1, fine + 1 + n) };
    o = fine + 1 + n;
    if (fine < 0 || v.px.length !== n) { throw new Error(p.bin + ': uscita tronca'); }
    return v;
  });
}

/* '' se l'anteprima e' uguale allo schermo `v`, altrimenti che cosa cambia */
function confronta(plat, raw, c, v) {
  var p = PLAT[plat], n = p.w * p.h, i, a, d = 0, primo = '', out = [], l, m, voluto, avuto;
  var r = V.render({ fmt: p.fmt, raw: raw, masks: M, time: (c[0] < 10 ? '0' : '') + c[0] + ':' + (c[1] < 10 ? '0' : '') + c[1], sunlight: false, scale: 1,
                     settings: { layout: c[2], font: c[3], digit_style: c[4], text_color: c[5], outline: c[6], clock_mode: 0 } });
  if (r.width !== p.w || r.height !== p.h) { return 'misure ' + r.width + 'x' + r.height; }
  if (v.testa.indexOf('case ' + p.w + ' ' + p.h + ' out=0 ') !== 0) { out.push('orologio: «' + v.testa + '»'); }
  for (i = 0; i < n; i++) {
    a = r.rgba[i * 4 + 3] === 0 ? 255 : r.rgba[i * 4 + 3] === 255 ? INDICE[(r.rgba[i * 4] << 16) | (r.rgba[i * 4 + 1] << 8) | r.rgba[i * 4 + 2]] : -1;
    if (a !== v.px[i]) { if (!d++) { primo = (i % p.w) + ',' + ((i / p.w) | 0) + ': pagina ' + a + ', orologio ' + v.px[i]; } }
  }
  if (d) { out.push(d + ' pixel diversi, il primo a ' + primo); }
  if (raw) {
    /* b = y + altezza della fascia che si ridisegna: in «Ora grande» non e' quella del colore, che vale tutto lo schermo */
    m = / b=(\d+)\+\d+ h=(\d+) ph=1 w=(\d) bad=(\d+)\((\d+)\/(\d+)\) mean=(\d+) fg=([0-9a-f]{2}) halo=(\d)$/.exec(v.testa);
    l = r.luma;
    voluto = m ? [c[2] === 1 ? 0 : +m[1], +m[2], +m[3], +m[4], +m[5], +m[6], +m[7], parseInt(m[8], 16) & 63, +m[9]].join(' ') : 'riga luma non riconosciuta';
    avuto = [r.lumaY, r.lumaH, +l.white, l.bad_pct, l.bad_white, l.bad_black, l.mean, r.pal.fgIdx, +r.pal.halo].join(' ');
    if (voluto !== avuto) { out.push('colore (y h bianco bad bw bb media fg bordo): pagina ' + avuto + ', orologio ' + voluto); }
  }
  return out.join('; ');
}

/* foto a caso: ogni colore vicino a ogni altro, per il campionamento 1 su 2 e per i bordi del cerchio */
function fotoACaso(plat) {
  var b = Buffer.alloc(PLAT[plat].bytes), s = 20261227, i, f = path.join(OUT, 'preview_oracle_caso.' + PLAT[plat].ext);
  for (i = 0; i < b.length; i++) { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; b[i] = s >>> 24; }
  fs.writeFileSync(f, b);
  return f;
}

var tenuti = {};                                         /* per la prova dell'allarme: gli schermi gia' chiesti */
Object.keys(PLAT).forEach(function (plat) {
  var foto = ['demo_1', 'demo_2'].map(function (n) { return path.join(APP, 'resources', 'photos', n + '.' + PLAT[plat].ext); });
  var t0 = Date.now(), n = 0, diversi = 0, pieni = {};
  foto.push(fotoACaso(plat), null);
  tenuti[plat] = [];
  foto.forEach(function (f, giro) {
    var elenco = casi(giro, !f), raw = f ? new Uint8Array(fs.readFileSync(f)) : null;
    orologio(plat, f, elenco).forEach(function (v, i) {
      var d = confronta(plat, raw, elenco[i], v), c = elenco[i];
      n++;
      pieni[c[4] + ',' + c[5] + ',' + c[6]] = 1;
      tenuti[plat].push([raw, c, v]);
      if (d && ++diversi <= MAX_RIGHE) { console.log('DIVERSO ' + plat + ' ' + (f ? path.basename(f) : 'senza foto') + ' [' + c.join(' ') + ']: ' + d); }
    });
  });
  check(diversi === 0, plat + ': ' + diversi + ' disegni diversi su ' + n);
  check(n === 264, plat + ': ' + n + ' disegni invece di 264');
  check(Object.keys(pieni).length === 60, plat + ': ' + Object.keys(pieni).length + ' terne stile, colore, bordo invece di 60');
  console.log('test_preview_oracle: ' + plat + ' ' + n + ' disegni, ' + diversi + ' diversi, ' + (Date.now() - t0) + ' ms');
});

/* ---- l'allarme: un guasto per volta nell'anteprima, su tutti i disegni finche' uno esce diverso ---- */

var GUASTI = [
  ['cifre una riga piu\' in basso', ['emery', 'flint', 'gabbro'], function (p) { V.LAYOUT[p].a_fill_y++; }, function (p) { V.LAYOUT[p].a_fill_y--; }],
  ['minuti di «Ora grande» una riga piu\' in basso', ['emery', 'flint', 'gabbro'], function (p) { V.LAYOUT[p].b_mm_fill_y++; }, function (p) { V.LAYOUT[p].b_mm_fill_y--; }],
  ['fascia del colore due righe piu\' alta', ['emery', 'flint', 'gabbro'], function (p) { V.LAYOUT[p].info_h += 2; }, function (p) { V.LAYOUT[p].info_h -= 2; }],
  ['luma di un colore sbagliata', ['emery', 'gabbro'], function () { V.LUMA_SUN[21] += 64; }, function () { V.LUMA_SUN[21] -= 64; }],
  ['anello delle cifre piu\' sottile', ['emery', 'flint', 'gabbro'], function (p) { M[p === 'gabbro' ? 'emery' : p].anton.a.ring--; }, function (p) { M[p === 'gabbro' ? 'emery' : p].anton.a.ring++; }],
  ['cerchio piu\' largo di una colonna', ['gabbro'], function () { P.vero = P.roundMinX; P.roundMinX = function (y) { return Math.max(0, P.vero(y) - 1); }; }, function () { P.roundMinX = P.vero; }],
  ['maschera del cerchio assente', ['gabbro'], function () { P.veraAlfa = P.roundAlpha; P.roundAlpha = function (a) { return a; }; }, function () { P.roundAlpha = P.veraAlfa; }]
];
if (ko) { console.log('test_preview_oracle: allarme non provato, il confronto e\' gia\' rosso'); GUASTI = []; }
GUASTI.forEach(function (g) {
  g[1].forEach(function (plat) {
    var visto;
    function suona(t) { return confronta(plat, t[0], t[1], t[2]) !== ''; }
    g[2](plat);
    visto = tenuti[plat].some(suona);
    g[3](plat);
    check(visto, 'allarme muto su ' + plat + ': ' + g[0]);
    check(!tenuti[plat].slice(0, 12).some(suona), plat + ': dopo il guasto «' + g[0] + '» l\'anteprima non torna quella di prima');
  });
});

console.log('test_preview_oracle: ' + ok + ' ok, ' + ko + ' falliti');
process.exit(ko ? 1 : 0);
