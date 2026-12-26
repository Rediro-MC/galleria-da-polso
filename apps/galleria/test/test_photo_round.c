/* test_photo_round.c — ui_photo_rnd.c compilato INALTERATO su host (S21, specifica §4): la foto del Pebble Round 2 dal
 * telefono (sync_proto.c vero) al persist (storage.c vero), al blocco residente a 6 bit e da li' ai pixel. Il disegno e il
 * framebuffer rotondo sono finti (shim/gfx_fake.c): ritaglio dalla formula, righe di guardia, allocazioni contate.
 *
 * Tre bersagli dallo stesso file, tutti con AddressSanitizer e UBSan:
 *   test_photo_round         come la build di release;
 *   test_photo_round_check   con GALLERIA_DEBUG_ROUND=1 (D234): le righe `rnd:` dicono il vero;
 *   test_photo_round_alarm   con GALLERIA_DEBUG_ROUND=2: due pixel guastati apposta, e l'allarme deve suonare.
 *
 * Non copre: i tempi, il disegno del firmware vero, la compattazione del file persist (§8.2, in emulatore). */
#include <pebble.h>
#include <stdio.h>
#include "ui_photo.h"
#include "photo_codec.h"
#include "round_geom.h"
#include "storage.h"
#include "settings.h"
#include "sync_proto.h"
#include "look.h"
#include "crc.h"
#include "round_ref.h"

static int g_ok, g_fail;
#define CHECK(cond) do { if (cond) { g_ok++; } else { g_fail++; printf("FAIL %s:%d: %s\n", __FILE__, __LINE__, #cond); } } while (0)
#define CHECK_EQ(a, b) do { long long _a = (long long)(a), _b = (long long)(b); if (_a == _b) { g_ok++; } else { g_fail++; printf("FAIL %s:%d: %s = %lld, atteso %s = %lld\n", __FILE__, __LINE__, #a, _a, #b, _b); } } while (0)

#if defined(GALLERIA_DEBUG_ROUND)
#define CHECK_BUILD 1                          /* ci sono le righe `rnd:` */
#define ALARM       (GALLERIA_DEBUG_ROUND >= 2)
#else
#define CHECK_BUILD 0
#define ALARM       0
#endif

#define FMT_R       PHOTO_FMT_RAW6_ROUND_260
#define SLOTS       GAL_MAX_SLOTS
#define SCREEN      GRect(0, 0, REF_SIDE, REF_SIDE)
#define LOG_MAX     87                         /* oltre, il firmware taglia il corpo di APP_LOG (regola 11) */

static GContext *const CTX = NULL;             /* opaco: il finto non lo guarda */
static uint8_t g_idx[REF_PIXELS];              /* gli indici della foto corrente */
static uint8_t g_raw[REF_BYTES];               /* la stessa, impacchettata raw6r */
static uint32_t g_crc;

static uint32_t seed_of(uint8_t slot) {
  return 1000u + slot;
}

static void mk_photo(uint32_t seed) {
  ref_fill_lcg(g_idx, seed);
  CHECK_EQ(ref_pack(g_idx, g_raw), REF_BYTES);
  g_crc = crc32_update(0, g_raw, REF_BYTES);
}

/* ---- ambiente di sync_proto.c ---- */

void sync_env_album_changed(void) {}
void sync_env_settings_changed(const GalSettings *before) {}
void sync_env_progress(uint8_t index, uint8_t count) {}

/* ---- pixel attesi ---- */

/* Il pixel della foto come deve stare nel framebuffer; con GALLERIA_DEBUG_ROUND=2 il C ne guasta due di proposito. */
static uint8_t want_px(int x, int y) {
  uint8_t v = (uint8_t)(0xC0 | g_idx[y * REF_SIDE + x]);
  if (ALARM && x == 130 && (y == 60 || y == 200)) {
    v ^= 0x15;
  }
  return v;
}

/* Righe [y0, y1): la foto, sui soli pixel visibili. Tutto il resto del framebuffer, e le guardie: intatto. */
static int diff_photo(int y0, int y1) {
  int bad = gfx_guards_ok() ? 0 : 1000000;
  for (int y = 0; y < REF_SIDE; y++) {
    for (int x = 0; x < REF_SIDE; x++) {
      const uint8_t want = (y >= y0 && y < y1 && ref_visible(x, y)) ? want_px(x, y) : GFX_SENT;
      bad += (gfx_px(x, y) != want);
    }
  }
  return bad;
}

