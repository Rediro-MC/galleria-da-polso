/* round_geom.c — vedi round_geom.h. Nessun pebble.h; solo tipi a larghezza fissa. */
#include "round_geom.h"
#include "round_table.h"

_Static_assert(ROUND_TABLE_SIDE == ROUND_SIDE && ROUND_TABLE_ROWS == ROUND_HALF && 2 * ROUND_HALF == ROUND_SIDE,
               "round_table.h e round_geom.h descrivono lo stesso schermo");
_Static_assert(ROUND_TABLE_BYTES == ROUND_BYTES && ROUND_TABLE_VISIBLE == ROUND_VISIBLE,
               "byte e pixel della tabella generata sono quelli dichiarati in round_geom.h");
_Static_assert(ROUND_SIDE % 4 == 0 && ROUND_MAX_GROUPS == ROUND_SIDE / 4,
               "le righe memorizzate sono gruppi interi da 4 pixel");
_Static_assert(ROUND_BYTES <= 65535u, "la lunghezza di una foto sta in GalSlotMeta.length (uint16)");

uint8_t round_row_min_x(uint16_t y) {
  if (y >= ROUND_SIDE) {
    y = ROUND_SIDE - 1;                  /* fuori schermo: difesa, vale come l'ultima riga */
  }
  return ROUND_TABLE_MIN_X[(y < ROUND_HALF) ? y : (uint16_t)(ROUND_SIDE - 1 - y)];
}

uint8_t round_rows_inset(int16_t y0, int16_t y1) {
  if (y0 < 0) {
    y0 = 0;
  }
  if (y1 > ROUND_SIDE) {
    y1 = ROUND_SIDE;
  }
  if (y0 >= y1) {
    return ROUND_HALF;
  }
  const uint8_t a = round_row_min_x((uint16_t)y0);
  const uint8_t b = round_row_min_x((uint16_t)(y1 - 1));
  return a > b ? a : b;
}

uint32_t round_row_offset(uint16_t y) {
  if (y > ROUND_SIDE) {
    y = ROUND_SIDE;
  }
  uint32_t off = 0;
  for (uint16_t j = 0; j < y; j++) {
    off += round_row_bytes(j);
  }
  return off;
}

void round_expand_row(const uint8_t *src, uint8_t *dst, uint16_t groups) {
  while (groups--) {
    const uint8_t b0 = src[0];
    const uint8_t b1 = src[1];
    const uint8_t b2 = src[2];
    dst[0] = (uint8_t)(0xC0u | (b0 >> 2));
    dst[1] = (uint8_t)(0xC0u | ((b0 & 3u) << 4) | (b1 >> 4));
    dst[2] = (uint8_t)(0xC0u | ((b1 & 15u) << 2) | (b2 >> 6));
    dst[3] = (uint8_t)(0xC0u | (b2 & 63u));
    src += 3;
    dst += 4;
  }
}
