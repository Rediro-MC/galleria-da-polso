/* ui_photo_rnd.c — la foto di sfondo sugli schermi ROTONDI (Pebble Round 2, 260×260): la stessa API di
 * ui_photo.h, compilata solo con PBL_ROUND (gli schermi rettangolari restano in ui_photo.c, che non cambia).
 * Specifica: docs/design/galleria-s21-round2.md §4.
 *
 * La foto resta in RAM com'è nel file: raw6r, 6 bit per pixel impacchettati, 40.680 B (round_geom.h). Una bitmap
 * a 8 bit a tutto schermo ne occuperebbe 67.640 e lascerebbe troppo poco heap. È UN solo blocco, allocato in
 * init() prima di ogni altra cosa (regola 13); risorsa e chunk del persist ci vengono letti dentro direttamente,
 * senza buffer d'appoggio e senza decodifica. Si espande a 8 bit solo mentre si disegna, 8 righe per volta, in una
 * striscia GBitmap 8 bit di 260×8 (2.080 B) creata anche lei in init(): graphics_draw_bitmap_in_rect ritaglia da
 * solo sul cerchio, quindi non si scrive mai fuori dalla memoria nostra. I margini della striscia fuori dalle
 * colonne memorizzate di una riga vengono messi a nero: se un giorno la maschera del firmware fosse più larga della
 * nostra tabella si vedrebbe nero, mai i resti di un'altra riga. Nessuna allocazione in update_proc (regola 3). */
#if defined(PBL_ROUND)
#include <pebble.h>
#include "ui_photo.h"
#include "photo_codec.h"
#include "round_geom.h"
#include "storage.h"
#include "crc.h"
#include "gal_log.h"

/* raw6r è definito per questo schermo: un altro rotondo non deve compilare in silenzio (regola 1). */
_Static_assert(ROUND_SIDE == PBL_DISPLAY_WIDTH && ROUND_SIDE == PBL_DISPLAY_HEIGHT, "raw6r e' definito per 260x260");
_Static_assert(ROUND_BYTES / GAL_CHUNK_BYTES < GAL_KEYS_PER_SLOT, "una foto raw6r sta nelle chiavi di uno slot");

#define STRIP_ROWS 8              /* righe espanse per volta */

static uint8_t *s_photo;          /* la foto residente: ROUND_BYTES byte raw6r */
static GBitmap *s_strip;          /* striscia 8 bit ROUND_SIDE × STRIP_ROWS: vive da init() a deinit() */
static bool     s_loaded;
static int16_t  s_band_y, s_band_h;   /* fascia dinamica in righe dello schermo; h 0 = nessuna (si disegna tutto) */
#ifdef GALLERIA_DEBUG_ROUND
/* Build di prova (prv_check_rows, più sotto): un controllo del disegno intero e uno della fascia dopo ogni foto
 * caricata o fascia cambiata; il confronto della tabella con la maschera del firmware una volta sola. */
static bool     s_check_full, s_check_band, s_check_tab_done;
static uint8_t  s_check_want[ROUND_SIDE];     /* la riga attesa, espansa dalla foto residente */
static uint8_t  s_check_got[ROUND_SIDE];      /* i 6 bit di colore dei pixel visibili letti dal framebuffer */
#endif

/* Millisecondi fra due letture di time_ms (una misura per caricamento, regola 11); mai negativo. */
static int32_t prv_elapsed_ms(time_t s0, uint16_t ms0) {
  time_t s1 = 0;
  uint16_t ms1 = 0;
  time_ms(&s1, &ms1);
  const int32_t dt = (int32_t)(s1 - s0) * 1000 + ((int32_t)ms1 - (int32_t)ms0);
  return dt < 0 ? 0 : dt;
}

uint8_t ui_photo_native_format(void) {
  return PHOTO_FMT_RAW6_ROUND_260;
}