/* Righe [y0, y1) tutte nere dentro il cerchio, il resto intatto. */
static int diff_black(int y0, int y1) {
  int bad = gfx_guards_ok() ? 0 : 1000000;
  for (int y = 0; y < REF_SIDE; y++) {
    for (int x = 0; x < REF_SIDE; x++) {
      bad += (gfx_px(x, y) != ((y >= y0 && y < y1 && ref_visible(x, y)) ? 0xC0 : GFX_SENT));
    }
  }
  return bad;
}

static void clean_screen(void) {
  gfx_reset();
  gfx_poison_after_draw(true);                 /* ogni striscia viene sporcata dopo l'uso: nessun resto puo' passare inosservato */
}

#if CHECK_BUILD
/* ---- la riga `rnd: fb` attesa (build di prova, D234) ---- */

/* CRC-32 dei 6 bit di colore dei pixel che il firmware mostra nelle righe [y0, y1), e quanti sono: lo stesso conto di
 * round_parse.py. La maschera e' quella in vigore nel finto, non la tabella: fuori dalle colonne memorizzate, nero. */
static uint32_t visible_crc(int y0, int y1, int *vis) {
  static uint8_t row[REF_SIDE];
  uint32_t crc = 0;
  *vis = 0;
  for (int y = y0; y < y1; y++) {
    const int x0 = ref_min_x(y) / 4 * 4;
    uint32_t n = 0;
    for (int x = gfx_min_x(y); x <= gfx_max_x(y); x++) {
      row[n++] = (x >= x0 && x < REF_SIDE - x0) ? (want_px(x, y) & 0x3F) : 0;
    }
    crc = crc32_update(crc, row, n);
    *vis += (int)n;
  }
  return crc;
}

/* L'ultima `rnd: fb` e' quella giusta, parola per parola. alfa_y >= 0: il pixel (130, alfa_y) ha perso l'opacita'
 * (gfx_taint_on_capture) e sta nella prima riga diversa. */
static void check_fb_line_alfa(char which, int y0, int y1, int alfa_y) {
  int vis = 0;
  const uint32_t crc = visible_crc(y0, y1, &vis);
  int bad = alfa_y >= 0, at_x = alfa_y >= 0 ? 130 : -1, at_y = alfa_y;
  for (int k = 0; ALARM && k < 2; k++) {       /* i due pixel guastati apposta */
    const int y = k ? 200 : 60;
    if (y >= y0 && y < y1) {
      bad++;
      if (at_x < 0) {
        at_x = 130;
        at_y = y;
      }
    }
  }
  char want[128];
  snprintf(want, sizeof(want), "rnd: fb %c y=%d+%d vis=%d crc=%08x alfa=%d at=%d,%d bad=%d", which, y0, y1 - y0, vis,
           (unsigned)crc, alfa_y >= 0, at_x, at_y, bad);
  CHECK_EQ(shim_log_find(want), 1);
  const char *got = shim_log_find_last("rnd: fb ");
  CHECK(got != NULL && strcmp(got, want) == 0);
  CHECK(got != NULL && strlen(got) <= LOG_MAX);
  if (!got || strcmp(got, want) != 0) {
    printf("  letta:  %s\n  attesa: %s\n", got ? got : "(nessuna)", want);
  }
  CHECK(!gfx_captured());                      /* rilasciato: altrimenti l'ora non si disegnerebbe */
}

static void check_fb_line(char which, int y0, int y1) {
  check_fb_line_alfa(which, y0, y1, -1);
}
#endif

/* ---- memoria ---- */

