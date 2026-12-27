/* ui_time_rnd.h — l'ora sullo schermo ROTONDO (Pebble Round 2, 260×260). NON è un header qualsiasi: è un PEZZO di
 * ui_time.c, incluso una volta sola da lì subito dopo le sue variabili statiche, di cui usa tipi, variabili e funzioni.
 * Sta in un file a parte per un motivo solo: in ui_time.c ogni riga aggiunta sopra un APP_LOG ne cambia il numero di
 * riga, che finisce nel binario, e i binari di Pebble Time 2 e Pebble 2 Duo non devono cambiare per colpa del rotondo
 * (D229, D250). ui_time.c lo raggiunge con le macro RND_* definite qui in fondo: sugli schermi rettangolari valgono
 * zero o niente, e il compilatore produce lo stesso codice di prima. Specifica: docs/design/galleria-s22-round2-ora.md.
 *
 * Che cosa cambia sul rotondo (il resto è il codice di tutti):
 *  - le righe del layout (prv_round_layout, dopo prv_compute_layout): le cifre scendono dove il cerchio è abbastanza
 *    largo, la riga info sta sulle righe larghe 260 attorno al centro;
 *  - le fasce (prv_round_pick, in coda a prv_pick_mode): «Ora in alto» [47, 149), «Ora in basso» il suo specchio
 *    [108, 210), niente righe in cima o in fondo dove l'ora non arriva (meno foto da ridisegnare al minuto, e il
 *    colore del testo si decide sulle righe dove il testo sta davvero); con la Quick View «Ora in basso» si disegna
 *    come «Ora in alto», perché in cima al cerchio la riga info non ci sta;
 *  - le posizioni (prv_round_layout_time): le cifre sono centrate DA SOLE e «AM»/«PM» si appende a destra (sui
 *    rettangolari si centra il blocco intero, che qui spingerebbe le cifre contro il bordo); in «Ora grande» «PM» sta
 *    a destra dei minuti e il contatore di sync sotto, al centro; larghezza utile di ogni riga = la corda del cerchio
 *    sulle righe che la riga occupa davvero;
 *  - il margine della riga info (RND_INFO_MX).
 * Tutto ciò che si disegna deve restare dentro il cerchio con margine: lo provano test/test_ui_time.c su ogni minuto
 * e tools/gate/gate_round.sh in emulatore (build di prova GALLERIA_DEBUG_GEOM / GALLERIA_DEBUG_INK, in fondo). */
#ifndef GALLERIA_UI_TIME_RND_H
#define GALLERIA_UI_TIME_RND_H

#if defined(PBL_ROUND)
#include "round_geom.h"

/* Funzioni di ui_time.c definite più avanti nel file. */
static int16_t prv_ay(int16_t y, int16_t h);
static int16_t prv_strip_y(uint8_t size, int16_t fill_y);
static GSize prv_measure(const char *text, GFont font, int16_t h);
static void prv_shift_row(GlyphPos *row, uint8_t n, int16_t dx);
static int16_t prv_place_row_fit(GlyphPos *row, uint8_t *n, uint8_t size, const char *s, uint8_t count,
                                 int16_t cell, int16_t colon, int16_t gap, int16_t extra, int16_t max_w);

#define RND_TOP            47   /* prima riga della fascia di «Ora in alto»: riempimento (52) − anello − ombra − 1. Con
                                   l'ombra nel conto la fascia specchiata copre anche l'ombra sotto le cifre */
