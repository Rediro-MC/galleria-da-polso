/* test_ui_time.c — l'ora sta dove deve stare (S22, docs/design/galleria-s22-round2-ora.md §3.8 e §6). ui_time.c, ui_time_rnd.h e
 * ui_digits.c compilati INALTERATI su PC con un disegno finto (shim/ui_gfx_fake.c) che registra dove cade l'inchiostro.
 * Tre bersagli dallo stesso file: test_ui_time_round (Pebble Round 2), test_ui_time (Pebble Time 2), test_ui_time_flint.
 *
 * Che cosa si pretende da ogni disegno (check_frame), con il nome che esce nelle righe FAIL:
 *   margine   tutto l'inchiostro ad almeno 6 px dal bordo del cerchio (sui rettangolari: dentro lo schermo)
 *   log       nessuna riga ERROR o WARNING: una strip rifiutata fa ripiegare in silenzio su un'altra disposizione
 *   testo     nessun testo piu' largo o piu' alto del suo box, nessun carattere senza glifo
 *   fascia    fuori dalla fascia che si ridisegna al minuto non cambia nulla: ci stanno solo le ore di «Ora grande», e un
 *             ridisegno di sola fascia le rimette identiche a dov'erano
 *   tocca     cifre, AM/PM, celle della riga info e contatore di sync non si sovrappongono
 *   coperto   con la Quick View niente inchiostro sotto il riquadro
 *   modo      la disposizione a video e' quella chiesta: taglia, glifi, ora giusta, riga info presente o assente
 *   posto     ogni cosa sta dove dice la specifica (§3.1-3.5): i numeri sono scritti qui, non presi dal C, perche' il confronto
 *             `geo:` del collaudo compila il programma host dagli stessi sorgenti dell'orologio e un numero sbagliato non lo vede.
 *             Con il bordo acceso l'alone deve esserci; il colore si decide sulle righe della fascia
 *
 * Con -DGALLERIA_DEBUG_GEOM=1 (solo Round 2) lo stesso file diventa il programma `ui_time_geo_round` per il collaudo in
 * emulatore: dati ora e impostazioni stampa le righe `geo:` che l'orologio scriverebbe nel log (in fondo al file).
 * Con -DEXPECT_RED il verdetto si rovescia: serve al guasto voluto GALLERIA_DEBUG_GEOM=2, che il test DEVE vedere. */
#include <pebble.h>
#include "ui_time.h"
#include "ui_digits.h"
#include "datefmt.h"
#include "timefmt.h"
#include "look.h"
#include "luma.h"
#include "ui_gfx_fake.h"
#if defined(PBL_ROUND)
#include "round_ref.h"
#endif

#if defined(PBL_ROUND)
#define NAME      "ui_time_round"
#define UNOB_QV   161                    /* righe libere con la Quick View aperta */
#define UNOB_LOW  157                    /* il minimo durante l'animazione */
#define MARGIN_SQ 6                      /* §3.8: la regola */
#define MARGIN_CI 6                      /* la stessa regola con la misura dell'emulatore (riga `ink:`) */
#define MARGIN_CI_DIGITS 7               /* le cifre oggi stanno un pixel piu' dentro: se calano lo si decide, non capita */
#elif defined(PBL_COLOR)
#define NAME      "ui_time"
#define UNOB_QV   169
#define UNOB_LOW  169
#define MARGIN_SQ 0
#define MARGIN_CI 0
#define MARGIN_CI_DIGITS 0
#else
#define NAME      "ui_time_flint"
#define UNOB_QV   117
#define UNOB_LOW  117
#define MARGIN_SQ 0
#define MARGIN_CI 0
#define MARGIN_CI_DIGITS 0
#endif

static struct tm g_tm;

static void set_time(int h, int m) {
  g_tm.tm_hour = h;
  g_tm.tm_min = m;
}
static void set_date(int y, int mo, int d) {               /* mo 0..11; il giorno della settimana lo calcola mktime */
  struct tm t = { .tm_year = y - 1900, .tm_mon = mo, .tm_mday = d, .tm_hour = 12, .tm_isdst = -1 };
  mktime(&t);
  g_tm.tm_year = t.tm_year;
  g_tm.tm_mon = t.tm_mon;
  g_tm.tm_mday = t.tm_mday;
  g_tm.tm_wday = t.tm_wday;
  g_tm.tm_yday = t.tm_yday;
}

static void world_reset(void) {
  g_world = (UiWorld) {
    .set = { .schema = GAL_SETTINGS_SCHEMA, .clock_mode = GAL_CLOCK_24H, .outline = GAL_OUTLINE_ALWAYS, .interval_min = 30,
             .shake_next = 1, .info_row = 15, .digit_style = GAL_STYLE_FILL_3D, .lang = GAL_LANG_EN },
    .unob_h = SCREEN_H, .cs = PreferredContentSizeLarge, .steps = 6532, .batt = { 100, false, false }, .connected = true,
    .locale = "en_US",
  };
  set_date(2026, 11, 26);
  set_time(12, 34);
}

/* Riparte da zero con il mondo di adesso, come all'avvio della watchface. */
static void restart(void) {
  ui_time_deinit();
  ui_time_set_sync_progress(0, 0);
  ui_time_init(NULL);
  ui_time_tick(&g_tm);
}

#if !(defined(GALLERIA_DEBUG_GEOM) && GALLERIA_DEBUG_GEOM == 1)

/* ---------------------------------------------------------------- guasti */

#if defined(EXPECT_RED)
#define ALARM true
#else
#define ALARM false
#endif

static const char *const FONT_NAME[GAL_FONT_COUNT] = { "anton", "bebas", "barlow", "leco", "francois", "staatliches" };
static const char *const LAY_NAME[3] = { "alto", "grande", "basso" };
enum { F_MARGIN, F_LOG, F_TEXT, F_BAND, F_TOUCH, F_COVER, F_MODE, F_PLACE, F_OTHER, F_KINDS };
static const char *const F_NAME[F_KINDS] = { "margine", "log", "testo", "fascia", "tocca", "coperto", "modo", "posto", "altro" };
static long g_fail[F_KINDS], g_frames;
static int g_sync_k, g_sync_n;                             /* sync in corso: k/n, 0 = no */

static uint8_t eff_layout(void) { return gal_look_resolve(&g_world.set, g_world.look).layout; }
static uint8_t eff_font(void)   { return gal_look_resolve(&g_world.set, g_world.look).font; }

__attribute__((format(printf, 2, 3))) static void fail(int kind, const char *fmt, ...) {
  if (g_fail[kind]++ >= 3 || ALARM) {
    return;                                                /* i primi tre per tipo bastano per capire */
  }
  char msg[200];
  va_list ap;
  va_start(ap, fmt);
  vsnprintf(msg, sizeof(msg), fmt, ap);
  va_end(ap);
  printf("FAIL %s: %s [%02d:%02d %s lz=%u %s %s stile=%u bordo=%u libere=%d cs=%d lingua=%u passi=%d bat=%u%s bt=%d sync=%d/%d "
         "%d/%d]\n", F_NAME[kind], msg, g_tm.tm_hour, g_tm.tm_min, g_world.set.clock_mode == GAL_CLOCK_12H ? "12h" : "24h",
         g_world.set.leading_zero, LAY_NAME[eff_layout()], FONT_NAME[eff_font()], g_world.set.digit_style, g_world.set.outline,
         g_world.unob_h, (int)g_world.cs, g_world.set.lang, (int)g_world.steps, g_world.batt.charge_percent,
         g_world.batt.is_charging ? "+" : "", (int)g_world.connected, g_sync_k, g_sync_n, g_tm.tm_mday, g_tm.tm_mon + 1);
}
#define CHECK(cond) do { if (!(cond)) { fail(F_OTHER, "%s:%d: %s", __FILE__, __LINE__, #cond); } } while (0)

/* ---------------------------------------------------------------- che cosa ci si aspetta a video */