static void test_alloc_failures(void) {
  CHECK_EQ(ui_photo_native_format(), 3);
  CHECK_EQ(photo_format_length(ui_photo_native_format()), 40680);
  /* manca la foto (1) o la striscia (2), o la striscia non ha 260 byte per riga (3): false, niente resta allocato, si disegna
   * nero e si puo' riprovare */
  for (int k = 1; k <= 3; k++) {
    gfx_reset();
    shim_log_reset();
    gfx_fail_alloc_at(k <= 2 ? k : 0);
    gfx_pad_rows(k == 3 ? 4 : 0);
    CHECK(!ui_photo_init());
    CHECK_EQ(gfx_live(), 0);
    CHECK_EQ(shim_log_find("photo: round alloc failed"), 1);
    CHECK_EQ(shim_log_errors(), 1);
    CHECK(strlen(shim_log_last()) <= LOG_MAX);
    CHECK(ui_photo_data(NULL) == NULL);
    CHECK_EQ(ui_photo_size().w, 0);
    CHECK_EQ(ui_photo_size().h, 0);
    CHECK(!ui_photo_load_resource(RESOURCE_ID_DEMO_1_RAW6R));
    CHECK(!ui_photo_load_persist(0, &storage_manifest()->slots[0]));
    CHECK(!ui_photo_is_loaded());
    ui_photo_set_band(0, 106);
    ui_photo_clear();
    ui_photo_draw_full(CTX, SCREEN);
    CHECK_EQ(diff_black(0, 260), 0);
    gfx_reset();
    ui_photo_draw_band(CTX, GRect(0, 0, 260, 106));
    CHECK_EQ(diff_black(0, 106), 0);
    CHECK_EQ(gfx_draws(), 0);
  }
  gfx_reset();
  CHECK(ui_photo_init());
  CHECK_EQ(gfx_live(), 2);                     /* un blocco e una striscia, e basta ... */
  CHECK_EQ(gfx_alloc_size(0), 40680);          /* ... il blocco grande per primo (regola 13) */
  CHECK_EQ(gfx_alloc_size(1), 2080);
  CHECK(ui_photo_init());                      /* la seconda volta non alloca */
  CHECK_EQ(gfx_live(), 2);
  uint16_t stride = 99;
  CHECK(ui_photo_data(&stride) != NULL);
  CHECK_EQ(stride, 0);                         /* raw6r non ha un passo di riga */
  CHECK_EQ(ui_photo_size().w, 260);
  CHECK_EQ(ui_photo_size().h, 260);
  /* appena creata: tutta a zero (la luma la legge anche prima della prima foto), nera, non caricata */
  int dirty = 0;
  for (uint32_t i = 0; i < REF_BYTES; i++) {
    dirty += (ui_photo_data(NULL)[i] != 0);
  }
  CHECK_EQ(dirty, 0);
  CHECK(!ui_photo_is_loaded());
  ui_photo_draw_full(CTX, SCREEN);
  CHECK_EQ(diff_black(0, 260), 0);
}

/* ---- risorsa demo ---- */

static void test_resource(void) {
  mk_photo(1);
  shim_set_resource(RESOURCE_ID_DEMO_1_RAW6R, g_raw, REF_BYTES, 0);
  CHECK(ui_photo_load_resource(RESOURCE_ID_DEMO_1_RAW6R));
  CHECK(ui_photo_is_loaded());
  CHECK(memcmp(ui_photo_data(NULL), g_raw, REF_BYTES) == 0);

  clean_screen();
  ui_photo_draw_full(CTX, SCREEN);
  CHECK_EQ(diff_photo(0, 260), 0);
  CHECK_EQ(gfx_draws(), 33);                   /* 260 righe, 8 per volta */
  CHECK_EQ(gfx_fills(), 0);
  CHECK_EQ(gfx_bad_ops(), 0);
  CHECK_EQ(gfx_live(), 2);                     /* nessuna allocazione nel disegno */

  /* rettangolo diverso dallo schermo (difesa): prima nero, poi comunque tutta la foto fino alla riga 259 */
  clean_screen();
  ui_photo_draw_full(CTX, GRect(0, 0, 260, 161));
  CHECK_EQ(diff_photo(0, 260), 0);
  CHECK_EQ(gfx_fills(), 1);

  /* risorsa che manca, di un'altra misura (anche il raw6 del Time 2) o letta a meta': non caricata, nera */
  static const size_t LEN[] = { 0, 34200, REF_BYTES - 1, REF_BYTES + 1 };
  for (unsigned i = 0; i < sizeof(LEN) / sizeof(LEN[0]); i++) {
    shim_set_resource(RESOURCE_ID_DEMO_1_RAW6R, g_raw, REF_BYTES, 0);
    CHECK(ui_photo_load_resource(RESOURCE_ID_DEMO_1_RAW6R));
    shim_set_resource(RESOURCE_ID_DEMO_1_RAW6R, g_raw, LEN[i], 0);
    shim_log_reset();
    CHECK(!ui_photo_load_resource(RESOURCE_ID_DEMO_1_RAW6R));
    CHECK_EQ(shim_log_find("photo: resource "), 1);
    CHECK_EQ(shim_log_errors(), 1);
    CHECK(!ui_photo_is_loaded());
    clean_screen();
    ui_photo_draw_full(CTX, SCREEN);
    CHECK_EQ(diff_black(0, 260), 0);
  }
  shim_set_resource(RESOURCE_ID_DEMO_1_RAW6R, g_raw, REF_BYTES, 1);
  CHECK(!ui_photo_load_resource(RESOURCE_ID_DEMO_1_RAW6R));
  CHECK(!ui_photo_is_loaded());
  CHECK_EQ(ui_photo_data(NULL)[0], 0);         /* mai una foto parziale: il blocco torna a zero */
  CHECK_EQ(ui_photo_data(NULL)[REF_BYTES - 1], 0);
}

