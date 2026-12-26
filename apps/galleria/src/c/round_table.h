/* round_table.h — GENERATO da tools/gen_round_table.py: NON modificare a mano (make -C test pagecheck lo verifica).
 * Maschera dello schermo rotondo 260x260 del Pebble Round 2 (piattaforma gabbro): prima colonna visibile, min_x,
 * delle righe 0..129. La riga y >= 130 e' uguale alla riga 259 - y e l'ultima colonna visibile e' 259 - min_x.
 * Letta dal firmware riga per riga (PebbleOS 4.44.3, emulatore, 26/12/2026). Da includere SOLO in round_geom.c. */
#ifndef GALLERIA_ROUND_TABLE_H
#define GALLERIA_ROUND_TABLE_H

#define ROUND_TABLE_SIDE     260      /* lato dello schermo in pixel */
#define ROUND_TABLE_ROWS     130      /* righe nella tabella (meta' superiore) */
#define ROUND_TABLE_VISIBLE  53560u   /* pixel visibili */
#define ROUND_TABLE_BYTES    40680u   /* byte di una foto raw6r (formato 3) */
#define ROUND_TABLE_SUM      0xe9bcc000u   /* somma = somma * 31 + min_x * 1000 + max_x sulle 260 righe */

static const uint8_t ROUND_TABLE_MIN_X[ROUND_TABLE_ROWS] = {
  113, 107, 102,  98,  94,  90,  87,  85,  82,  80,
   77,  75,  73,  71,  69,  67,  65,  64,  62,  60,
   59,  57,  56,  54,  53,  52,  50,  49,  48,  46,
   45,  44,  43,  42,  41,  40,  39,  38,  37,  36,
   35,  34,  33,  32,  31,  30,  29,  29,  28,  27,
   26,  26,  25,  24,  23,  23,  22,  21,  21,  20,
   19,  19,  18,  18,  17,  16,  16,  15,  15,  14,
   14,  13,  13,  12,  12,  11,  11,  10,  10,  10,
    9,   9,   8,   8,   8,   7,   7,   6,   6,   6,
    5,   5,   5,   5,   4,   4,   4,   4,   3,   3,
    3,   3,   2,   2,   2,   2,   2,   1,   1,   1,
    1,   1,   1,   0,   0,   0,   0,   0,   0,   0,
    0,   0,   0,   0,   0,   0,   0,   0,   0,   0,
};

#endif /* GALLERIA_ROUND_TABLE_H */