/* L'ora scritta senza passare da timefmt.c. */
static void expected_time(char out[6], const char **ampm) {
  const bool h24 = g_world.set.clock_mode != GAL_CLOCK_12H;
  const bool zero = g_world.set.leading_zero == GAL_LZ_ON || (g_world.set.leading_zero == GAL_LZ_AUTO && h24);
  const int h = h24 ? g_tm.tm_hour : (g_tm.tm_hour + 11) % 12 + 1;
  int n = 0;
  if (h >= 10 || zero) {
    out[n++] = (char)('0' + h / 10);
  }
  out[n++] = (char)('0' + h % 10);
  out[n++] = ':';
  out[n++] = (char)('0' + g_tm.tm_min / 10);
  out[n++] = (char)('0' + g_tm.tm_min % 10);
  out[n] = '\0';
  *ampm = h24 ? NULL : (g_tm.tm_hour < 12 ? "AM" : "PM");
}

static int g_date_level[3];                                /* date scritte per intero / senza mese / solo il giorno */
static bool g_count_dates;
static bool g_low_area;                                    /* area libera piu' bassa della fascia: ora senza riga info */

static void check_mode(void) {
  char want[6], got[16];
  const char *ampm;
  int got_n = 0, size = -1, strip = -1, texts[INK_GROUPS + 1] = { 0 };
  const InkOp *leco = NULL, *op_of[INK_GROUPS + 1] = { NULL };
  expected_time(want, &ampm);
  for (int i = 0; i < g_frame.n; i++) {
    const InkOp *op = &g_frame.op[i];
    if (op->kind == OP_DIGIT) {
      if ((size != -1 && op->size != size) || (strip != -1 && op->strip != strip)) {
        fail(F_MODE, "due strip diverse nello stesso disegno");
      }
      size = op->size;
      strip = op->strip;
      if (got_n < 15) {
        got[got_n++] = op->glyph == DIGITS_GLYPH_COLON ? ':' : (char)('0' + op->glyph);
      }
    } else if (op->kind == OP_TEXT && op->front) {
      texts[op->group]++;
      op_of[op->group] = op;
      leco = op->group == INK_ROW1 ? op : leco;
    }
  }
  got[got_n] = '\0';
  const bool grande = eff_layout() == GAL_LAYOUT_B, coperta = g_world.unob_h < SCREEN_H;
  const int8_t s = gal_font_strip(eff_font());
  const bool info = !grande && !g_low_area;
  if (s < 0 && !grande) {                                  /* font di sistema */
    if (size != -1 || !leco || strcmp(leco->text, want) != 0) {
      fail(F_MODE, "atteso «%s» con il font di sistema", want);
    }
  } else {
    char w[8];                                             /* in «Ora grande» senza riquadro i due punti non ci sono */
    int k = 0;
    for (int i = 0; want[i]; i++) {
      if (want[i] != ':' || !grande || coperta) {
        w[k++] = want[i];
      }
    }
    w[k] = '\0';
    if (leco || size != (grande && !coperta) || strip != (s < 0 ? 0 : s) || strcmp(got, w) != 0) {
      fail(F_MODE, "attese le cifre «%s» taglia %d strip %d, a video «%s» %d %d%s", w, grande && !coperta, s < 0 ? 0 : s, got, size,
           strip, leco ? " e il font di sistema" : "");
    }
  }
  if (texts[INK_AMPM] != (ampm ? 1 : 0) || (ampm && strcmp(op_of[INK_AMPM]->text, ampm) != 0)) {
    fail(F_MODE, "AM/PM a video %d volte, atteso %s", texts[INK_AMPM], ampm ? ampm : "niente");
  }
  if (texts[INK_UNKNOWN]) {
    fail(F_MODE, "un testo che il test non conosce");
  }
  const bool icon_only = info && !g_sync_k && !g_world.connected;      /* Bluetooth staccato: icona al posto dei passi */
  if (texts[INK_BATT] != info || texts[INK_DATE] != info || texts[INK_LEFT] != (info && !icon_only)
      || texts[INK_SYNC_B] != (grande && !coperta && g_sync_k)) {
    fail(F_MODE, "riga info: sinistra %d, batteria %d, data %d, sync %d", texts[INK_LEFT], texts[INK_BATT], texts[INK_DATE],
         texts[INK_SYNC_B]);
  }
  if (info && op_of[INK_DATE] && g_world.set.lang != GAL_LANG_AUTO) {
    char d[24];
    int level = 0;
    for (; level < 3; level++) {
      datefmt_format(d, sizeof(d), g_world.set.lang, (uint8_t)g_tm.tm_wday, (uint8_t)g_tm.tm_mday, (uint8_t)g_tm.tm_mon,
                     (uint8_t)level);
      if (strcmp(d, op_of[INK_DATE]->text) == 0) {
        break;
      }
    }
    if (level == 3) {
      fail(F_MODE, "data a video «%s»", op_of[INK_DATE]->text);
    } else if (g_count_dates) {
      g_date_level[level]++;
    }
  }
}

/* ---------------------------------------------------------------- sovrapposizioni */

typedef struct { int16_t x0, y0, x1, y1; } Box;

static bool boxes_meet(const Box *a, const Box *b) {
  return a->x0 <= b->x1 && b->x0 <= a->x1 && a->y0 <= b->y1 && b->y0 <= a->y1;
}

static bool ops_meet(const InkOp *a, const InkOp *b, int *at_y) {
  int ax0 = 0, ax1 = 0, bx0 = 0, bx1 = 0;
  if (a->x0 > b->x1 || b->x0 > a->x1) {
    return false;                                          /* quasi sempre: niente giro riga per riga */
  }
  for (int y = a->y0 > b->y0 ? a->y0 : b->y0; y <= a->y1 && y <= b->y1; y++) {
    if (ink_row(a, y, &ax0, &ax1) && ink_row(b, y, &bx0, &bx1) && ax0 <= bx1 && bx0 <= ax1) {
      *at_y = y;
      return true;
    }
  }
  return false;
}

/* Difetto noto e minimo dei soli schermi rettangolari, da quando il contatore di sync sta in «Ora grande»: e' a filo del fondo, e la
 * barra di «k/n» e gli aloni perdono l'ultima o le ultime due righe sotto lo schermo; con il bordo acceso l'alone della barra
 * arriva sull'ultima riga delle cifre dei minuti. Si vede solo durante una sync. Ammesso questo e niente di piu'. */
static bool known_sync_b(const InkOp *op) {
#if defined(PBL_ROUND)
  return false;
#else
  return op->group == INK_SYNC_B && op->x0 >= 0 && op->x1 < SCREEN_W && op->y0 >= SCREEN_H - 16 && op->y1 <= SCREEN_H + 1;
#endif
}

static void check_touch(void) {
  Box box[INK_GROUPS + 1];
  for (int g = 0; g <= INK_GROUPS; g++) {
    box[g] = (Box) { 9999, 9999, -9999, -9999 };
  }
  const InkOp *prev = NULL;
  int y = 0;
  for (int i = 0; i < g_frame.n; i++) {
    const InkOp *op = &g_frame.op[i];
    Box *b = &box[op->group];
    b->x0 = op->x0 < b->x0 ? op->x0 : b->x0;
    b->y0 = op->y0 < b->y0 ? op->y0 : b->y0;
    b->x1 = op->x1 > b->x1 ? op->x1 : b->x1;
    b->y1 = op->y1 > b->y1 ? op->y1 : b->y1;
#if defined(PBL_ROUND)
    /* Fra cifre vicine: sul Round 2 c'e' sempre posto per 2 px fra gli anelli (§3.7). Sui rettangolari la griglia di riserva
     * lascia che anelli e ombre si tocchino, ed e' voluto (D25). */
    if (op->kind == OP_DIGIT) {
      if (prev && prev->group == op->group && ops_meet(prev, op, &y)) {
        fail(F_TOUCH, "cifre vicine sovrapposte alla riga %d", y);
      }
      prev = op;
    }
#endif
  }
  (void)prev;
  for (int a = 0; a < INK_GROUPS; a++) {
    for (int b = a + 1; b < INK_GROUPS; b++) {
      if (!boxes_meet(&box[a], &box[b])) {
        continue;
      }
      for (int i = 0; i < g_frame.n; i++) {
        for (int j = 0; g_frame.op[i].group == a && j < g_frame.n; j++) {
          if (g_frame.op[j].group == b && ops_meet(&g_frame.op[i], &g_frame.op[j], &y)
              && !(known_sync_b(&g_frame.op[j]) && y >= g_frame.op[i].y1 - 1)) {
            fail(F_TOUCH, "%s e %s si toccano alla riga %d", INK_NAME[a], INK_NAME[b], y);
            goto next_pair;
          }
        }
      }
      next_pair: ;
    }
  }
}