/* ---- fascia dinamica ---- */

static void test_bands(void) {
  mk_photo(2);
  shim_set_resource(RESOURCE_ID_DEMO_2_RAW6R, g_raw, REF_BYTES, 0);
  CHECK(ui_photo_load_resource(RESOURCE_ID_DEMO_2_RAW6R));
  /* {y, h} chiesti e {prima, ultima+1} attese */
  static const struct { int16_t y, h, y0, y1; } B[] = {
    { 0, 106, 0, 106 }, { 154, 106, 154, 260 }, { 150, 110, 150, 260 }, { 118, 142, 118, 260 }, { 95, 106, 95, 201 },
    { 0, 147, 0, 147 }, { 113, 147, 113, 260 }, { 0, 260, 0, 260 },
    { 0, 1, 0, 1 }, { 3, 1, 3, 4 }, { 1, 8, 1, 9 }, { 7, 17, 7, 24 }, { 252, 8, 252, 260 }, { 251, 9, 251, 260 }, { 259, 1, 259, 260 },
    { -5, 20, 0, 15 }, { 250, 50, 250, 260 }, { -10, 300, 0, 260 },           /* ritagliate allo schermo */
    { 0, 0, 0, 260 }, { 40, -3, 0, 260 }, { 260, 20, 0, 260 }, { -20, 20, 0, 260 },   /* nessuna fascia: tutta la foto */
  };
  for (unsigned i = 0; i < sizeof(B) / sizeof(B[0]); i++) {
    clean_screen();
    ui_photo_set_band(B[i].y, B[i].h);
    ui_photo_draw_band(CTX, GRect(0, B[i].y, 260, B[i].h));
    const int bad = diff_photo(B[i].y0, B[i].y1);
    if (bad) {
      printf("fascia y=%d h=%d\n", B[i].y, B[i].h);
    }
    CHECK_EQ(bad, 0);
    CHECK_EQ(gfx_bad_ops(), 0);
    CHECK_EQ(gfx_fills(), 0);
  }
  /* la fascia non tocca il disegno intero, e resta quando la foto cambia */
  ui_photo_set_band(154, 106);
  clean_screen();
  ui_photo_draw_full(CTX, SCREEN);
  CHECK_EQ(diff_photo(0, 260), 0);
  mk_photo(3);
  shim_set_resource(RESOURCE_ID_DEMO_1_RAW6R, g_raw, REF_BYTES, 0);
  CHECK(ui_photo_load_resource(RESOURCE_ID_DEMO_1_RAW6R));
  clean_screen();
  ui_photo_draw_band(CTX, GRect(0, 154, 260, 106));
  CHECK_EQ(diff_photo(154, 260), 0);
  /* senza foto la fascia va comunque ripulita: mai cifre sopra cifre */
  ui_photo_clear();
  CHECK(!ui_photo_is_loaded());
  clean_screen();
  ui_photo_draw_band(CTX, GRect(0, 154, 260, 106));
  CHECK_EQ(diff_black(154, 260), 0);
}

/* Un firmware che mostrasse piu' colonne, uguali sui due lati o no: dentro le colonne memorizzate i pixel veri, fuori il nero,
 * mai i resti di un'altra riga (la striscia viene sporcata con 0xEE dopo ogni disegno). Nella build di prova `rnd: fb` conta i
 * pixel che il FIRMWARE mostra, non quelli della nostra tabella. */