bool ui_photo_init(void) {
  if (s_photo) {
    return true;
  }
  s_photo = malloc(ROUND_BYTES);                       /* il blocco più grande, per primo */
  if (s_photo) {
    s_strip = gbitmap_create_blank(GSize(ROUND_SIDE, STRIP_ROWS), GBitmapFormat8Bit);
  }
  /* La striscia deve avere esattamente un byte per pixel e 260 byte per riga: è ciò che prv_draw_rows scrive. */
  if (!s_photo || !s_strip || !gbitmap_get_data(s_strip) || gbitmap_get_bytes_per_row(s_strip) != ROUND_SIDE) {
    APP_LOG(APP_LOG_LEVEL_ERROR, "photo: round alloc failed (photo=%d strip=%d free=%u)", (int)(s_photo != NULL),
            (int)(s_strip != NULL), (unsigned)heap_bytes_free());
    ui_photo_deinit();                                 /* senza striscia non si disegna: sfondo nero */
    return false;
  }
  memset(s_photo, 0, ROUND_BYTES);                     /* indice 0 = nero */
  LOGV("photo: raw6r %u B strip %dx%d heap %u/%u", (unsigned)ROUND_BYTES, ROUND_SIDE, STRIP_ROWS,
       (unsigned)heap_bytes_used(), (unsigned)heap_bytes_free());
  return true;
}

void ui_photo_deinit(void) {
  if (s_strip) {
    gbitmap_destroy(s_strip);
    s_strip = NULL;
  }
  if (s_photo) {
    free(s_photo);
    s_photo = NULL;
  }
  s_loaded = false;
  s_band_y = 0;
  s_band_h = 0;
}

void ui_photo_clear(void) {
  s_loaded = false;
  if (s_photo) {
    memset(s_photo, 0, ROUND_BYTES);                   /* nero */
  }
}

/* Esito di un caricamento. Nella build di prova: una riga con il CRC-32 dei byte RESIDENTI (deve essere quello del
 * file raw6r; slot 255 e src r = risorsa demo, src p = persist) e il prossimo disegno intero e la prossima fascia
 * da controllare. */
static void prv_mark_loaded(bool ok, uint8_t slot, char src) {
  s_loaded = ok;
#ifdef GALLERIA_DEBUG_ROUND
  s_check_full = ok;
  s_check_band = ok;
  APP_LOG(APP_LOG_LEVEL_INFO, "rnd: res slot=%u src=%c len=%u crc=%08x bad=%u", (unsigned)slot, src,
          (unsigned)ROUND_BYTES, (unsigned)crc32_update(0, s_photo, ROUND_BYTES), ok ? 0u : 1u);
#else
  (void)slot;
  (void)src;
#endif
}

bool ui_photo_load_resource(uint32_t resource_id) {
  if (!s_photo) {
    return false;
  }
  ResHandle h = resource_get_handle(resource_id);
  const size_t rs = resource_size(h);
  if (rs != (size_t)ROUND_BYTES) {
    APP_LOG(APP_LOG_LEVEL_ERROR, "photo: resource %u unusable (size %u/%u)", (unsigned)resource_id, (unsigned)rs,
            (unsigned)ROUND_BYTES);
    ui_photo_clear();
    return false;
  }
  time_t s0 = 0;
  uint16_t ms0 = 0;
  time_ms(&s0, &ms0);                                  /* una misura per caricamento (regola 11) */
  /* UNA sola lettura dall'offset 0 (il costo cresce con l'offset: ricerca 04 F12), dritta nel blocco residente. */
  const size_t got = resource_load_byte_range(h, 0, s_photo, ROUND_BYTES);
  const bool ok = (got == (size_t)ROUND_BYTES);
  prv_mark_loaded(ok, 0xFF, 'r');
  LOGV("photo: resource %u loaded=%d (%u B, 1 read) %d ms heap %u/%u", (unsigned)resource_id, (int)ok, (unsigned)got,
       (int)prv_elapsed_ms(s0, ms0), (unsigned)heap_bytes_used(), (unsigned)heap_bytes_free());
  if (!ok) {
    ui_photo_clear();
  }
  return ok;
}