/* ---------------------------------------------------------------- il controllo di un disegno */

/* Margini minimi trovati, per disposizione e font. */
static struct { int sq, ci, x, y; char what[24], when[16]; } g_min[3][GAL_FONT_COUNT];
static bool g_expect_log;                                  /* prove di ripiego: gli ERROR ci devono essere */
static int g_log_seen;
static uint32_t g_hours_sig[8];                            /* le ore di «Ora grande» nell'ultimo disegno intero */
static int g_hours_n;

static int hours_ops(uint32_t sig[8]) {
  int n = 0;
  for (int i = 0; i < g_frame.n && n < 8; i++) {
    const InkOp *op = &g_frame.op[i];
    if (op->group == INK_ROW1 && op->size == 1) {
      sig[n++] = (uint32_t)op->ox << 16 ^ (uint32_t)op->oy << 8 ^ (uint32_t)op->glyph << 3 ^ op->vis ^ (uint32_t)op->strip << 27;
    }
  }
  return n;
}

static void check_ink(void) {
  const int16_t by = ink_band_y(), bh = ink_band_h();
  if (g_frame.full == g_frame.band_drawn) {
    fail(F_BAND, "foto intera %d, fascia %d: deve essere una delle due", g_frame.full, g_frame.band_drawn);
  }
  if (g_frame.band_drawn && (g_frame.band.origin.x != 0 || g_frame.band.size.w != SCREEN_W || g_frame.band.origin.y != by
                             || g_frame.band.size.h != bh)) {
    fail(F_BAND, "ridisegnata %d+%d, preparata %d+%d", g_frame.band.origin.y, g_frame.band.size.h, by, bh);
  }
  if (by < 0 || bh <= 0 || by + bh > SCREEN_H) {
    fail(F_BAND, "fascia %d+%d fuori dallo schermo", by, bh);
  }
#if defined(PBL_ROUND)
  if (!g_expect_log) {                                     /* le fasce scritte in §3.1-3.6 della specifica */
    const bool xl = g_world.cs == PreferredContentSizeExtraLarge, coperta = g_world.unob_h < SCREEN_H;
    const uint8_t l = eff_layout();
    const int16_t want_y = l == GAL_LAYOUT_B && !coperta ? 133 : l == GAL_LAYOUT_A_BOTTOM && !coperta ? (xl ? 104 : 108) : 47;
    const int16_t want_h = l == GAL_LAYOUT_B ? (coperta ? 77 : 127) : (xl ? 106 : 102);
    if (by != want_y || bh != want_h) {
      fail(F_BAND, "fascia %d+%d, la specifica dice %d+%d", by, bh, want_y, want_h);
    }
  }
#endif
  uint32_t sig[8] = { 0 };
  const int hours = hours_ops(sig);
  if (g_frame.full) {
    g_hours_n = hours;
    memcpy(g_hours_sig, sig, sizeof(sig));
  } else if (hours != g_hours_n || memcmp(g_hours_sig, sig, sizeof(sig)) != 0) {
    fail(F_BAND, "ore cambiate in un ridisegno di sola fascia");
  }
  const uint8_t lay = eff_layout(), font = eff_font();
  for (int i = 0; i < g_frame.n; i++) {
    const InkOp *op = &g_frame.op[i];
    if (op->x1 < op->x0) {
      continue;
    }
    const char *what = INK_NAME[op->group];
    if (op->m_sq < MARGIN_SQ || op->m_ci < (op->kind == OP_DIGIT ? MARGIN_CI_DIGITS : MARGIN_CI)) {
      if (!known_sync_b(op)) {
        fail(F_MARGIN, "%s: margine %d (cerchio %d) in %d,%d", what, op->m_sq, op->m_ci, op->m_x, op->m_y);
      }
    }
    if (op->m_sq < g_min[lay][font].sq) {
      g_min[lay][font].sq = op->m_sq;
      g_min[lay][font].x = op->m_x;
      g_min[lay][font].y = op->m_y;
      if (op->kind == OP_DIGIT) {
        snprintf(g_min[lay][font].what, sizeof(g_min[lay][font].what), "cifra %d", op->glyph);
      } else {
        snprintf(g_min[lay][font].what, sizeof(g_min[lay][font].what), "%s", what);
      }
      snprintf(g_min[lay][font].when, sizeof(g_min[lay][font].when), "%02d:%02d", (uint8_t)g_tm.tm_hour, (uint8_t)g_tm.tm_min);
    }
    if (op->m_ci < g_min[lay][font].ci) {
      g_min[lay][font].ci = op->m_ci;
    }
    if ((op->y0 < by || op->y1 >= by + bh) && !(op->group == INK_ROW1 && op->size == 1) && !known_sync_b(op)) {
      fail(F_BAND, "%s: righe %d..%d, fascia %d..%d", what, op->y0, op->y1, by, by + bh - 1);
    }
    if (g_world.unob_h < SCREEN_H && op->y1 >= g_world.unob_h) {
      fail(F_COVER, "%s: riga %d, il riquadro comincia alla %d", what, op->y1, g_world.unob_h);
    }
  }
}

static void check_log(void) {
  if (g_frame.no_glyph || g_frame.too_wide || g_frame.too_low) {
    fail(F_TEXT, "caratteri senza glifo %d, testi piu' larghi del box %d, piu' alti %d", g_frame.no_glyph, g_frame.too_wide,
         g_frame.too_low);
    g_frame.no_glyph = g_frame.too_wide = g_frame.too_low = 0;
  }
  if (log_bad() != g_log_seen) {
    if (!g_expect_log) {
      fail(F_LOG, "«%s»", log_last_bad());
    }
    g_log_seen = log_bad();
  }
}

/* ---------------------------------------------------------------- ogni cosa al suo posto */

static int text_w(const char *text, const char *font_key) {
  return graphics_text_layout_get_content_size(text, fonts_get_system_font(font_key), GRect(0, 0, 999, 99),
                                               GTextOverflowModeWordWrap, GTextAlignmentLeft).w;
}

/* Voci utili di un gruppo: il testo davanti e il primo pezzo d'icona. */
static const InkOp *g_text[INK_GROUPS + 1], *g_icon[INK_GROUPS + 1];

static void check_halo(void) {                             /* bordo «sempre» */
  for (int g = 0; g < INK_GROUPS; g++) {
    int off = 0, digits = 0;
    bool two_colors = false;
    for (int i = 0; i < g_frame.n; i++) {
      const InkOp *op = &g_frame.op[i];
      if (op->group != g) {
        continue;
      }
      digits += op->kind == OP_DIGIT;
      off += op->kind == OP_TEXT && !op->front && (op->ox != g_text[g]->ox || op->oy != g_text[g]->oy)
             && op->color != g_text[g]->color;
      two_colors = two_colors || (op->kind == OP_ICON && op->color != g_icon[g]->color);
      if (op->kind == OP_DIGIT && !(op->vis & 2)) {
        fail(F_PLACE, "%s: cifra senza anello", INK_NAME[g]);
      }
    }
    if (g_text[g] && off != (g == INK_ROW1 ? 8 : 4)) {     /* 4 copie «a croce», 8 per l'ora con il font di sistema */
      fail(F_PLACE, "%s: alone di %d copie sfalsate", INK_NAME[g], off);
    }
    if (g_icon[g] && !two_colors) {
      fail(F_PLACE, "%s: icona senza alone", INK_NAME[g]);
    }
  }
}

/* Riga info: celle ai margini, batteria in mezzo a cio' che resta, 6 px almeno fra le celle; la data si accorcia solo se serve. */
#if defined(PBL_COLOR)
#define INFO_FONT (g_world.cs == PreferredContentSizeExtraLarge ? FONT_KEY_GOTHIC_24_BOLD : FONT_KEY_GOTHIC_18_BOLD)
#define INFO_ICON (g_world.cs == PreferredContentSizeExtraLarge ? 20 : 16)
#else
#define INFO_FONT FONT_KEY_GOTHIC_14_BOLD
#define INFO_ICON 14
#endif

