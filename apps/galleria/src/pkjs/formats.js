/* formats.js — i formati delle foto (blocco 2, S21, D231): l'UNICO elenco del lato telefono, usato da album.js e
 * devserver.js. Modulo puro, ES5, senza stato. Un formato nuovo e' una riga qui, piu' i suoi gemelli: photo_codec.h
 * (PHOTO_FMT_*, photo_format_length), FMT_LEN di test/shim/fakewatch.js, test/fixture_photo.js (questi li confronta
 * test/test_formats.js), PLATFORM di test/shim/fake_pebble.js e tools/galleria_devserver.py (questi due no). La pagina
 * viaggia da sola nell'URL e ha i suoi numeri: FMT_LEN di config/page_core.js (lo confronta test/test_formats.js, S23).
 *   id   HELLO.FORMAT, PHOTO_BEGIN.FORMAT e suffisso della chiave galleria.v1.p<slot>.<id>
 *   ext  estensione del payload nel dev server (/photo/<slot>.<ext>)
 *   len  byte del payload, sempre gli stessi per ogni foto del formato
 *   tag  lettera del formato nel riepilogo dell'album (riga di log "[album] pronto")
 * Numeri e lunghezze sono permanenti: stanno negli album gia' salvati e sull'orologio. */
var LIST = [
  { id: 1, ext: 'raw6',  len: 34200, tag: '6' },   /* emery 200x228: 150 B x 228 righe */
  { id: 2, ext: 'raw1',  len: 3024,  tag: '1' },   /* flint 144x168: 18 B x 168 righe */
  { id: 3, ext: 'raw6r', len: 40680, tag: 'R' }    /* gabbro 260x260 rotondo: di ogni riga solo le colonne del cerchio, 6 bit a pixel */
];

/* La voce del formato `id`, o null se non esiste. Vale solo il NUMERO: la stringa '1' non e' un formato. */
function get(id) {
  var i;
  for (i = 0; i < LIST.length; i++) { if (LIST[i].id === id) { return LIST[i]; } }
  return null;
}

module.exports = { LIST: LIST, get: get };