static void test_wider_mask(void) {
  mk_photo(4);
  shim_set_resource(RESOURCE_ID_DEMO_1_RAW6R, g_raw, REF_BYTES, 0);
  static const struct { int a, b, black; } W[] = { { 5, 5, 1000 }, { 5, 0, 500 }, { 0, 5, 500 } };
  for (unsigned i = 0; i < sizeof(W) / sizeof(W[0]); i++) {
    CHECK(ui_photo_load_resource(RESOURCE_ID_DEMO_1_RAW6R));
    clean_screen();
    gfx_widen_mask(W[i].a, W[i].b);
    shim_log_reset();
    ui_photo_draw_full(CTX, SCREEN);
    int bad = 0, black = 0;
    for (int y = 0; y < REF_SIDE; y++) {
      const int x0 = ref_min_x(y) / 4 * 4;
      for (int x = gfx_min_x(y); x <= gfx_max_x(y); x++) {
        const bool stored = x >= x0 && x < REF_SIDE - x0;
        bad += (gfx_px(x, y) != (stored ? want_px(x, y) : 0xC0));
        black += !stored;
      }
    }
    CHECK_EQ(bad, 0);
    CHECK(black > W[i].black);                 /* la prova non e' vuota */
    CHECK(gfx_guards_ok());
#if CHECK_BUILD
    check_fb_line('F', 0, 260);
#endif
  }
  gfx_reset();
}

/* ---- dal telefono al persist, riavvio, rilettura, disegno ---- */

/* Manda la foto corrente allo slot con il protocollo vero: 10 messaggi, 9 da 4.096 B e l'ultimo da 3.816. */
static void sync_photo(uint8_t slot) {
  static SyncOut out;
  SyncIn b = {
    .msg = SYNC_MSG_PHOTO_BEGIN, .fields = SYNC_F_SLOT | SYNC_F_PHOTO_ID | SYNC_F_FORMAT | SYNC_F_LENGTH | SYNC_F_CRC,
    .slot = slot, .photo_id = 0x5000u + slot, .format = FMT_R, .length = REF_BYTES, .crc = g_crc,
  };
  CHECK_EQ(sync_proto_handle(&b, &out), SYNC_ACT_SEND);
  CHECK_EQ(out.code, SYNC_CODE_OK);
  int msgs = 0, replies = 0;
  uint16_t last = 0;
  for (uint32_t off = 0; off < REF_BYTES; off += last) {
    last = (REF_BYTES - off > SYNC_MAX_CHUNK_BYTES) ? (uint16_t)SYNC_MAX_CHUNK_BYTES : (uint16_t)(REF_BYTES - off);
    SyncIn d = {
      .msg = SYNC_MSG_PHOTO_DATA, .fields = SYNC_F_SLOT | SYNC_F_OFFSET | SYNC_F_DATA,
      .slot = slot, .offset = off, .data = g_raw + off, .data_len = last,
    };
    replies += (sync_proto_handle(&d, &out) != SYNC_ACT_NONE);
    msgs++;
  }
  CHECK_EQ(msgs, 10);
  CHECK_EQ(last, 3816);
  CHECK_EQ(replies, 0);
  SyncIn e = { .msg = SYNC_MSG_PHOTO_END, .fields = SYNC_F_SLOT | SYNC_F_PHOTO_ID, .slot = slot, .photo_id = 0x5000u + slot };
  CHECK_EQ(sync_proto_handle(&e, &out), SYNC_ACT_SEND);
  CHECK_EQ(out.code, SYNC_CODE_OK);
}

static void test_twelve_photos(void) {
  shim_persist_reset();
  shim_set_quota(1024u * 1024u);
  CHECK(storage_init());
  settings_init();
  sync_proto_init(FMT_R, SYNC_MAX_CHUNK_BYTES);
  static SyncOut out;
  SyncIn req = { .msg = SYNC_MSG_SYNC_REQUEST, .fields = SYNC_F_COUNT, .count = SLOTS };
  CHECK_EQ(sync_proto_handle(&req, &out), SYNC_ACT_SEND);
  for (uint8_t k = 0; k < SLOTS; k++) {
    mk_photo(seed_of(k));
    sync_photo(k);
  }
  CHECK_EQ(storage_valid_slots(), 12);
  CHECK_EQ(shim_key_count(), 12 * 159 + 2);    /* 1.908 chunk + schema + manifest */
  for (uint8_t k = 0; k < SLOTS; k++) {
    CHECK_EQ(shim_key_len(GAL_KEY_CHUNK(k, 157)), 256);
    CHECK_EQ(shim_key_len(GAL_KEY_CHUNK(k, 158)), 232);
    CHECK(!shim_key_exists(GAL_KEY_CHUNK(k, 159)));
  }

  CHECK(storage_init());                       /* riavvio: si rilegge tutto dal persist */
  CHECK_EQ(storage_valid_slots(), 12);
  for (uint8_t k = 0; k < SLOTS; k++) {
    mk_photo(seed_of(k));
    const GalSlotMeta *m = &storage_manifest()->slots[k];
    CHECK_EQ(m->format, 3);
    CHECK_EQ(m->length, 40680);
    CHECK_EQ(m->crc32, g_crc);
    shim_lookup_reset();
    shim_log_reset();
    CHECK(ui_photo_load_persist(k, m));
    CHECK_EQ(shim_lookup_count(), 159);        /* una ricerca per chunk (F16) ... */
    CHECK_EQ(shim_lookup_missing(), 0);        /* ... e nessuna a vuoto */
    char line[64];
    snprintf(line, sizeof(line), "photo: slot %u persist crc ok 159 ch ", (unsigned)k);
    CHECK_EQ(shim_log_find(line), 1);          /* la riga che leggono gli strumenti */
    CHECK_EQ(shim_log_errors(), 0);
    CHECK(memcmp(ui_photo_data(NULL), g_raw, REF_BYTES) == 0);
    clean_screen();
    ui_photo_draw_full(CTX, SCREEN);
    CHECK_EQ(diff_photo(0, 260), 0);
  }
}