static void check_info(int in) {                           /* in = margine dal bordo dello schermo */
  const char *const font = INFO_FONT;
  const InkOp *left = g_text[INK_LEFT], *icon = g_icon[INK_LEFT], *batt = g_text[INK_BATT], *date = g_text[INK_DATE];
  int left_w;
  if (g_sync_k) {
    left_w = INFO_ICON + 3 + text_w(left->text, font);
    if (!icon || icon->ox != in || left->ox != in + INFO_ICON + 3) {
      fail(F_PLACE, "sync nella riga info: icona a %d, testo a %d, margine %d", icon ? icon->ox : -1, left->ox, in);
    }
  } else if (!g_world.connected) {
    int x = 9999;                                          /* il tratto comincia una colonna dentro la cella, larga 10 */
    for (int i = 0; i < g_frame.n; i++) {
      x = g_frame.op[i].group == INK_LEFT && g_frame.op[i].ox < x ? g_frame.op[i].ox : x;
    }
    left_w = 10;
    if (x != in + 1) {
      fail(F_PLACE, "icona Bluetooth a %d, margine %d", x, in);
    }
  } else {
    left_w = text_w(left->text, font);
    if (left->ox != in) {
      fail(F_PLACE, "passi a %d, margine %d", left->ox, in);
    }
  }
  const int bolt = g_world.batt.is_charging ? 10 : 0, batt_w = text_w(batt->text, font) + bolt, date_w = text_w(date->text, font);
  if (date->ox + date_w != SCREEN_W - in) {
    fail(F_PLACE, "la data finisce a %d dal bordo destro, margine %d", SCREEN_W - date->ox - date_w, in);
  }
  int bx = (in + left_w + date->ox) / 2 - batt_w / 2;
  bx = bx < in + left_w + 6 ? in + left_w + 6 : bx;
  if (batt->ox - bolt != bx) {
    fail(F_PLACE, "batteria a %d, attesa a %d", batt->ox - bolt, bx);
  }
  if (g_world.set.lang != GAL_LANG_AUTO) {
    for (uint8_t level = 0; level < 3; level++) {          /* la prima forma che entra; l'ultima vale comunque */
      char d[24];
      datefmt_format(d, sizeof(d), g_world.set.lang, (uint8_t)g_tm.tm_wday, (uint8_t)g_tm.tm_mday, (uint8_t)g_tm.tm_mon, level);
      if (level == 2 || left_w + batt_w + text_w(d, font) + 2 * 6 <= SCREEN_W - 2 * in) {
        if (strcmp(d, date->text) != 0) {
          fail(F_PLACE, "data «%s», ci stava «%s»", date->text, d);
        }
        break;
      }
    }
  }
}

#if defined(PBL_ROUND)
/* Una riga di cifre rifatta dalla specifica: celle di 40 (due punti 16) o di 64 con 8 px in mezzo, allargate finche' fra gli anelli
 * della cifra piu' larga restano 2 px (§3.7), riga centrata (§3.3, §3.4). Rende il bordo destro della griglia. */
static int check_row(int group, int *top, int *bottom) {
  const InkOp *op[8];
  int n = 0, total = 0;
  for (int i = 0; i < g_frame.n && n < 8; i++) {
    if (g_frame.op[i].kind == OP_DIGIT && g_frame.op[i].group == group) {
      op[n++] = &g_frame.op[i];
    }
  }
  if (!n) {
    return 0;
  }
  const DigitStripMetrics *m = &DIGITS_METRICS[op[0]->strip][op[0]->size];
  const bool big = op[0]->size == 1;
  int digit = big ? 64 : 40, colon = 16;
  for (int g = 0; g < 10; g++) {
    const int need = m->ink[g].w - m->shadow + 2;          /* riempimento e anelli, l'ombra no */
    digit = need > digit ? need : digit;
  }
  const int colon_need = m->ink[DIGITS_GLYPH_COLON].w - m->shadow + 2;
  colon = colon_need > colon ? colon_need : colon;
  for (int i = 0; i < n; i++) {
    total += (op[i]->glyph == DIGITS_GLYPH_COLON ? colon : digit) + (big && i ? 8 : 0);
  }
  int x = (SCREEN_W - total) / 2;
  const int right = x + total;
  for (int i = 0; i < n; i++) {
    const int adv = op[i]->glyph == DIGITS_GLYPH_COLON ? colon : digit;
    const int want = x + (adv - (m->ink[op[i]->glyph].w - m->shadow)) / 2;
    if (op[i]->ox != want || op[i]->oy != op[0]->oy) {
      fail(F_PLACE, "%s: glifo %d in %d,%d, atteso in %d,%d", INK_NAME[group], i, op[i]->ox, op[i]->oy, want, op[0]->oy);
      break;
    }
    x += adv + (big ? 8 : 0);
  }
  *top = op[0]->oy + m->ring;
  *bottom = *top + m->digit_h - 1;
  return right;
}
#endif

static void check_place(void) {
  memset(g_text, 0, sizeof(g_text));
  memset(g_icon, 0, sizeof(g_icon));
  for (int i = 0; i < g_frame.n; i++) {
    const InkOp *op = &g_frame.op[i];
    if (op->kind == OP_TEXT && op->front) {
      g_text[op->group] = op;
    } else if (op->kind == OP_ICON && !g_icon[op->group]) {
      g_icon[op->group] = op;
    }
  }
  if (g_world.set.outline == GAL_OUTLINE_ALWAYS) {
    check_halo();
  }
  const char *luma = log_last_luma();                      /* l'ultima decisione di colore: su quali righe */
  int m = -1, by = 0, bh = 0, h = 0;
  const bool grande = eff_layout() == GAL_LAYOUT_B && g_world.unob_h == SCREEN_H;
  if (sscanf(luma, "luma(%*[^)]): m=%d b=%d+%d h=%d", &m, &by, &bh, &h) != 4 || by != ink_band_y() || bh != ink_band_h()
      || h != (grande ? SCREEN_H : bh)) {
    fail(F_PLACE, "colore deciso con «%s», fascia %d+%d", luma, ink_band_y(), ink_band_h());
  }
#if defined(PBL_ROUND)
  const bool basso = eff_layout() == GAL_LAYOUT_A_BOTTOM && g_world.unob_h == SCREEN_H;
  const bool xl = g_world.cs == PreferredContentSizeExtraLarge;
  int top = 0, bottom = 0, right;                          /* righe del riempimento e bordo destro dell'ultima riga di cifre */
  if (g_text[INK_ROW1]) {                                  /* font di sistema: contano le righe con inchiostro */
    const InkOp *t = g_text[INK_ROW1];
    const int w = text_w(t->text, FONT_KEY_LECO_60_BOLD_NUMBERS_AM_PM);
    top = t->y0;
    bottom = t->y1;
    right = t->ox + w;
    if (t->ox != (SCREEN_W - w) / 2 || top != (basso ? 166 : 67) || bottom != top + 41) {
      fail(F_PLACE, "font di sistema: colonna %d (largo %d), righe %d..%d", t->ox, w, top, bottom);
    }
  } else {
    right = check_row(INK_ROW1, &top, &bottom);
    if (basso ? bottom != 204 : top != (grande ? 28 : 52)) {
      fail(F_PLACE, "cifre: riempimento %d..%d", top, bottom);
    }
    if (grande) {
      right = check_row(INK_ROW2, &top, &bottom);
      if (top != 136) {
        fail(F_PLACE, "minuti: riempimento %d..%d", top, bottom);
      }
    }
  }
  const InkOp *pm = g_text[INK_AMPM];
  if (pm && (pm->ox != right + 4 || (basso || grande ? pm->y0 != top : pm->y1 != bottom))) {
    fail(F_PLACE, "AM/PM a %d px dalle cifre, righe %d..%d; cifre %d..%d", pm->ox - right, pm->y0, pm->y1, top, bottom);
  }
  if (g_text[INK_DATE]) {
    const int y0 = basso ? (xl ? 106 : 110) : (xl ? 123 : 125), y1 = y0 + (xl ? 27 : 21);
    const int in = 20 + (ref_min_x(y0) > ref_min_x(y1) ? ref_min_x(y0) : ref_min_x(y1));
    if (g_text[INK_DATE]->oy != y0 || g_text[INK_BATT]->oy != y0 || (g_text[INK_LEFT] && g_text[INK_LEFT]->oy != y0)) {
      fail(F_PLACE, "riga info alla riga %d, attesa alla %d", g_text[INK_DATE]->oy, y0);
    }
    check_info(in);
  }
  if (g_text[INK_SYNC_B]) {                                /* icona di 14, 3 px, «k/n»: al centro sotto i minuti (§3.5) */
    const InkOp *t = g_text[INK_SYNC_B], *icon = g_icon[INK_SYNC_B];
    const int x = (SCREEN_W - (14 + 3 + text_w(t->text, FONT_KEY_GOTHIC_14_BOLD))) / 2;
    if (!icon || icon->ox != x || icon->oy != 236 || t->ox != x + 14 + 3 || t->oy != 236) {
      fail(F_PLACE, "sync: icona in %d,%d, testo in %d,%d, attesi in %d e %d alla riga 236", icon ? icon->ox : -1,
           icon ? icon->oy : -1, t->ox, t->oy, x, x + 17);
    }
  }
#else
  if (g_text[INK_DATE]) {
    check_info(4);
  }
#endif
}