bool ui_photo_load_persist(uint8_t slot, const GalSlotMeta *meta) {
  if (!s_photo || !meta) {
    return false;
  }
  if (meta->state != GAL_SLOT_VALID || meta->format != PHOTO_FMT_RAW6_ROUND_260 || meta->length != ROUND_BYTES) {
    APP_LOG(APP_LOG_LEVEL_ERROR, "photo: slot %u meta unusable (state %u fmt %u/%u len %u/%u)", (unsigned)slot,
            (unsigned)meta->state, (unsigned)meta->format, (unsigned)PHOTO_FMT_RAW6_ROUND_260,
            (unsigned)meta->length, (unsigned)ROUND_BYTES);
    return false;                                      /* foto di prima intatta: nessuna lettura fatta */
  }
  time_t s0 = 0;
  uint16_t ms0 = 0;
  time_ms(&s0, &ms0);                                  /* una misura per caricamento (regola 11) */
  uint32_t off = 0;
  uint16_t i = 0;
  bool ok = true;
  while (off < ROUND_BYTES) {                          /* chunk in ordine crescente, nessun'altra chiave in mezzo (F16) */
    const uint16_t want = (ROUND_BYTES - off > GAL_CHUNK_BYTES) ? GAL_CHUNK_BYTES : (uint16_t)(ROUND_BYTES - off);
    /* Dritto nel blocco residente; cap = want: l'ultimo chunk (232 B) non può scrivere oltre la fine del blocco. */
    const int got = storage_read_chunk(slot, i, s_photo + off, want);
    if (got != (int)want) {
      APP_LOG(APP_LOG_LEVEL_ERROR, "photo: slot %u chunk %u read %d/%u", (unsigned)slot, (unsigned)i, got, (unsigned)want);
      ok = false;
      break;
    }
    off += want;
    i++;
  }
  ok = ok && crc32_update(0, s_photo, ROUND_BYTES) == meta->crc32;
  const int32_t dt = prv_elapsed_ms(s0, ms0);
  prv_mark_loaded(ok, slot, 'p');
  /* Una riga per caricamento da persist, uguale a quella degli schermi rettangolari (la leggono gli strumenti). */
  APP_LOG(APP_LOG_LEVEL_INFO, "photo: slot %u persist crc %s %u ch %d ms heap %u/%u",
          (unsigned)slot, ok ? "ok" : "MISMATCH", (unsigned)i, (int)dt,
          (unsigned)heap_bytes_used(), (unsigned)heap_bytes_free());
  if (!ok) {
    ui_photo_clear();                                  /* mai mostrare una foto parziale o corrotta */
  }
  return ok;
}

bool ui_photo_is_loaded(void) {
  return s_loaded;
}

void ui_photo_set_band(int16_t y0, int16_t h) {
  s_band_y = 0;
  s_band_h = 0;
  if (!s_photo || h <= 0) {
    return;
  }
  int16_t y1 = (int16_t)(y0 + h);
  if (y0 < 0) {
    y0 = 0;
  }
  if (y1 > ROUND_SIDE) {
    y1 = ROUND_SIDE;
  }
  if (y1 > y0) {
    s_band_y = y0;
    s_band_h = (int16_t)(y1 - y0);
  }
#ifdef GALLERIA_DEBUG_ROUND
  s_check_full = s_loaded;                             /* fascia nuova: il prossimo disegno intero e la prossima */
  s_check_band = s_loaded;                             /* fascia vanno ricontrollati */
#endif
}

static void prv_fill_black(GContext *ctx, GRect r) {
  graphics_context_set_fill_color(ctx, GColorBlack);
  graphics_fill_rect(ctx, r, 0, GCornerNone);
}