/* Dopo test_twelve_photos: 12 foto nel persist, a video quella dello slot 11. */
static void test_persist_errors(void) {
  const GalManifest *man = storage_manifest();
  /* metadati di un altro formato, di un'altra lunghezza o di uno slot vuoto: la foto a video resta */
  mk_photo(seed_of(11));
  GalSlotMeta m = man->slots[0];
  m.format = PHOTO_FMT_RAW6_200x228;
  CHECK(!ui_photo_load_persist(0, &m));
  m.length = 34200;                            /* una raw6 vera, con la sua lunghezza */
  CHECK(!ui_photo_load_persist(0, &m));
  m = man->slots[0];
  m.length = 34200;
  CHECK(!ui_photo_load_persist(0, &m));
  m = man->slots[0];
  m.state = GAL_SLOT_EMPTY;
  CHECK(!ui_photo_load_persist(0, &m));
  CHECK(!ui_photo_load_persist(0, NULL));
  CHECK(ui_photo_is_loaded());
  clean_screen();
  ui_photo_draw_full(CTX, SCREEN);
  CHECK_EQ(diff_photo(0, 260), 0);

  /* CRC sbagliato: nera, e la riga lo dice */
  m = man->slots[0];
  m.crc32 ^= 1u;
  shim_log_reset();
  CHECK(!ui_photo_load_persist(0, &m));
  CHECK_EQ(shim_log_find("photo: slot 0 persist crc MISMATCH 159 ch "), 1);
  CHECK(!ui_photo_is_loaded());
  clean_screen();
  ui_photo_draw_full(CTX, SCREEN);
  CHECK_EQ(diff_black(0, 260), 0);
  mk_photo(seed_of(0));
  CHECK(ui_photo_load_persist(0, &man->slots[0]));   /* con il CRC giusto si ricarica */

  /* chunk mancante in mezzo */
  persist_delete(GAL_KEY_CHUNK(2, 77));
  shim_log_reset();
  CHECK(!ui_photo_load_persist(2, &man->slots[2]));
  CHECK(shim_log_find("photo: slot 2 chunk 77 read ") == 1);
  CHECK_EQ(shim_log_errors(), 1);
  CHECK(!ui_photo_is_loaded());
  CHECK_EQ(ui_photo_data(NULL)[0], 0);         /* i 77 chunk letti prima non restano */

  /* un byte cambiato nell'ultimo chunk; ultimo chunk piu' corto; piu' lungo (256 B: i 24 di troppo non arrivano mai in memoria) */
  static uint8_t chunk[256];
  memset(chunk, 0xEE, sizeof(chunk));
  memcpy(chunk, shim_key_bytes(GAL_KEY_CHUNK(3, 158)), 232);
  chunk[231] ^= 1u;
  CHECK_EQ(persist_write_data(GAL_KEY_CHUNK(3, 158), chunk, 232), 232);
  CHECK(!ui_photo_load_persist(3, &man->slots[3]));
  chunk[231] ^= 1u;
  CHECK_EQ(persist_write_data(GAL_KEY_CHUNK(3, 158), chunk, 231), 231);
  CHECK(!ui_photo_load_persist(3, &man->slots[3]));
  CHECK_EQ(persist_write_data(GAL_KEY_CHUNK(3, 158), chunk, 256), 256);
  mk_photo(seed_of(3));
  CHECK(ui_photo_load_persist(3, &man->slots[3]));
  clean_screen();
  ui_photo_draw_full(CTX, SCREEN);
  CHECK_EQ(diff_photo(0, 260), 0);
}