static void render(void) {
  if (!ink_render()) {
    fail(F_OTHER, "nessun ridisegno richiesto");
    return;
  }
  g_frames++;
  check_ink();
  check_touch();
  check_log();
  if (!g_expect_log) {
    check_mode();
    check_place();
  }
}

static void tick(void) {
  ui_time_tick(&g_tm);
  render();
}

static void set_unob(int16_t h) {
  g_world.unob_h = h;
  ui_time_unobstructed_changed();
}

/* ---------------------------------------------------------------- prove */

/* Ogni minuto del giorno, 12 e 24 ore, con e senza zero iniziale: di fila, come sull'orologio (quindi quasi tutti ridisegni di
 * sola fascia). `step` > 1 salta minuti: 7 e' primo con 60, quindi prova tutte le cifre lo stesso. */
static void sweep_minutes(int step) {
  for (int c = 0; c < 4; c++) {
    g_world.set.clock_mode = (c & 1) ? GAL_CLOCK_12H : GAL_CLOCK_24H;
    g_world.set.leading_zero = (c & 2) ? GAL_LZ_OFF : GAL_LZ_ON;
    ui_time_request_full_redraw();
    for (int m = 0; m < 1440; m += step) {
      set_time(m / 60, m % 60);
      tick();
    }
  }
}

static void test_hours(void) {
  static const struct { int16_t unob; PreferredContentSize cs; int step; } PASS[] = {
    { SCREEN_H, PreferredContentSizeLarge, 1 }, { UNOB_QV, PreferredContentSizeLarge, 1 },
    { SCREEN_H, PreferredContentSizeExtraLarge, 7 }, { UNOB_QV, PreferredContentSizeExtraLarge, 7 },
    { UNOB_LOW, PreferredContentSizeLarge, 7 }, { UNOB_LOW, PreferredContentSizeExtraLarge, 7 },
  };
  for (size_t p = 0; p < sizeof(PASS) / sizeof(PASS[0]); p++) {
    for (int k = 0; k < GAL_FONT_COUNT * 3; k++) {
      world_reset();
      g_world.cs = PASS[p].cs;
      g_world.set.font = (uint8_t)(k / 3);
      g_world.set.layout = (uint8_t)(k % 3);
      restart();
      render();
      if (PASS[p].unob != SCREEN_H) {
        set_unob(PASS[p].unob);
        render();
      }
      sweep_minutes(PASS[p].step);
    }
  }
}

/* Riga info: tutte le 84 coppie giorno-mese per 7 lingue contro i contenuti piu' larghi e piu' stretti delle altre celle; poi ogni
 * valore delle altre celle contro le date piu' lunghe. Tutte le cifre dei font Gothic sono larghe uguali. */
static void info_case(int left, int32_t steps, uint8_t batt, bool charging) {
  g_world.steps = steps;
  g_world.connected = left != 1;
  g_sync_k = left >= 2 ? left - 1 : 0;
  g_sync_n = left >= 2 ? 12 : 0;
  g_world.batt = (BatteryChargeState) { batt, charging, charging };
  ui_time_set_battery(g_world.batt);
  ui_time_set_connected(g_world.connected);
  ui_time_set_sync_progress((uint8_t)g_sync_k, (uint8_t)g_sync_n);
}

static void test_info(void) {
  static const int32_t STEPS[] = { -1, 0, 7, 88, 888, 8888, 20888, 88888 };
  static const uint8_t BATT[] = { 0, 8, 80, 100 };
  static const char *const LOCALES[] = { "en_US", "it_IT", "de_DE", "fr_FR", "es_ES", "pt_PT", "nl_NL" };
  for (int k = 0; k < 8; k++) {                            /* alto / basso x testo normale / grande x riquadro */
    world_reset();
    g_world.set.layout = (k & 1) ? GAL_LAYOUT_A_BOTTOM : GAL_LAYOUT_A;
    g_world.cs = (k & 2) ? PreferredContentSizeExtraLarge : PreferredContentSizeLarge;
    restart();
    render();
    if (k & 4) {
      set_unob(UNOB_QV);
      render();
    }
    const int days = (k & 4) ? 1 : 2;                      /* con il riquadro cambia solo la riga: basta la data piu' lunga */
    for (int lang = 0; lang < 7 + 6; lang++) {             /* 0 = automatica con 7 lingue dell'orologio, poi le 6 forzate */
      g_world.set.lang = (uint8_t)(lang < 7 ? GAL_LANG_AUTO : lang - 6);
      g_world.locale = LOCALES[lang < 7 ? lang : 0];
      ui_time_lang_changed();
      for (int mo = 0; mo < 12; mo++) {
        for (int wd = 0; wd < 7; wd++) {
          for (int d = 0; d < days; d++) {
            g_tm.tm_mon = mo;
            g_tm.tm_wday = wd;
            g_tm.tm_mday = d ? 1 : 28;
            g_count_dates = true;
            info_case(0, 6532, 80, false);
            tick();
            g_count_dates = false;
            info_case(0, 88888, 100, true);
            tick();
            info_case(1, 88888, 100, false);
            tick();
            info_case(13, 88888, 100, true);
            tick();
            info_case(0, -1, 0, false);
            tick();
          }
        }
      }
      g_tm.tm_mday = 30;
      for (int wd = 0; wd < 7; wd += 3) {
        for (int mo = 6; mo < 9; mo += 2) {                /* luglio e settembre: i mesi piu' lunghi */
          g_tm.tm_wday = wd;
          g_tm.tm_mon = mo;
          for (size_t b = 0; b < 2 * sizeof(BATT); b++) {
            for (size_t s = 0; s < sizeof(STEPS) / sizeof(STEPS[0]); s++) {
              info_case(0, STEPS[s], BATT[b / 2], b & 1);
              tick();
            }
            for (int left = 1; left <= 13; left++) {       /* Bluetooth, sync da 1/12 a 12/12 */
              info_case(left, 6532, BATT[b / 2], b & 1);
              tick();
            }
          }
        }
      }
    }
    for (int n = 1; n < 12; n++) {                         /* 1/1 .. 11/11 */
      g_sync_k = g_sync_n = n;
      ui_time_set_sync_progress((uint8_t)n, (uint8_t)n);
      render();
    }
    g_sync_k = g_sync_n = 0;
    ui_time_set_sync_progress(0, 0);
    render();
  }
  g_sync_k = g_sync_n = 0;
}

/* «Ora grande»: contatore di sync sotto i minuti, con ogni font, a 12 e 24 ore, a ogni quarto d'ora; poi il riquadro che si apre
 * e si chiude a sync in corso. */
static void test_sync_big(void) {
  for (int k = 0; k < GAL_FONT_COUNT * 4; k++) {
    world_reset();
    g_world.set.layout = GAL_LAYOUT_B;
    g_world.set.font = (uint8_t)(k / 4);
    g_world.set.clock_mode = (k & 1) ? GAL_CLOCK_12H : GAL_CLOCK_24H;
    g_world.cs = (k & 2) ? PreferredContentSizeExtraLarge : PreferredContentSizeLarge;
    restart();
    render();
    for (int n = 1; n <= 12; n++) {
      for (int i = 1; i <= n; i++) {
        g_sync_k = i;
        g_sync_n = n;
        ui_time_set_sync_progress((uint8_t)i, (uint8_t)n);
        render();
      }
      for (int m = 0; m < 60; m++) {
        set_time(8 + n, m);
        tick();
      }
    }
    set_unob(UNOB_QV);
    render();
    set_unob(SCREEN_H);
    render();
    g_sync_k = g_sync_n = 0;
    ui_time_set_sync_progress(0, 0);
    render();
  }
}

