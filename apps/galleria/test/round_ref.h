/* round_ref.h — riferimento INDIPENDENTE per i test host dello schermo rotondo (S21, docs/design/galleria-s21-round2.md §2-3):
 * maschera dalla formula, impacchettamento raw6r scritto dalla specifica, immagine sintetica LCG. Non include niente di src/c:
 * se la tabella, l'impacchettamento o l'espansione del C cambiano di un solo valore, i test se ne accorgono. */
#ifndef GALLERIA_TEST_ROUND_REF_H
#define GALLERIA_TEST_ROUND_REF_H

#include <stdint.h>

#define REF_SIDE     260
#define REF_PIXELS   (REF_SIDE * REF_SIDE)    /* 67.600 */
#define REF_BYTES    40680u                   /* una foto raw6r */
#define REF_VISIBLE  53560u                   /* pixel dentro il cerchio */

/* Prima colonna visibile: min_x = 130 - ceil(sqrt(16900 - (129 - q)^2)), q = min(y, 259 - y). Esatta su 260 righe su 260
 * contro la maschera letta dal firmware (ricognizione A1, 26/12/2026). L'ultima colonna visibile e' 259 - min_x. */
static inline int ref_min_x(int y) {
  const int q = (y < REF_SIDE / 2) ? y : REF_SIDE - 1 - y;
  const int s2 = 16900 - (129 - q) * (129 - q);
  int c = 0;
  while (c * c < s2) {                        /* ceil(sqrt(s2)) in interi */
    c++;
  }
  return 130 - c;
}

static inline int ref_visible(int x, int y) {
  if (x < 0 || y < 0 || x >= REF_SIDE || y >= REF_SIDE) {
    return 0;
  }
  const int m = ref_min_x(y);
  return x >= m && x <= REF_SIDE - 1 - m;
}

/* Immagine sintetica: un indice 0..63 per ognuno dei 67.600 pixel, riga per riga, anche fuori dal cerchio. Lo stesso LCG di
 * test_photo_codec.c e di photo_prep.py: x = x * 1103515245 + 12345, indice = (x >> 16) & 63. */
static inline void ref_fill_lcg(uint8_t *idx, uint32_t seed) {
  for (uint32_t i = 0; i < REF_PIXELS; i++) {
    seed = seed * 1103515245u + 12345u;
    idx[i] = (uint8_t)((seed >> 16) & 63u);
  }
}

/* raw6r: di ogni riga le colonne da x0 (min_x arrotondato in giu' a un multiplo di 4) a 259 - x0, 4 pixel in 3 byte. I pixel
 * memorizzati ma invisibili portano il loro valore vero (D226). Ritorna i byte scritti (REF_BYTES). */
static inline uint32_t ref_pack(const uint8_t *idx, uint8_t *out) {
  uint32_t w = 0;
  for (int y = 0; y < REF_SIDE; y++) {
    const int x0 = ref_min_x(y) / 4 * 4;
    for (int x = x0; x < REF_SIDE - x0; x += 4) {
      const uint8_t *p = idx + y * REF_SIDE + x;
      out[w++] = (uint8_t)(p[0] << 2 | p[1] >> 4);
      out[w++] = (uint8_t)((p[1] & 15) << 4 | p[2] >> 2);
      out[w++] = (uint8_t)((p[2] & 3) << 6 | p[3]);
    }
  }
  return w;
}

#endif /* GALLERIA_TEST_ROUND_REF_H */