/* Disegna le righe [y0, y1) della foto (0 ≤ y0 < y1 ≤ ROUND_SIDE): 8 per volta, espanse nella striscia. */
static void prv_draw_rows(GContext *ctx, int16_t y0, int16_t y1) {
  uint8_t *sd = gbitmap_get_data(s_strip);
  const uint8_t *src = s_photo + round_row_offset((uint16_t)y0);
  graphics_context_set_compositing_mode(ctx, GCompOpAssign);
  for (int16_t y = y0; y < y1; y += STRIP_ROWS) {
    const int16_t rows = (int16_t)((y1 - y < STRIP_ROWS) ? (y1 - y) : STRIP_ROWS);
    for (int16_t r = 0; r < rows; r++) {
      const uint16_t yy = (uint16_t)(y + r);
      const uint8_t x0 = round_row_x0(yy);
      const uint8_t groups = round_row_groups(yy);
      uint8_t *row = sd + (uint16_t)r * ROUND_SIDE;
      if (x0) {                                        /* fuori dalle colonne memorizzate: nero, mai resti di un'altra riga */
        memset(row, PHOTO_PIXEL_OPAQUE, x0);
        memset(row + ROUND_SIDE - x0, PHOTO_PIXEL_OPAQUE, x0);
      }
      round_expand_row(src, row + x0, groups);
      src += (uint16_t)groups * 3u;
#if defined(GALLERIA_DEBUG_ROUND) && GALLERIA_DEBUG_ROUND >= 2
      if (yy == 60 || yy == 200) {
        row[ROUND_HALF] ^= 0x15u;                      /* guasto VOLUTO: il controllo deve dire bad diverso da 0 */
      }
#endif
    }
    graphics_draw_bitmap_in_rect(ctx, s_strip, GRect(0, y, ROUND_SIDE, rows));
  }
}

#ifdef GALLERIA_DEBUG_ROUND
/* Build di prova (GALLERIA_DEFINES="GALLERIA_DEBUG_ROUND=1"; =2 aggiunge un guasto voluto, per sapere che l'allarme
 * suona). Subito dopo il disegno delle righe [y0, y1), PRIMA che ui_time ci metta sopra l'ora, rilegge il
 * framebuffer. Tre righe di log, tutte con `bad=` in fondo (gli strumenti del gate lo cercano lì):
 *   rnd: tab fmt= vis= sum= len= at= bad=    una volta: la maschera del FIRMWARE (formato del framebuffer, pixel
 *        visibili, somma della sonda, byte del formato 3 che ne verrebbero) contro la nostra tabella; at = prima
 *        riga diversa (-1 nessuna), bad = righe diverse. Attesi fmt=5 vis=53560 sum=e9bcc000 len=40680 at=-1 bad=0.
 *   rnd: fb F|B y=<y0>+<righe> vis= crc= alfa= at=<x>,<y> bad=    F disegno intero, B fascia: vis = pixel visibili
 *        guardati; crc = CRC-32 dei 6 bit di colore di quei pixel, riga per riga da min_x a max_x (lo ricalcola
 *        Python espandendo il file raw6r con la tabella: è l'oracolo fuori dal C); alfa = pixel non opachi;
 *        bad = pixel diversi dalla foto residente, at = il primo (-1,-1 nessuno).
 *   rnd: res …  è in prv_mark_loaded.
 * Mai insieme a GALLERIA_DEBUG_TIMING: il controllo sta dentro il disegno e ne falsa i tempi. */