/* Il contatore di sync che cambia mentre il riquadro copre «Ora grande»: alla chiusura il posto va rifatto con il testo di adesso (con
 * quello vecchio «12/12» finirebbe in un box fatto per «1/1»). */
static void test_sync_behind_quick_view(void) {
  static const struct { int k0, n0, k1, n1; } STEP[] = { { 1, 1, 12, 12 }, { 0, 0, 12, 12 }, { 12, 12, 1, 1 }, { 12, 12, 0, 0 } };
  for (size_t i = 0; i < sizeof(STEP) / sizeof(STEP[0]); i++) {
    world_reset();
    g_world.set.layout = GAL_LAYOUT_B;
    g_sync_k = g_sync_n = 0;
    restart();
    render();
    for (int pass = 0; pass < 2; pass++) {
      g_sync_k = pass ? STEP[i].k1 : STEP[i].k0;
      g_sync_n = pass ? STEP[i].n1 : STEP[i].n0;
      ui_time_set_sync_progress((uint8_t)g_sync_k, (uint8_t)g_sync_n);
      ui_time_request_full_redraw();
      render();
      set_unob(pass ? SCREEN_H : UNOB_QV);
      render();
    }
  }
  g_sync_k = g_sync_n = 0;
  ui_time_set_sync_progress(0, 0);
}

/* Area libera piu' bassa della fascia. Sul Round 2 (§3.6, ultima frase) le cifre restano dove sono e la riga info non si disegna; sui
 * rettangolari l'ora si centra nello spazio che resta, senza riga info. 150 e' ancora sopra la fascia, 140 e 125 no. */
static void test_low_area(void) {
#if defined(PBL_ROUND)
  static const int16_t FREE[] = { 150, 140, 125 };
  const int16_t band_end = 149;
#elif defined(PBL_COLOR)
  static const int16_t FREE[] = { 107, 100, 80 };
  const int16_t band_end = 106;
#else
  static const int16_t FREE[] = { 77, 70, 54 };
  const int16_t band_end = 76;
#endif
  for (int k = 0; k < GAL_FONT_COUNT * 3 * 3 * 2; k++) {
    world_reset();
    g_world.set.font = (uint8_t)(k / 18);
    g_world.set.layout = (uint8_t)(k / 6 % 3);
    g_world.set.clock_mode = (k & 1) ? GAL_CLOCK_12H : GAL_CLOCK_24H;
    restart();
    render();
    const uint32_t before = g_frame.sig;
    set_unob(FREE[k / 2 % 3]);
    for (int pass = 0; pass < 2; pass++) {                 /* anche al minuto dopo */
      set_time(12, 34 + pass);
      ui_time_tick(&g_tm);
      ui_time_request_full_redraw();
      g_low_area = g_world.unob_h < band_end;
      render();
      g_low_area = false;
    }
    set_time(12, 34);
    ui_time_tick(&g_tm);
    set_unob(SCREEN_H);
    render();
    if (g_frame.sig != before) {
      fail(F_MODE, "tornata tutta l'area il disegno non e' quello di prima");
    }
  }
}

/* I quattro stili per i tre bordi. Il peggiore («pieno 3D» con bordo sempre) e' quello di tutte le altre prove. */
static void test_styles(void) {
  for (int k = 0; k < GAL_FONT_COUNT * 3 * 12; k++) {
    world_reset();
    g_world.set.font = (uint8_t)(k / 36);
    g_world.set.layout = (uint8_t)(k / 12 % 3);
    g_world.set.digit_style = (uint8_t)(k / 3 % 4);
    g_world.set.outline = (uint8_t)(k % 3);
    g_world.set.clock_mode = (k & 1) ? GAL_CLOCK_12H : GAL_CLOCK_24H;
    restart();
    render();
    for (int m = 0; m < 1440; m += 37) {
      set_time(m / 60, m % 60);
      tick();
    }
  }
}

/* Aspetto per foto: a ogni cambio foto cambiano disposizione, font e stile. Il disegno deve essere identico a quello che si ha
 * partendo da zero con le stesse scelte nelle impostazioni generali, da qualunque foto si arrivi, anche con il riquadro aperto e
 * con una sync in corso. Mai due strip insieme in memoria, salvo «Ora grande» con la Quick View (D211). */
#define LOOKS_N (GAL_FONT_COUNT * 3)
static uint16_t look_no(int i) {
  return gal_look_pack(i % 3, i / 3, i * 5 % 4, 1 + i % 2);
}

static void test_looks(void) {
  for (int k = 0; k < 6; k++) {
    uint32_t want[LOOKS_N];
    for (int pass = 0; pass < 2; pass++) {                 /* 0 = da zero con le impostazioni generali; 1 = di foto in foto */
      world_reset();
      g_world.set.clock_mode = GAL_CLOCK_12H;
      g_sync_k = k >= 4 ? 7 : 0;
      g_sync_n = k >= 4 ? 12 : 0;
      g_world.cs = (k & 1) ? PreferredContentSizeExtraLarge : PreferredContentSizeLarge;
      const int16_t unob = k / 2 == 1 ? UNOB_QV : SCREEN_H;
      if (pass == 1) {
        restart();
        set_unob(unob);
        ui_time_set_sync_progress((uint8_t)g_sync_k, (uint8_t)g_sync_n);
      }
      for (int a = 0; a < LOOKS_N; a++) {
        for (int b = 0; b < (pass ? LOOKS_N : 1); b++) {
          if (pass == 0) {
            const GalLook l = gal_look_resolve(&g_world.set, look_no(a));
            g_world.set.layout = l.layout;
            g_world.set.font = l.font;
            g_world.set.digit_style = l.digit_style;
            g_world.set.text_color = l.text_color;
            g_world.unob_h = unob;
            restart();
            ui_time_set_sync_progress((uint8_t)g_sync_k, (uint8_t)g_sync_n);
            render();
            want[a] = g_frame.sig;
            continue;
          }
          g_world.look = look_no(a);
          ui_time_photo_changed();
          render();
          ink_strips_peak_reset();
          g_world.look = look_no(b);
          ui_time_photo_changed();
          render();
          if (g_frame.sig != want[b]) {
            fail(F_MODE, "arrivando da %s %s il disegno non e' quello che si ha partendo da zero", LAY_NAME[a % 3],
                 FONT_NAME[a / 3]);
          }
          const bool two = k / 2 == 1 && b % 3 == GAL_LAYOUT_B;
          if (ink_strips_live() > (two ? 2 : 1) || (k / 2 != 1 && ink_strips_peak() > 1)) {
            fail(F_OTHER, "strip in memoria %d, massimo %d", ink_strips_live(), ink_strips_peak());
          }
        }
      }
      if (pass == 1) {                                     /* togliendo l'aspetto si torna alle impostazioni generali */
        g_world.look = GAL_LOOK_NONE;
        ui_time_look_changed();
        render();
      }
    }
  }
  g_sync_k = g_sync_n = 0;
}

/* Il riquadro che si apre e si chiude: alla fine lo stesso disegno di prima, e durante la chiusura (area libera che cambia prima
 * dell'avviso alla watchface) l'ora non esce mai dal cerchio. */
static void test_quick_view(void) {
  for (int k = 0; k < LOOKS_N * 2; k++) {
    world_reset();
    g_world.set.font = (uint8_t)(k / 6);
    g_world.set.layout = (uint8_t)(k / 2 % 3);
    g_world.set.clock_mode = (k & 1) ? GAL_CLOCK_12H : GAL_CLOCK_24H;
    restart();
    render();
    const uint32_t before = g_frame.sig;
    const int live = ink_live();
    for (int i = 0; i < 3; i++) {
      set_unob(UNOB_QV);
      render();
      g_world.unob_h = UNOB_LOW;                           /* l'animazione scende un attimo sotto, senza avvisare */
      ui_time_request_full_redraw();
      render();
      g_world.unob_h = UNOB_QV;
      set_time(12, 35);
      tick();
      set_unob(SCREEN_H);
      render();
      set_time(12, 34);
      tick();
      ui_time_request_full_redraw();
      render();
      if (g_frame.sig != before || ink_live() != live) {
        fail(F_MODE, "dopo la Quick View il disegno non e' quello di prima (oggetti %d, prima %d)", ink_live(), live);
      }
    }
  }
}