/* I millisecondi della riga `photo: slot`: giusti a cavallo del secondo, 0 se l'orologio torna indietro. */
static void test_load_time(void) {
  const GalSlotMeta *m = &storage_manifest()->slots[0];
  shim_log_reset();
  shim_set_time_ms(1000, 900);
  shim_set_time_step_ms(1234);
  CHECK(ui_photo_load_persist(0, m));
  CHECK_EQ(shim_log_find("photo: slot 0 persist crc ok 159 ch 1234 ms "), 1);
  shim_set_time_step_ms(-1500);
  CHECK(ui_photo_load_persist(0, m));
  CHECK_EQ(shim_log_find("photo: slot 0 persist crc ok 159 ch 0 ms "), 1);
  shim_set_time_step_ms(0);
}

/* deinit dimentica anche la fascia: dopo un altro init, senza set_band, si disegna tutta la foto. */
static void test_restart(void) {
  mk_photo(5);
  shim_set_resource(RESOURCE_ID_DEMO_1_RAW6R, g_raw, REF_BYTES, 0);
  ui_photo_set_band(154, 106);
  ui_photo_deinit();
  CHECK_EQ(gfx_live(), 0);
  CHECK(ui_photo_init());
  CHECK(ui_photo_load_resource(RESOURCE_ID_DEMO_1_RAW6R));
  clean_screen();
  ui_photo_draw_band(CTX, GRect(0, 154, 260, 106));
  CHECK_EQ(diff_photo(0, 260), 0);
}

#if CHECK_BUILD
/* ---- build di prova (D234): le righe rnd: ---- */

/* La tabella contro la maschera del firmware: UNA volta sola in tutta l'esecuzione. Da chiamare al primo disegno intero. */
static void test_check_table_first(void) {
  mk_photo(1);
  shim_set_resource(RESOURCE_ID_DEMO_1_RAW6R, g_raw, REF_BYTES, 0);
  CHECK(ui_photo_load_resource(RESOURCE_ID_DEMO_1_RAW6R));
  shim_log_reset();
  clean_screen();
  if (ALARM) {
    gfx_widen_mask(1, 0);                      /* un firmware con un cerchio diverso, da un lato solo: anche qui si deve sentire */
  }
  ui_photo_draw_full(CTX, SCREEN);
  const char *tab = shim_log_find_last("rnd: tab ");
  CHECK(tab != NULL);
  if (tab) {
    CHECK(strlen(tab) <= LOG_MAX);
    if (ALARM) {
      /* 260 righe meno le 34 gia' intere: 113 larghe a sinistra e 113 a destra, tutte viste; 53.560 + 226 pixel */
      CHECK(strstr(tab, "rnd: tab fmt=5 vis=53786 ") == tab && strstr(tab, " at=0 bad=226") != NULL);
    } else {
      CHECK(strcmp(tab, "rnd: tab fmt=5 vis=53560 sum=e9bcc000 len=40680 at=-1 bad=0") == 0);
    }
  }
  gfx_reset();
}