#define RND_BOTTOM_PAD     3    /* «Ora in basso» sta 3 righe sopra lo specchio esatto: sotto le cifre, oltre all'anello,
                                   c'è l'ombra (2 px, in diagonale), e così il margine dal bordo resta vicino a quello di
                                   «Ora in alto» (il caso più stretto di tutti è Barlow qui, sull'ombra in basso a destra) */
#define RND_DIGITS_MARGIN  6    /* colonne libere per lato fra la griglia delle cifre e il bordo del cerchio */
#define RND_FIT_MARGIN     2    /* = FIT_MARGIN di ui_time.c, che prv_place_row_fit toglie già da sé */
#define RND_INFO_MARGIN    20   /* margine della riga info dal bordo (sui rettangolari MARGIN_X = 4) */
#define RND_AMPM_INK_TOP   5    /* Gothic 14 Bold: le lettere occupano le righe 5..13 del box */
#define RND_LECO_INK_H     42   /* LECO 60: le cifre occupano le ultime 42 righe del box */
#define RND_SYNC_B_Y       236  /* «Ora grande»: riga dell'icona di sync, sotto i minuti (ombra fino alla 233). Con l'alone
                                   l'arco dell'icona esce di 2 righe dal suo box di 14: 234..251, e alla 252 il margine sarebbe 5 */

#if defined(GALLERIA_DEBUG_GEOM) && GALLERIA_DEBUG_GEOM >= 2
#define RND_FAULT_DX       40   /* build di prova, guasto VOLUTO: le cifre (e «PM» con loro) 40 px più a destra in ogni
                                   disposizione; il controllo deve dire bad ≠ 0 (o il test host deve fallire) */
#else
#define RND_FAULT_DX       0
#endif

static int16_t s_rnd_info_mx = RND_INFO_MARGIN;   /* margine della riga info alle SUE righe (prv_round_pick) */

/* Le righe del layout sul rotondo; il resto (font, celle, altezze) è quello degli schermi larghi di
 * prv_compute_layout, che resta com'è. Assegnazioni con il numero scritto, una per campo: le rilegge
 * test/gen_preview_fixture.py. «Ora in alto»: riempimento delle cifre dalla riga 52 (strip 50..121), riga info 125..146
 * (123..150 con il testo grande). «Ora grande»: ore 28..121 e minuti 136..229, cioè un blocco a metà schermo (strip
 * 26..125 e 134..233). */
static void prv_round_layout(void) {
#ifdef GALLERIA_DEBUG_CS
  /* Build di prova: finge la dimensione del testo scelta nelle impostazioni dell'orologio (3 = la più grande). Il
   * comando dell'emulatore la rifiuta sul rotondo; sull'orologio vero esiste (Impostazioni → Display). */
  s_lay.content_size = (PreferredContentSize)GALLERIA_DEBUG_CS;
  if (s_lay.content_size == PreferredContentSizeExtraLarge) {
    s_lay.info_font = fonts_get_system_font(FONT_KEY_GOTHIC_24_BOLD);
    s_lay.info_h = 28;
    s_lay.sync_icon = 20;
  }
#endif
  s_lay.leco_y = 49;
  s_lay.leco_bottom = 109;
  if (s_lay.content_size == PreferredContentSizeExtraLarge) {
    s_lay.info_y = 123;
  } else {
    s_lay.info_y = 125;
  }
  s_lay.a_fill_y = 52;
  s_lay.b_hh_fill_y = 28;
  s_lay.b_mm_fill_y = 136;
}

/* Fasce sul rotondo, in coda a prv_pick_mode (che ha già scelto la modalità e messo i valori dei rettangolari).
 * «Ora grande»: come sui rettangolari, fascia dalla riga dei minuti in giù e colore deciso su tutto il cerchio.
 * Le altre: fascia e zona del colore coincidono e non partono dalla riga 0. */
static void prv_round_pick(void) {
  if (s_lay.mode == MODE_B_SPRITE) {
    return;
  }
  if (s_lay.mode == MODE_B_QV) {
    s_lay.band_h = (int16_t)(s_lay.band_h - RND_TOP);          /* riga singola senza riga info: [47, 124) */
  } else {
    s_lay.band_h = (int16_t)(s_lay.info_y + s_lay.info_h + 2 - RND_TOP);
    /* Con la Quick View (161 righe libere) la fascia specchiata salirebbe dove il cerchio è stretto e la riga info
     * non entra: «Ora in basso» si disegna come «Ora in alto», che ci sta tutta. */
    s_lay.bottom = s_lay.bottom && s_unob_h >= s_lay.full.size.h;
  }
  s_lay.band_y = s_lay.bottom ? (int16_t)(s_unob_h - RND_BOTTOM_PAD - RND_TOP - s_lay.band_h) : RND_TOP;
  s_lay.luma_y = s_lay.band_y;
  s_lay.luma_h = s_lay.band_h;
  const int16_t iy = prv_ay(s_lay.info_y, s_lay.info_h);
  s_rnd_info_mx = (int16_t)(RND_INFO_MARGIN + round_rows_inset(iy, (int16_t)(iy + s_lay.info_h)));
}

/* Larghezza da passare a prv_place_row_fit per una riga di cifre della taglia data con la strip a strip_y: la corda
 * del cerchio sulle righe che hanno inchiostro (anello sopra, riempimento, anello e ombra sotto: non le righe vuote in
 * fondo alla strip dei font più bassi), meno RND_DIGITS_MARGIN per lato. */
static int16_t prv_round_row_w(uint8_t size, int16_t strip_y) {
  const DigitStripMetrics *m = ui_digits_metrics(size);
  const int16_t ink_h = m ? (int16_t)(2 * (int16_t)m->ring + (int16_t)m->digit_h + (int16_t)m->shadow) : 0;
  const int16_t inset = round_rows_inset(strip_y, (int16_t)(strip_y + ink_h));
  return (int16_t)(ROUND_SIDE - 2 * (inset + RND_DIGITS_MARGIN - RND_FIT_MARGIN));
}

/* «Ora grande»: icona + "k/n" della sync sotto i minuti, al centro (sui rettangolari in basso a sinistra, che qui è
 * fuori dal cerchio). Sta nella fascia dinamica. */
static void prv_round_layout_sync_b(void) {
  const GSize sz = prv_measure(s_sync_buf, s_lay.ampm_font, s_lay.info_h);
  const int16_t tot = (int16_t)(SYNC_ICON_B + SYNC_GAP + sz.w);
  s_rc_sync_b = GRect((s_lay.full.size.w - tot) / 2, RND_SYNC_B_Y, tot + 2, sz.h + 2);
}

/* Posizioni dell'ora sul rotondo: lo stesso compito di prv_layout_time, che qui non viene eseguita. */
static void prv_round_layout_time(void) {
  const int16_t w = s_lay.full.size.w;
  const GSize as = prv_measure(s_ampm_buf, s_lay.ampm_font, s_lay.info_h);
  int16_t pm_x, pm_y;                    /* origine del box di «AM»/«PM» */
  s_row1_n = s_row2_n = 0;

  if (s_lay.mode == MODE_B_SPRITE) {
    /* Ore sopra minuti, ogni riga centrata (come sui rettangolari). «PM» a destra dei minuti, con il capo delle
     * lettere a filo del capo delle cifre: lì il cerchio è largo 260; l'angolo in basso a destra non esiste. */
    uint8_t hh_n = 0;
    const char *mm = s_time_buf;
    while (*mm && *mm != ':') {
      mm++;
      hh_n++;
    }
    if (*mm == ':') {
      mm++;
    }
    s_row1_y = prv_strip_y(DIGITS_SIZE_B, s_lay.b_hh_fill_y);
    s_row2_y = prv_strip_y(DIGITS_SIZE_B, s_lay.b_mm_fill_y);
    const int16_t hh_w = prv_place_row_fit(s_row1, &s_row1_n, DIGITS_SIZE_B, s_time_buf, hh_n, s_lay.b_cell, s_lay.b_cell,
                                           s_lay.b_gap, 0, prv_round_row_w(DIGITS_SIZE_B, s_row1_y));
    const int16_t mm_w = prv_place_row_fit(s_row2, &s_row2_n, DIGITS_SIZE_B, mm, 2, s_lay.b_cell, s_lay.b_cell,
                                           s_lay.b_gap, 0, prv_round_row_w(DIGITS_SIZE_B, s_row2_y));
    prv_shift_row(s_row1, s_row1_n, (int16_t)((w - hh_w) / 2 + RND_FAULT_DX));
    prv_shift_row(s_row2, s_row2_n, (int16_t)((w - mm_w) / 2 + RND_FAULT_DX));
    pm_x = (int16_t)((w - mm_w) / 2 + RND_FAULT_DX + mm_w + AMPM_GAP);
    pm_y = (int16_t)(s_lay.b_mm_fill_y - RND_AMPM_INK_TOP);
    if (s_sync_index) {
      prv_round_layout_sync_b();
    }
  } else if (s_lay.mode == MODE_A_LECO) {
    const GSize ts = prv_measure(s_time_buf, s_lay.leco_font, s_lay.leco_h);
    int16_t x0 = (int16_t)((w - ts.w) / 2);
    if (x0 < 0) {
      x0 = 0;
    }
    x0 = (int16_t)(x0 + RND_FAULT_DX);
    const int16_t leco_y = prv_ay(s_lay.leco_y, s_lay.leco_h);
    const int16_t leco_bottom = (int16_t)(leco_y + (s_lay.leco_bottom - s_lay.leco_y));
    s_rc_time = GRect(x0, leco_y, ts.w + 2, s_lay.leco_h);
    pm_x = (int16_t)(x0 + ts.w + AMPM_GAP);
    /* «Ora in alto»: base di «PM» sulla base delle cifre. «Ora in basso»: lì sotto il cerchio stringe, quindi capo
     * di «PM» sul capo delle cifre, dove è largo. */
    pm_y = s_lay.bottom ? (int16_t)(leco_bottom - RND_LECO_INK_H - RND_AMPM_INK_TOP) : (int16_t)(leco_bottom - as.h);
  } else {
    /* MODE_A_SPRITE e MODE_B_QV: riga unica con la strip A. Le celle non si stringono in 12 h (AMPM_SHRINK serve ai
     * rettangolari per far posto a «PM» dentro lo schermo). */
    const DigitStripMetrics *m = ui_digits_metrics(DIGITS_SIZE_A);
    const int16_t digit_h = m ? (int16_t)m->digit_h : 0;
    const int16_t fill_y = prv_ay(s_lay.a_fill_y, digit_h);
    s_row1_y = prv_strip_y(DIGITS_SIZE_A, fill_y);
    const int16_t total = prv_place_row_fit(s_row1, &s_row1_n, DIGITS_SIZE_A, s_time_buf, MAX_GLYPHS, s_lay.a_cell,
                                            s_lay.a_colon, 0, 0, prv_round_row_w(DIGITS_SIZE_A, s_row1_y));
    int16_t x0 = (int16_t)((w - total) / 2);
    if (x0 < 0) {
      x0 = 0;
    }
    x0 = (int16_t)(x0 + RND_FAULT_DX);
    prv_shift_row(s_row1, s_row1_n, x0);
    pm_x = (int16_t)(x0 + total + AMPM_GAP);
    pm_y = s_lay.bottom ? (int16_t)(fill_y - RND_AMPM_INK_TOP) : (int16_t)(fill_y + digit_h - as.h);
  }
  s_rc_ampm = GRect(pm_x, pm_y, as.w + 2, as.h + 2);
}

/* ---- build di prova (mai in produzione) ----
 * GALLERIA_DEBUG_GEOM=1: dopo ogni disegno in cui è cambiato qualcosa, le posizioni CALCOLATE (righe `geo:`), che il
 * test host riproduce con lo stesso C e il gate confronta. =2 aggiunge un guasto voluto: le cifre, e «PM» con loro,
 * 40 px più a destra in OGNI disposizione e con ogni font (RND_FAULT_DX), per provare che l'allarme suona.
 *   geo: t=<ora><a|p|-> lay= font= m= bot= b=<y>+<h> ub= cs=     aspetto effettivo, modalità, fascia, area libera
 *   geo: r1 y=<riga 0 della strip> <glifo>@<x>+<passo> …           riga di cifre (r2 = minuti in «Ora grande»)
 *   geo: lt <x>,<y> <w>x<h>                                        box dell'ora con il font di sistema
 *   geo: am <x>,<y> <w>x<h>                                        box di AM/PM
 *   geo: L <x>,<y> <w> <s|b|y>   B <x>,<y> <w> c<0|1>   D <x>,<y> <w> n=<byte>    riga info: sinistra (passi, BT,
 *                                                                  sync), batteria (c1 in carica), data
 *   geo: S <x>,<y> <w>x<h>                                         sync in «Ora grande»
 *   geo: end n=<righe del blocco>
 * GALLERIA_DEBUG_INK=1: dopo OGNI disegno rilegge il framebuffer e conta l'INCHIOSTRO, cioè i pixel diversi dalla foto
 * che ci sta sotto (esatto su una foto a tinta unita di un colore che il testo non usa):
 *   ink: n=<pixel> x=<prima>..<ultima colonna> y=<prima>..<ultima riga> at=<x>,<y> min=<margine> bad=<pixel>
 * Il margine di un pixel è il più grande m per cui (2x − 259)² + (2y − 259)² ≤ (260 − 2m)²: quanto sta dentro il
 * cerchio ideale di diametro 260, che è tutto dentro la maschera del firmware. min = il margine peggiore, at = dove,
 * bad = pixel con margine sotto RND_INK_MIN; `bad=` in fondo, dove lo cercano gli strumenti del gate.
 * Mai con GALLERIA_DEBUG_TIMING: il controllo sta dentro il disegno e ne falsa i tempi. */
#ifdef GALLERIA_DEBUG_GEOM
static void prv_round_geo_row(const char *tag, const GlyphPos *row, uint8_t n, int16_t y) {
  char line[80];
  int len = snprintf(line, sizeof(line), "geo: %s y=%d", tag, (int)y);
  for (uint8_t i = 0; i < n && len < (int)sizeof(line) - 12; i++) {
    len += snprintf(line + len, sizeof(line) - (size_t)len, " %c@%d+%d",
                    row[i].glyph == DIGITS_GLYPH_COLON ? ':' : (char)('0' + row[i].glyph), (int)row[i].x, (int)row[i].adv);
  }
  APP_LOG(APP_LOG_LEVEL_INFO, "%s", line);
}

static void prv_round_geo(void) {
  /* Impronta di ciò che si stampa: il blocco esce solo quando cambia (non a ogni ridisegno identico). */
  static uint32_t s_seen;
  uint32_t sig = 2166136261u;
#define RND_SIG(v) (sig = (sig ^ (uint32_t)(v)) * 16777619u)
  for (uint8_t i = 0; s_time_buf[i]; i++) {
    RND_SIG(s_time_buf[i]);
  }
  RND_SIG(s_ampm_buf[0]); RND_SIG(s_look.layout); RND_SIG(s_look.font); RND_SIG(s_lay.mode); RND_SIG(s_lay.bottom);
  RND_SIG(s_lay.band_y); RND_SIG(s_lay.band_h); RND_SIG(s_unob_h); RND_SIG(s_lay.content_size);
  RND_SIG(s_rc_ampm.origin.x); RND_SIG(s_rc_ampm.origin.y);
  RND_SIG(s_show_left); RND_SIG(s_show_sync); RND_SIG(s_show_bt_icon); RND_SIG(s_show_batt); RND_SIG(s_show_date);
  RND_SIG(s_rc_left.origin.x); RND_SIG(s_rc_left.size.w); RND_SIG(s_rc_batt.origin.x); RND_SIG(s_rc_batt.size.w);
  RND_SIG(s_rc_date.origin.x); RND_SIG(s_rc_date.size.w); RND_SIG(s_rc_left.origin.y); RND_SIG(s_batt.is_charging);
  RND_SIG(s_sync_index); RND_SIG(s_rc_sync_b.origin.x); RND_SIG(s_rc_sync_b.size.w);
#undef RND_SIG
  if (sig == s_seen) {
    return;
  }
  s_seen = sig;
  int n = 1;
  const bool mode_a = s_lay.mode == MODE_A_LECO || s_lay.mode == MODE_A_SPRITE;
  APP_LOG(APP_LOG_LEVEL_INFO, "geo: t=%s%c lay=%u font=%u m=%u bot=%d b=%d+%d ub=%d cs=%d", s_time_buf,
          s_ampm_buf[0] ? (char)(s_ampm_buf[0] + ('a' - 'A')) : '-', (unsigned)s_look.layout, (unsigned)s_look.font,
          (unsigned)s_lay.mode, (int)s_lay.bottom, (int)s_lay.band_y, (int)s_lay.band_h, (int)s_unob_h,
          (int)s_lay.content_size);
  if (s_lay.mode == MODE_A_LECO) {
    APP_LOG(APP_LOG_LEVEL_INFO, "geo: lt %d,%d %dx%d", (int)s_rc_time.origin.x, (int)s_rc_time.origin.y,
            (int)s_rc_time.size.w, (int)s_rc_time.size.h);
    n++;
  } else {
    prv_round_geo_row("r1", s_row1, s_row1_n, s_row1_y);
    n++;
    if (s_lay.mode == MODE_B_SPRITE) {
      prv_round_geo_row("r2", s_row2, s_row2_n, s_row2_y);
      n++;
    }
  }
  if (s_ampm_buf[0]) {
    APP_LOG(APP_LOG_LEVEL_INFO, "geo: am %d,%d %dx%d", (int)s_rc_ampm.origin.x, (int)s_rc_ampm.origin.y,
            (int)s_rc_ampm.size.w, (int)s_rc_ampm.size.h);
    n++;
  }
  if (mode_a) {
    if (s_show_left) {
      APP_LOG(APP_LOG_LEVEL_INFO, "geo: L %d,%d %d %c", (int)s_rc_left.origin.x, (int)s_rc_left.origin.y,
              (int)s_rc_left.size.w, s_show_sync ? 'y' : s_show_bt_icon ? 'b' : 's');
      n++;
    }
    if (s_show_batt) {
      APP_LOG(APP_LOG_LEVEL_INFO, "geo: B %d,%d %d c%d", (int)s_rc_batt.origin.x, (int)s_rc_batt.origin.y,
              (int)s_rc_batt.size.w, (int)s_batt.is_charging);
      n++;
    }
    if (s_show_date) {
      APP_LOG(APP_LOG_LEVEL_INFO, "geo: D %d,%d %d n=%d", (int)s_rc_date.origin.x, (int)s_rc_date.origin.y,
              (int)s_rc_date.size.w, (int)strlen(s_date_buf));
      n++;
    }
  } else if (s_lay.mode == MODE_B_SPRITE && s_sync_index) {
    APP_LOG(APP_LOG_LEVEL_INFO, "geo: S %d,%d %dx%d", (int)s_rc_sync_b.origin.x, (int)s_rc_sync_b.origin.y,
            (int)s_rc_sync_b.size.w, (int)s_rc_sync_b.size.h);
    n++;
  }
  APP_LOG(APP_LOG_LEVEL_INFO, "geo: end n=%d", n + 1);
}
#endif /* GALLERIA_DEBUG_GEOM */

#ifdef GALLERIA_DEBUG_INK
#define RND_INK_MIN 2                    /* margine sotto il quale un pixel d'inchiostro è un difetto */

static void prv_round_ink(GContext *ctx) {
  GBitmap *fb = graphics_capture_frame_buffer(ctx);
  if (!fb) {
    APP_LOG(APP_LOG_LEVEL_WARNING, "ink: framebuffer NULL bad=1");
    return;
  }
  const uint8_t *photo = ui_photo_is_loaded() ? ui_photo_data(NULL) : NULL;   /* senza foto lo sfondo è nero */
  const int32_t lim = (int32_t)(ROUND_SIDE - 2 * RND_INK_MIN) * (ROUND_SIDE - 2 * RND_INK_MIN);
  unsigned n = 0, bad = 0;
  int32_t worst = -1;
  int at_x = -1, at_y = -1, l = ROUND_SIDE, r = -1, t = ROUND_SIDE, b = -1;
  for (int16_t y = 0; y < ROUND_SIDE; y++) {
    const GBitmapDataRowInfo ri = gbitmap_get_data_row_info(fb, (uint16_t)y);
    const int16_t x0 = round_row_x0((uint16_t)y);
    const uint8_t *row = photo;
    if (photo) {
      photo += round_row_bytes((uint16_t)y);
    }
    if (!ri.data) {
      continue;
    }
    for (int16_t x = ri.min_x; x <= ri.max_x; x++) {
      const uint8_t want = (row && x >= x0 && x < ROUND_SIDE - x0)
          ? (uint8_t)(0xC0u | round_stored_px(row, (uint16_t)(x - x0))) : (uint8_t)0xC0u;
      if (ri.data[x] == want) {
        continue;
      }
      n++;
      const int32_t dx = 2 * x - (ROUND_SIDE - 1), dy = 2 * y - (ROUND_SIDE - 1);
      const int32_t d2 = dx * dx + dy * dy;
      if (d2 > worst) {
        worst = d2;
        at_x = x;
        at_y = y;
      }
      if (d2 > lim) {
        bad++;
      }
      if (x < l) { l = x; }
      if (x > r) { r = x; }
      if (y < t) { t = y; }
      if (y > b) { b = y; }
    }
  }
  graphics_release_frame_buffer(ctx, fb);
  int m = -1;                            /* -1 = inchiostro fuori dal cerchio ideale (o nessun inchiostro: n=0) */
  while (m < ROUND_HALF - 1 && (int32_t)(ROUND_SIDE - 2 * (m + 1)) * (ROUND_SIDE - 2 * (m + 1)) >= worst) {
    m++;
  }
  APP_LOG(APP_LOG_LEVEL_INFO, "ink: n=%u x=%d..%d y=%d..%d at=%d,%d min=%d bad=%u", n, l, r, t, b, at_x, at_y,
          n ? m : -1, bad);
}
#endif /* GALLERIA_DEBUG_INK */

static void prv_round_after_draw(GContext *ctx) {
#ifdef GALLERIA_DEBUG_GEOM
  prv_round_geo();
#endif
#ifdef GALLERIA_DEBUG_INK
  prv_round_ink(ctx);
#else
  (void)ctx;
#endif
}

/* ---- gli agganci usati da ui_time.c ---- */
#define RND_LAYOUT()        prv_round_layout()                 /* ui_time_init, dopo prv_compute_layout */
#define RND_PICK()          prv_round_pick()                   /* in coda a prv_pick_mode */
#define RND_TAKES(call)     do { call; return; } while (0)     /* il rotondo fa da sé e la funzione finisce lì */
#define RND_AY_TOP          RND_TOP                            /* prv_ay: lo specchio conta dalla prima riga della fascia alta */
#define RND_INFO_MX         s_rnd_info_mx                      /* prv_layout_info: margine della riga info */
#define RND_COMPACT_DY(dy)  ((void)(dy), 0)                    /* ostruzione più alta del previsto: le cifre restano dove
                                                                  sono (più su il cerchio stringe e le taglierebbe) */
#define RND_AFTER_DRAW(ctx) prv_round_after_draw(ctx)          /* in fondo a prv_update_proc: solo build di prova */

#else  /* schermi rettangolari: niente, e lo stesso codice macchina di prima */

#define RND_LAYOUT()        ((void)0)
#define RND_PICK()          ((void)0)
#define RND_TAKES(call)     ((void)0)
#define RND_AY_TOP          0
#define RND_INFO_MX         MARGIN_X
#define RND_COMPACT_DY(dy)  (dy)
#define RND_AFTER_DRAW(ctx) ((void)0)

#endif /* PBL_ROUND */

#endif /* GALLERIA_UI_TIME_RND_H */