/* Memoria finita: se una strip non si carica l'ora ripiega su un'altra forma, che deve stare dentro lo stesso. */
static void test_fallback(void) {
  for (int k = 0; k < GAL_FONT_COUNT * 3 * 3 * 2; k++) {
    world_reset();
    g_world.deny_size = (uint8_t)(1 + k % 3);
    g_world.set.layout = (uint8_t)(k / 3 % 3);
    g_world.set.font = (uint8_t)(k / 9 % GAL_FONT_COUNT);
    g_world.set.clock_mode = (k >= 54) ? GAL_CLOCK_12H : GAL_CLOCK_24H;
    g_expect_log = true;
    restart();
    render();
    for (int m = 0; m < 1440; m += 37) {
      set_time(m / 60, m % 60);
      tick();
    }
    set_unob(UNOB_QV);
    render();
    set_unob(SCREEN_H);
    render();
    g_expect_log = false;
  }
}

/* ---- colore del testo, batteria, lingua automatica: i punti di ui_time.c che finora aveva solo un controllo testuale ---- */

#if defined(PBL_ROUND)
static uint8_t g_photo[REF_BYTES], g_idx[REF_PIXELS];
#elif defined(PBL_COLOR)
static uint8_t g_photo[SCREEN_W * SCREEN_H];
#else
static uint8_t g_photo[SCREEN_W / 8 * SCREEN_H];
#endif

/* Foto di prova: bianca dove white(x, y, arg), nera altrove, nel formato vero della piattaforma. */
static void paint(bool (*white)(int x, int y, int arg), int arg) {
  memset(g_photo, 0, sizeof(g_photo));
  for (int y = 0; y < SCREEN_H; y++) {
    for (int x = 0; x < SCREEN_W; x++) {
      const bool w = white(x, y, arg);
#if defined(PBL_ROUND)
      g_idx[y * SCREEN_W + x] = w ? 63 : 0;
#elif defined(PBL_COLOR)
      g_photo[y * SCREEN_W + x] = w ? 0xFF : 0xC0;
#else
      g_photo[y * (SCREEN_W / 8) + x / 8] |= w ? 0x80 >> (x % 8) : 0;
#endif
    }
  }
#if defined(PBL_ROUND)
  ref_pack(g_idx, g_photo);
  g_world.photo_stride = 0;                                /* come ui_photo_rnd.c */
#elif defined(PBL_COLOR)
  g_world.photo_stride = SCREEN_W;
#else
  g_world.photo_stride = SCREEN_W / 8;
#endif
  g_world.photo = g_photo;
}
static bool in_band(int x, int y, int arg) { return y >= ink_band_y() && y < ink_band_y() + ink_band_h(); }
static bool out_band(int x, int y, int arg) { return !in_band(x, y, arg); }
#if defined(PBL_COLOR)
static bool some(int x, int y, int arg) { return ((x / 2) * 37 + (y / 2) * 61) % 100 < arg; }   /* arg % di macchie 2x2 */
#endif

static uint8_t fg_color(void) {                            /* colore dell'ultima voce scritta davanti */
  uint8_t c = 0;
  for (int i = 0; i < g_frame.n; i++) {
    c = g_frame.op[i].kind == OP_TEXT && g_frame.op[i].front ? g_frame.op[i].color : c;
  }
  return c;
}

static void test_color(void) {
  for (int lay = 0; lay < 3; lay += 2) {
    world_reset();
    g_world.set.layout = (uint8_t)lay;
    g_world.set.text_color = GAL_TEXT_AUTO;
    g_world.set.outline = GAL_OUTLINE_AUTO;
    restart();
    render();
    paint(in_band, 0);                                     /* chiara solo dove sta l'ora: testo nero */
    ui_time_photo_changed();
    render();
    CHECK(fg_color() == GColorBlack.argb);
    paint(out_band, 0);                                    /* scura solo dove sta l'ora: testo bianco */
    ui_time_photo_changed();
    render();
    CHECK(fg_color() == GColorWhite.argb);
#if defined(PBL_COLOR)
    bool seen14 = false, seen15 = false;                   /* D140: alone automatico da 15 % di pixel ostili in su */
    for (int p = 8; p < 25; p++) {
      paint(some, p);
      ui_time_photo_changed();
      render();
      const char *line = log_line(log_count() - 1);
      const char *bad = line ? strstr(line, " bad=") : NULL, *halo = line ? strstr(line, " halo=") : NULL;
      CHECK(line && strncmp(line, "luma(photo)", 11) == 0 && bad && halo);
      if (bad && halo) {
        const int pct = atoi(bad + 5);
        CHECK((atoi(halo + 6) == 1) == (pct >= 15));
        seen14 = seen14 || pct == 14;
        seen15 = seen15 || pct == 15;
      }
    }
    CHECK(seen14 && seen15);
#endif
  }
}

static void test_battery_and_language(void) {
  world_reset();
  restart();
  render();
  int d = ink_dirty_count();
  ui_time_set_battery((BatteryChargeState) { 100, false, true });      /* cambia solo la spina: a video niente (D175) */
  CHECK(ink_dirty_count() == d);
  g_world.batt.charge_percent = 90;
  ui_time_set_battery(g_world.batt);
  CHECK(ink_dirty_count() == d + 1);
  render();

  static const struct { const char *loc, *date, *steps; } AUTO[] = {   /* D173: mese dalla tabella se il pack non lo traduce */
    { "en_US", "Sat 26 Dec", "6,532" }, { "it_IT", "Sat 26 Dic", "6.532" }, { "de_DE", "Sat 26 Dez", "6.532" },
    { "fr_FR", "Sat 26 Déc.", "6 532" }, { "es_ES", "Sat 26 dic", "6.532" }, { "pt_PT", "Sat 26 Dez", "6.532" },
    { "nl_NL", "Sat 26 Dec", "6.532" },
  };
  for (size_t i = 0; i < sizeof(AUTO) / sizeof(AUTO[0]); i++) {
    world_reset();
    g_world.set.lang = GAL_LANG_AUTO;
    g_world.locale = AUTO[i].loc;
    restart();
    render();
    const char *date = "", *steps = "";
    for (int k = 0; k < g_frame.n; k++) {
      date = g_frame.op[k].group == INK_DATE ? g_frame.op[k].text : date;
      steps = g_frame.op[k].group == INK_LEFT ? g_frame.op[k].text : steps;
    }
    if (strcmp(date, AUTO[i].date) != 0 || strcmp(steps, AUTO[i].steps) != 0) {
      fail(F_OTHER, "%s: data «%s» passi «%s»", AUTO[i].loc, date, steps);
    }
  }
}

/* Impara a quale gruppo appartengono i buffer di testo di ui_time.c, disegnando testi che si riconoscono. */
static void test_learn_texts(void) {
  static const struct { const char *text; uint8_t group; } KNOWN[] = {
    { "12:34", INK_ROW1 }, { "PM", INK_AMPM }, { "6,532", INK_LEFT }, { "100%", INK_BATT }, { "Sat 26 Dec", INK_DATE },
    { "3/7", INK_LEFT },
  };
  world_reset();
  g_world.set.font = GAL_FONT_LECO;
  g_world.set.clock_mode = GAL_CLOCK_12H;
  unsigned seen = 0;
  for (int pass = 0; pass < 2; pass++) {
    restart();
    ui_time_set_sync_progress(pass ? 3 : 0, pass ? 7 : 0);
    ink_render();
    for (int i = 0; i < g_frame.n; i++) {
      for (size_t k = 0; k < sizeof(KNOWN) / sizeof(KNOWN[0]); k++) {
        if (g_frame.op[i].kind == OP_TEXT && !(seen >> k & 1) && strcmp(g_frame.op[i].text, KNOWN[k].text) == 0) {
          ink_name_text(g_frame.op[i].text, KNOWN[k].group);
          seen |= 1u << k;
        }
      }
    }
  }
  if (seen != (1u << (sizeof(KNOWN) / sizeof(KNOWN[0]))) - 1) {
    printf("%s: testi non riconosciuti (visti %x): i controlli non valgono\n", NAME, seen);
    exit(2);
  }
}