static void test_check_lines(void) {
  char want[96];
  mk_photo(seed_of(1));
  shim_log_reset();
  CHECK(ui_photo_load_persist(1, &storage_manifest()->slots[1]));
  snprintf(want, sizeof(want), "rnd: res slot=1 src=p len=40680 crc=%08x bad=0", (unsigned)g_crc);
  CHECK_EQ(shim_log_find(want), 1);
  ui_photo_set_band(0, 106);
  clean_screen();
  ui_photo_draw_full(CTX, SCREEN);
  check_fb_line('F', 0, 260);
  ui_photo_draw_band(CTX, GRect(0, 0, 260, 106));
  check_fb_line('B', 0, 106);
  ui_photo_draw_full(CTX, SCREEN);             /* una riga per caricamento, non una per disegno */
  ui_photo_draw_band(CTX, GRect(0, 0, 260, 106));
  CHECK_EQ(shim_log_find("rnd: fb F"), 1);
  CHECK_EQ(shim_log_find("rnd: fb B"), 1);
  ui_photo_set_band(154, 106);                 /* fascia nuova: si ricontrollano il disegno intero e la fascia (L1-01) */
  ui_photo_draw_full(CTX, SCREEN);
  ui_photo_draw_band(CTX, GRect(0, 154, 260, 106));
  check_fb_line('B', 154, 260);
  CHECK_EQ(shim_log_find("rnd: fb F"), 2);     /* la seconda riga F e' uguale alla prima: stessa foto, stesso schermo */
  CHECK_EQ(shim_log_find("rnd: fb B"), 2);

  mk_photo(9);
  shim_set_resource(RESOURCE_ID_DEMO_2_RAW6R, g_raw, REF_BYTES, 0);
  CHECK(ui_photo_load_resource(RESOURCE_ID_DEMO_2_RAW6R));
  snprintf(want, sizeof(want), "rnd: res slot=255 src=r len=40680 crc=%08x bad=0", (unsigned)g_crc);
  CHECK_EQ(shim_log_find(want), 1);
  ui_photo_draw_full(CTX, SCREEN);
  check_fb_line('F', 0, 260);
  ui_photo_draw_band(CTX, GRect(0, 154, 260, 106));   /* anche la fascia si ricontrolla a ogni foto nuova, senza set_band */
  check_fb_line('B', 154, 260);

  /* un pixel visibile non opaco: `alfa` lo conta; il CRC, che guarda solo il colore, resta quello */
  shim_log_reset();
  CHECK(ui_photo_load_resource(RESOURCE_ID_DEMO_2_RAW6R));
  gfx_taint_on_capture(130, 10, 0x80);
  ui_photo_draw_full(CTX, SCREEN);
  check_fb_line_alfa('F', 0, 260, 10);
  gfx_taint_on_capture(0, 0, 0);

  CHECK_EQ(shim_log_find("rnd: tab "), 0);     /* solo al primo disegno dell'esecuzione (test_check_table_first) */

  /* framebuffer negato: un avviso con bad=1 in fondo, dove lo cerca il gate */
  shim_log_reset();
  CHECK(ui_photo_load_resource(RESOURCE_ID_DEMO_2_RAW6R));
  gfx_fail_capture(true);
  ui_photo_draw_full(CTX, SCREEN);
  const char *w = shim_log_find_last("framebuffer NULL");
  CHECK(w != NULL && strcmp(w + strlen(w) - 5, "bad=1") == 0);
  CHECK_EQ(shim_log_warnings(), 1);
  gfx_reset();
  /* CRC sbagliato: la riga rnd: res lo dice */
  GalSlotMeta m = storage_manifest()->slots[1];
  m.crc32 ^= 1u;
  shim_log_reset();
  CHECK(!ui_photo_load_persist(1, &m));
  CHECK_EQ(shim_log_find("rnd: res slot=1 src=p "), 1);
  CHECK_EQ(shim_log_find(" bad=1"), 1);
}
#endif

int main(void) {
  setvbuf(stdout, NULL, _IOLBF, 0);          /* anche su una pipe (CI): se il test cade, le righe FAIL sono gia' uscite */
  shim_set_log(getenv("GALLERIA_TEST_VERBOSE") != NULL);
  shim_persist_reset();
  shim_set_quota(1024u * 1024u);
  (void)storage_init();
  test_alloc_failures();
#if CHECK_BUILD
  test_check_table_first();
#endif
  test_resource();
  test_bands();
  test_wider_mask();
  test_twelve_photos();
  test_persist_errors();
  test_load_time();
#if CHECK_BUILD
  test_check_lines();
#else
  CHECK_EQ(shim_log_find("rnd: "), 0);         /* nella build di release nessuna riga di prova */
#endif
  test_restart();
  CHECK(!gfx_captured());
  ui_photo_deinit();
  CHECK_EQ(gfx_live(), 0);
  CHECK(ui_photo_data(NULL) == NULL);
  ui_photo_deinit();                           /* due volte: innocuo */
  CHECK_EQ(gfx_live(), 0);
  CHECK(ui_photo_init());                      /* e si puo' ricominciare */
  CHECK(!ui_photo_is_loaded());
  ui_photo_deinit();
  CHECK_EQ(gfx_live(), 0);
  printf("photo_round%s: %d ok, %d falliti\n", ALARM ? " (allarme)" : (CHECK_BUILD ? " (build di prova)" : ""), g_ok, g_fail);
  return g_fail ? 1 : 0;
}