static void prv_check_rows(GContext *ctx, int16_t y0, int16_t y1, bool full) {
  GBitmap *fb = graphics_capture_frame_buffer(ctx);
  if (!fb) {
    APP_LOG(APP_LOG_LEVEL_WARNING, "rnd: fb %c y=%d+%d framebuffer NULL bad=1", full ? 'F' : 'B', (int)y0, (int)(y1 - y0));
    return;
  }
  if (!s_check_tab_done) {
    s_check_tab_done = true;
    unsigned vis = 0, len = 0, bad = 0;
    uint32_t sum = 0;
    int at = -1;
    for (int16_t y = 0; y < ROUND_SIDE; y++) {
      const GBitmapDataRowInfo ri = gbitmap_get_data_row_info(fb, (uint16_t)y);
      const int16_t min_x = round_row_min_x((uint16_t)y);
      if (ri.data && ri.max_x >= ri.min_x) {
        vis += (unsigned)(ri.max_x - ri.min_x + 1);
        sum = sum * 31u + (uint32_t)ri.min_x * 1000u + (uint32_t)ri.max_x;
        len += (unsigned)((((ri.max_x + 4) & ~3) - (ri.min_x & ~3)) / 4) * 3u;
      }
      if (!ri.data || ri.min_x != min_x || ri.max_x != ROUND_SIDE - 1 - min_x) {
        bad++;
        if (at < 0) {
          at = y;
        }
      }
    }
    APP_LOG(APP_LOG_LEVEL_INFO, "rnd: tab fmt=%d vis=%u sum=%08x len=%u at=%d bad=%u", (int)gbitmap_get_format(fb), vis,
            (unsigned)sum, len, at, bad);
  }
  unsigned vis = 0, alpha = 0, bad = 0;
  uint32_t crc = 0;
  int at_x = -1, at_y = -1;
  const uint8_t *src = s_photo + round_row_offset((uint16_t)y0);
  for (int16_t y = y0; y < y1; y++) {
    const uint16_t yy = (uint16_t)y;
    const GBitmapDataRowInfo ri = gbitmap_get_data_row_info(fb, yy);
    const uint8_t x0 = round_row_x0(yy);
    const int16_t x1 = (int16_t)(ROUND_SIDE - x0);
    round_expand_row(src, s_check_want + x0, round_row_groups(yy));
    src += round_row_bytes(yy);
    if (!ri.data || ri.max_x < ri.min_x) {
      continue;
    }
    uint16_t n = 0;
    for (int16_t x = ri.min_x; x <= ri.max_x; x++) {   /* la maschera del FIRMWARE: è ciò che si vede davvero */
      const uint8_t got = ri.data[x];
      s_check_got[n++] = (uint8_t)(got & 0x3Fu);
      if ((got & 0xC0u) != 0xC0u) {
        alpha++;
      }
      /* Fuori dalle colonne memorizzate non abbiamo pixel (può succedere solo se la tabella è sbagliata): lì ci va il nero. */
      const uint8_t want = (x >= x0 && x < x1) ? s_check_want[x] : (uint8_t)PHOTO_PIXEL_OPAQUE;
      if (got != want) {
        bad++;
        if (at_x < 0) {
          at_x = x;
          at_y = y;
        }
      }
    }
    vis += n;
    crc = crc32_update(crc, s_check_got, n);
  }
  graphics_release_frame_buffer(ctx, fb);
  APP_LOG(APP_LOG_LEVEL_INFO, "rnd: fb %c y=%d+%d vis=%u crc=%08x alfa=%u at=%d,%d bad=%u", full ? 'F' : 'B', (int)y0,
          (int)(y1 - y0), vis, (unsigned)crc, alpha, at_x, at_y, bad);
}
#endif

void ui_photo_draw_full(GContext *ctx, GRect full) {
  if (!s_photo || !s_loaded) {
    prv_fill_black(ctx, full);
    return;
  }
  if (full.size.w != ROUND_SIDE || full.size.h != ROUND_SIDE) {
    prv_fill_black(ctx, full);                         /* difensivo: nessun residuo fuori dalla foto */
  }
  prv_draw_rows(ctx, 0, ROUND_SIDE);                   /* sempre fino all'ultima riga: sotto la Quick View si vede ancora */
#ifdef GALLERIA_DEBUG_ROUND
  if (s_check_full) {
    s_check_full = false;
    prv_check_rows(ctx, 0, ROUND_SIDE, true);
  }
#endif
}

void ui_photo_draw_band(GContext *ctx, GRect band) {
  if (!s_photo || !s_loaded) {
    prv_fill_black(ctx, band);                         /* la fascia va SEMPRE ripulita: mai cifre sopra cifre */
    return;
  }
  if (s_band_h <= 0) {
    ui_photo_draw_full(ctx, GRect(0, 0, ROUND_SIDE, ROUND_SIDE));
    return;
  }
  prv_draw_rows(ctx, s_band_y, (int16_t)(s_band_y + s_band_h));
#ifdef GALLERIA_DEBUG_ROUND
  if (s_check_band) {
    s_check_band = false;
    prv_check_rows(ctx, s_band_y, (int16_t)(s_band_y + s_band_h), false);
  }
#endif
}

const uint8_t *ui_photo_data(uint16_t *stride) {
  if (stride) {
    *stride = 0;                                       /* raw6r non ha un passo di riga: le righe sono in round_geom.h */
  }
  return s_photo;
}

GSize ui_photo_size(void) {
  if (!s_photo) {
    return GSizeZero;
  }
  return GSize(ROUND_SIDE, ROUND_SIDE);
}

#endif /* PBL_ROUND */