int main(void) {
  setvbuf(stdout, NULL, _IOLBF, 0);
  setenv("LC_ALL", "C", 1);
  setenv("TZ", "UTC", 1);
  ink_init();
  for (int l = 0; l < 3; l++) {
    for (int f = 0; f < GAL_FONT_COUNT; f++) {
      g_min[l][f].sq = g_min[l][f].ci = 9999;
    }
  }
  world_reset();
  ui_time_init(NULL);
  test_learn_texts();
  if (ALARM) {                                             /* il guasto voluto deve suonare in ogni disposizione, con ogni font */
    int seen = 0;
    for (int k = 0; k < GAL_FONT_COUNT * 3; k++) {
      world_reset();
      g_world.set.font = (uint8_t)(k / 3);
      g_world.set.layout = (uint8_t)(k % 3);
      restart();
      g_fail[F_MARGIN] = 0;
      render();
      seen += g_fail[F_MARGIN] != 0;
    }
    printf("%s (allarme): cifre spostate, viste in %d casi su %d\n", NAME, seen, GAL_FONT_COUNT * 3);
    return seen == GAL_FONT_COUNT * 3 ? 0 : 1;
  }
  test_hours();
  test_info();
  test_sync_big();
  test_sync_behind_quick_view();
  test_low_area();
  test_styles();
  test_looks();
  test_quick_view();
  test_fallback();
  test_color();
  test_battery_and_language();
  if (log_long()) {
    fail(F_LOG, "%d righe di log oltre %d caratteri", log_long(), LOG_BODY_MAX);
  }
  ui_time_deinit();
  CHECK(ink_live() == 0);
#if defined(PBL_ROUND)
  printf("%s: margine minimo dal bordo, quadrato nella maschera / cerchio ideale (regola: >= %d / >= %d; cifre >= %d)\n", NAME,
         MARGIN_SQ, MARGIN_CI, MARGIN_CI_DIGITS);
  for (int l = 0; l < 3; l++) {
    for (int f = 0; f < GAL_FONT_COUNT; f++) {
      printf("  %-6s %-11s %2d / %2d   %s in %d,%d alle %s\n", LAY_NAME[l], FONT_NAME[f], g_min[l][f].sq, g_min[l][f].ci,
             g_min[l][f].what, g_min[l][f].x, g_min[l][f].y, g_min[l][f].when);
    }
  }
#endif
  const int dates = g_date_level[0] + g_date_level[1] + g_date_level[2];
  printf("%s: date con passi 6.532 e batteria 80%%: %d intere, %d senza mese, %d solo il giorno (su %d)\n", NAME, g_date_level[0],
         g_date_level[1], g_date_level[2], dates);
  long total = 0;
  printf("%s: %ld disegni", NAME, g_frames);
  for (int k = 0; k < F_KINDS; k++) {
    printf(", %s %ld", F_NAME[k], g_fail[k]);
    total += g_fail[k];
  }
  printf(": %s\n", total ? "FALLITO" : "ok");
  return total ? 1 : 0;
}

#else  /* GALLERIA_DEBUG_GEOM == 1: il programma `geo` per tools/gate/gate_round.sh */

/* ui_time_geo_round: stampa il blocco `geo:` che l'orologio scriverebbe nel log per lo stato dato (contratto in S22 §6).
 * --time HH:MM (10:09)  --fmt 12|24 (24)  --lz 0|1 (di serie: 1 a 24 ore, 0 a 12, come «automatico»)  --layout 0|1|2 (0)
 * --font 0..5 (0)  --style 0..3 (0)  --outline 0|1|2 (0)  --qv 0|1 (0)  --cs 2|3 (2)  --steps N|- (6532)  --batt 0..100 (100)
 * --charging 0|1 (0)  --bt 0|1 (1 = collegato)  --lang 0..6 (0: orologio in inglese, come l'emulatore)
 * --date AAAA-MM-GG (2026-12-26)  --sync K/N|- (-)
 * Uscita: 0; 1 se nel disegno c'e' stata una riga ERROR o WARNING (su stderr); 2 per argomenti sbagliati. */
static void usage(const char *what, const char *val) {
  fprintf(stderr, "ui_time_geo_round: argomento sbagliato: %s %s (istruzioni in fondo a test/test_ui_time.c)\n", what, val ? val : "");
  exit(2);
}

static long number(const char *opt, const char *val, long lo, long hi) {
  char *end = NULL;
  const long v = strtol(val, &end, 10);
  if (end == val || *end || v < lo || v > hi) {
    usage(opt, val);
  }
  return v;
}

int main(int argc, char **argv) {
  setenv("LC_ALL", "C", 1);
  setenv("TZ", "UTC", 1);
  ink_init();
  world_reset();
  g_world.set.lang = GAL_LANG_AUTO;
  g_world.set.outline = GAL_OUTLINE_AUTO;
  g_world.set.digit_style = GAL_STYLE_FILL;
  set_time(10, 9);
  int a = 0, b = 0, c = 0, sync_k = 0, sync_n = 0;
  char tail;
  for (int i = 1; i < argc; i += 2) {
    const char *o = argv[i], *v = i + 1 < argc ? argv[i + 1] : NULL;
    if (!v) {
      usage(o, NULL);
    }
    if (strcmp(o, "--time") == 0) {
      if (sscanf(v, "%2d:%2d%c", &a, &b, &tail) != 2 || a < 0 || a > 23 || b < 0 || b > 59) {
        usage(o, v);
      }
      set_time(a, b);
    } else if (strcmp(o, "--date") == 0) {
      if (sscanf(v, "%4d-%2d-%2d%c", &a, &b, &c, &tail) != 3 || a < 1970 || b < 1 || b > 12 || c < 1 || c > 31) {
        usage(o, v);
      }
      set_date(a, b - 1, c);
    } else if (strcmp(o, "--sync") == 0) {
      sync_k = sync_n = 0;
      if (strcmp(v, "-") != 0 && (sscanf(v, "%3d/%3d%c", &sync_k, &sync_n, &tail) != 2 || sync_k < 1 || sync_n < sync_k
                                  || sync_n > 255)) {
        usage(o, v);
      }
    } else if (strcmp(o, "--steps") == 0) {
      g_world.steps = strcmp(v, "-") == 0 ? -1 : (int32_t)number(o, v, 0, 9999999);
    } else if (strcmp(o, "--fmt") == 0) {
      const long f = number(o, v, 12, 24);
      if (f != 12 && f != 24) {
        usage(o, v);
      }
      g_world.set.clock_mode = f == 12 ? GAL_CLOCK_12H : GAL_CLOCK_24H;
    } else if (strcmp(o, "--lz") == 0) {
      g_world.set.leading_zero = number(o, v, 0, 1) ? GAL_LZ_ON : GAL_LZ_OFF;
    } else if (strcmp(o, "--layout") == 0) {
      g_world.set.layout = (uint8_t)number(o, v, 0, GAL_LAYOUT_LAST);
    } else if (strcmp(o, "--font") == 0) {
      g_world.set.font = (uint8_t)number(o, v, 0, GAL_FONT_COUNT - 1);
    } else if (strcmp(o, "--style") == 0) {
      g_world.set.digit_style = (uint8_t)number(o, v, 0, GAL_STYLE_FILL_3D);
    } else if (strcmp(o, "--outline") == 0) {
      g_world.set.outline = (uint8_t)number(o, v, 0, GAL_OUTLINE_NEVER);
    } else if (strcmp(o, "--qv") == 0) {
      g_world.unob_h = number(o, v, 0, 1) ? UNOB_QV : SCREEN_H;
    } else if (strcmp(o, "--cs") == 0) {
      g_world.cs = (PreferredContentSize)number(o, v, 0, 3);
    } else if (strcmp(o, "--batt") == 0) {
      g_world.batt.charge_percent = (uint8_t)number(o, v, 0, 100);
    } else if (strcmp(o, "--charging") == 0) {
      g_world.batt.is_charging = g_world.batt.is_plugged = number(o, v, 0, 1);
    } else if (strcmp(o, "--bt") == 0) {
      g_world.connected = number(o, v, 0, 1);
    } else if (strcmp(o, "--lang") == 0) {
      g_world.set.lang = (uint8_t)number(o, v, 0, GAL_LANG_LAST);
    } else {
      usage(o, v);
    }
  }
  restart();
  ui_time_set_sync_progress((uint8_t)sync_k, (uint8_t)sync_n);
  ink_render();
  for (int i = 0; i < log_count(); i++) {
    const char *line = log_line(i);
    if (line && strncmp(line, "geo:", 4) == 0) {
      puts(line);
    }
  }
  if (log_bad()) {
    fprintf(stderr, "ui_time_geo_round: %s\n", log_last_bad());
  }
  return log_bad() ? 1 : 0;
}

#endif
