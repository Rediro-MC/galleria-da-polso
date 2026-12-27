/* ui_time.c — vedi ui_time.h. Regole CLAUDE.md: buffer static, niente malloc in update_proc,
 * GSize del testo memorizzate al tick, antialias off, un solo layer_mark_dirty per tick.
 * S2: sfondo = foto (ui_photo), colore testo da luma.c (una volta per foto), alone opzionale.
 * S3: cifre come sprite (ui_digits) nel layout A (o LECO di sistema) e nel layout B a tutto
 * schermo (HH sopra MM); con Quick View il layout B ripiega su una riga con la strip A, che in B
 * viene caricata solo per la durata della Quick View (S7, D16: −8.152 B di heap a regime).
 * S8-stile (D20/D21): le strip hanno un anello spesso `ring` px e un'ombra 3D `shadow` px come indici
 * di palette; le costanti di layout sono la prima riga del RIEMPIMENTO e la strip parte `ring` righe
 * più su (prv_strip_y); lo stile (pieno / trasparente / 3D) è solo palette (prv_apply_text_style).
 * S14 (D136): «Ora in basso» (GAL_LAYOUT_A_BOTTOM) = il layout A specchiato dentro la sua fascia, ancorata al fondo dell'area non
 * ostruita (riga info sopra, cifre a filo del fondo): stesse modalità A + il flag s_lay.bottom, posizioni effettive da prv_ay(); la fascia sale con la Quick View.
 * S22 (D248): sullo schermo ROTONDO righe, fasce e posizioni dell'ora stanno in ui_time_rnd.h, un pezzo di questo file raggiunto con le macro RND_*. */
#include <pebble.h>
#include "ui_time.h"
#include "ui_photo.h"
#include "ui_digits.h"
#include "luma.h"
#include "settings.h"
#include "look.h"
#include "model.h"
#include "timefmt.h"
#include "datefmt.h"
#include "gal_log.h"

_Static_assert(GAL_FONT_LECO == 3 && DIGITS_FONT_COUNT + 1 == GAL_FONT_COUNT,
               "ogni font sprite dell'enum ha la sua strip (D22): solo LECO (3) non ne ha; un font nuovo vuole strip e risorse");

/* ---- geometria (numeri da docs/design/galleria.md §3.1–§3.3) ---- */
#define MARGIN_X        4
#define INFO_GAP        6     /* spazio minimo fra le celle della riga info */
#define AMPM_GAP        4     /* spazio fra cifre e AM/PM */
#define BT_ICON_W       10
#define BT_ICON_H       16
#define BOLT_W          8
#define BOLT_H          14
#define BOLT_GAP        2
#define MAX_GLYPHS      5     /* "HH:MM" */
#define SYNC_GAP        3     /* S10 (D32): spazio fra l'icona di sync e "k/n" */
#define SYNC_ICON_B     14    /* icona di sync nel layout B (Gothic 14 Bold) e su flint: alta come il font (a 12 px l'anello da 2 px sembrava una U; gate S10) */
#define SYNC_THIN       PBL_IF_BW_ELSE(true, false)   /* tratto 1 px su flint, 2 px (arco) su emery */
#define AMPM_SHRINK     2     /* in 12 h le celle delle CIFRE (non del ':') si stringono di 2 px per AM/PM (§3.1) */

/* Modalità effettiva = impostazioni + strip caricate + area non ostruita. «Ora in basso» (S14, D136) NON è una modalità: è MODE_A_LECO/MODE_A_SPRITE + il flag s_lay.bottom (specchio). */
enum { MODE_A_LECO = 0, MODE_A_SPRITE = 1, MODE_B_SPRITE = 2, MODE_B_QV = 3 };

typedef struct {
  GRect   full;                 /* bounds del layer (schermo intero) */
  PreferredContentSize content_size;   /* letto una volta (regola 1) */
  /* layout A con LECO di sistema (S1) */
  int16_t leco_y, leco_h;       /* box del testo ora: (0, leco_y, w, leco_h) */
  int16_t leco_bottom;          /* riga sotto l'ultimo pixel delle cifre LECO (misurata sugli screenshot) */
  int16_t info_y, info_h;       /* riga info (solo layout A) */
  int16_t sync_icon;            /* S10: lato dell'icona di sync nella riga info (16, 20 con ExtraLarge, 12 su flint) */
  /* layout A con sprite: PRIMA RIGA DEL RIEMPIMENTO (la strip parte `ring` righe più su: S8-stile, D20),
   * passo delle celle in 24 h (cifra, due punti) */
  int16_t a_fill_y, a_cell, a_colon;
  /* layout B: prima riga del riempimento di HH e MM, cella e gap */
  int16_t b_hh_fill_y, b_mm_fill_y, b_cell, b_gap;
  GFont   leco_font, ampm_font, info_font;
  /* dinamici (prv_pick_mode) */
  uint8_t mode;
  bool    bottom;               /* S14 (D136): layout A specchiato («Ora in basso»); mai in MODE_B_* */
  int16_t band_y, band_h;       /* fascia dinamica [band_y, band_y + band_h): tutto ciò che cambia al tick sta qui (band_y 0 salvo B e A in basso; sul rotondo 47 anche in A in alto) */
  int16_t luma_y, luma_h;       /* fascia valutata da luma: [luma_y, luma_y + luma_h) (luma_y = band_y in A in basso, 0 altrove; in B tutto lo schermo: le due righe; sul rotondo luma_y = band_y in ogni A) */
} UiLayout;

typedef struct { uint8_t glyph; int16_t x, adv; } GlyphPos;

static Layer   *s_layer;
static Layer   *s_root;
static UiLayout s_lay;
static GPath   *s_bolt_path;
static bool     s_full_redraw = true;
static bool     s_first_render_logged;
static int16_t  s_unob_h;        /* altezza dell'area non ostruita (aggiornata da unobstructed_changed) */
/* AF (D211): aspetto EFFETTIVO della foto a video = impostazioni generali + voci scelte dalla foto. Lo aggiorna
 * solo prv_sync_look (init, cambio foto, cambio di impostazioni o di aspetto): strip, modalità e palette leggono
 * QUESTO, non settings_get(), per disposizione, font, stile cifre e colore dell'ora. */
static GalLook  s_look;
enum { LOOK_CH_LAYOUT = 1, LOOK_CH_FONT = 2, LOOK_CH_STYLE = 4, LOOK_CH_COLOR = 8,
       LOOK_CH_GEOM = LOOK_CH_LAYOUT | LOOK_CH_FONT };

/* Stato mostrato (aggiornato al tick / su evento, mai in update_proc). */
static char  s_time_buf[TIMEFMT_HHMM_BUFSZ];
static char  s_ampm_buf[3];
static char  s_steps_buf[16];
static char  s_batt_buf[8];
static char  s_date_buf[24];     /* >= DATEFMT_BUFSZ (S10; S11: "Sáb 31 de Set" = 14 B + NUL) */
static char  s_sync_buf[8];      /* "255/255" (S5a; S10: senza parole, D32) */
static uint8_t s_sync_index, s_sync_count;
static bool  s_connected = true;
static bool  s_steps_ok;
static BatteryChargeState s_batt;
static char  s_thousands_sep = '.';

/* Posizioni calcolate al tick (GSize memorizzate: regola 12). */
static GRect s_rc_time, s_rc_ampm, s_rc_left, s_rc_batt, s_rc_date;
static GRect s_rc_sync_b;        /* R10 (S9): icona + "k/n" in basso a sinistra della fascia MM nel layout B (S10: icona compresa) */
static bool  s_show_bt_icon, s_show_left, s_show_batt, s_show_date, s_show_sync;
/* Sprite: riga 1 (unica in A / HH in B) e riga 2 (MM in B). */
static GlyphPos s_row1[MAX_GLYPHS], s_row2[MAX_GLYPHS];
static uint8_t  s_row1_n, s_row2_n;
static int16_t  s_row1_y, s_row2_y;
static char     s_prev_hh[3];    /* ore dell'ultimo tick: in B la riga HH (fuori fascia) si ridisegna solo se cambia */

/* Colore testo (S2): deciso da luma.c sulla fascia dinamica + impostazioni, in ui_time_photo_changed
 * (mai nel tick). s_fg = testo/riempimento, s_bg = alone/contorno. */
static LumaResult s_luma;
static GColor s_fg, s_bg;
static bool   s_halo;
/* Offset dell'alone del testo di sistema: i primi 4 "a croce" (font piccoli), tutti e 8 per LECO. */
static const int8_t HALO_OFFS[8][2] = { {-1, 0}, {1, 0}, {0, -1}, {0, 1}, {-1, -1}, {1, -1}, {-1, 1}, {1, 1} };

_Static_assert(sizeof(s_date_buf) >= DATEFMT_BUFSZ, "s_date_buf deve contenere la data piu' lunga di datefmt (S10)");

static const GPathInfo s_bolt_info = {
  .num_points = 7,
  .points = (GPoint[]) { {4, 0}, {0, 8}, {3, 8}, {2, 14}, {8, 5}, {5, 5}, {6, 0} },
};
#include "ui_time_rnd.h"   /* S22: la parte per lo schermo rotondo e le macro RND_* (sui rettangolari valgono zero o niente) */

#ifdef GALLERIA_DEBUG_TIMING
/* Hook di misura (S7, O3): ms fra due time_ms, mai negativo (pypkjs risincronizza l'orologio di ±1 s).
 * Solo in build di misura: un log per render ("draw:") e per tick ("tick:"). */
static int32_t prv_elapsed_ms(time_t s0, uint16_t ms0) {
  time_t s1 = 0;
  uint16_t ms1 = 0;
  time_ms(&s1, &ms1);
  const int32_t dt = (int32_t)(s1 - s0) * 1000 + ((int32_t)ms1 - (int32_t)ms0);
  return dt < 0 ? 0 : dt;
}
#endif

/* ---------------------------------------------------------------- layout */

static void prv_compute_layout(Layer *root) {
  s_lay.full = layer_get_bounds(root);
  const bool wide = s_lay.full.size.w >= 180;              /* 200 px: emery-class */
  s_lay.content_size = preferred_content_size();            /* letto una volta */

  if (wide) {
    s_lay.leco_font = fonts_get_system_font(FONT_KEY_LECO_60_BOLD_NUMBERS_AM_PM); /* cifre 42 px */
    s_lay.leco_y = 6;
    s_lay.leco_h = 60;
    s_lay.leco_bottom = s_lay.leco_y + 60;      /* cifre a y 24..65: a filo del fondo del box */
    if (s_lay.content_size == PreferredContentSizeExtraLarge) {
      s_lay.info_font = fonts_get_system_font(FONT_KEY_GOTHIC_24_BOLD);
      s_lay.info_y = 80;
      s_lay.info_h = 28;
      s_lay.sync_icon = 20;                     /* D32: altezza del font della riga (Gothic 24) */
    } else {
      s_lay.info_font = fonts_get_system_font(FONT_KEY_GOTHIC_18_BOLD);
      s_lay.info_y = 82;
      s_lay.info_h = 22;
      s_lay.sync_icon = 16;                     /* Gothic 18 */
    }
    s_lay.a_fill_y = 9;   s_lay.a_cell = 40; s_lay.a_colon = 16;    /* §3.1: 40|40|16|40|40 = 176, x0 12; riempimento da y 9 (strip 8 con anello 1, 7 con anello 2) */
    s_lay.b_hh_fill_y = 13; s_lay.b_mm_fill_y = 121; s_lay.b_cell = 64; s_lay.b_gap = 8;   /* §3.2: strip a 12/120 con anello 1, 11/119 con anello 2 */
  } else {
    s_lay.leco_font = fonts_get_system_font(FONT_KEY_LECO_42_NUMBERS);            /* cifre 29 px */
    s_lay.leco_y = 6;
    s_lay.leco_h = 44;
    s_lay.leco_bottom = s_lay.leco_y + 42;      /* cifre a y 19..47 */
    s_lay.info_font = fonts_get_system_font(FONT_KEY_GOTHIC_14_BOLD);
    s_lay.info_y = 56;
    s_lay.info_h = 18;
    s_lay.sync_icon = SYNC_ICON_B;              /* Gothic 14 */
    s_lay.a_fill_y = 7;   s_lay.a_cell = 28; s_lay.a_colon = 12;    /* §3.3: 28|28|12|28|28 = 124, x0 10; riempimento da y 7 */
    s_lay.b_hh_fill_y = 13; s_lay.b_mm_fill_y = 93; s_lay.b_cell = 48; s_lay.b_gap = 8;
  }
  s_lay.ampm_font = fonts_get_system_font(FONT_KEY_GOTHIC_14_BOLD);
}

/* Strip del font (D22): gal_font_strip() e la tabella generata concordano (_Static_assert sopra); -1 = LECO
 * o valore fuori intervallo (il controllo sull'indice resta come difesa). */
static int8_t prv_strip_index(uint8_t font) {
  const int8_t idx = gal_font_strip(font);
  return (idx >= 0 && idx < (int8_t)DIGITS_STRIPS) ? idx : -1;
}

/* Il font in uso (aspetto effettivo) è un font sprite? LECO e valori fuori intervallo no. */
static bool prv_sprite_font(void) {
  return prv_strip_index(s_look.font) >= 0;
}

/* AF (D211): ricalcola l'aspetto effettivo dalla foto a video (model_current_look) e dalle impostazioni generali.
 * Ritorna i LOOK_CH_* delle voci cambiate rispetto a quello in uso (0 = uguale). Una riga di log solo se log è
 * vero (all'avvio no: disposizione, font e stile effettivi sono già nella riga `ui_time: cs=…`) e solo se c'entra
 * un aspetto per foto (parola ≠ 0 adesso o prima): senza aspetti per foto i log restano quelli della 1.2.0 (D216). */
static uint8_t prv_sync_look(bool log) {
  static uint16_t s_raw_prev;
  const uint16_t raw = model_current_look();
  const GalLook n = gal_look_resolve(settings_get(), raw);
  const uint8_t ch = (uint8_t)((n.layout != s_look.layout ? LOOK_CH_LAYOUT : 0) | (n.font != s_look.font ? LOOK_CH_FONT : 0)
                             | (n.digit_style != s_look.digit_style ? LOOK_CH_STYLE : 0)
                             | (n.text_color != s_look.text_color ? LOOK_CH_COLOR : 0));
  if (ch) {
    s_look = n;
  }
  const bool own = raw != GAL_LOOK_NONE || s_raw_prev != GAL_LOOK_NONE;
  s_raw_prev = raw;
  if (ch && log && own) {
    APP_LOG(APP_LOG_LEVEL_INFO, "look: slot=%u raw=%04x lay=%u font=%u sty=%u col=%u", (unsigned)model_current_slot(),
            (unsigned)raw, (unsigned)n.layout, (unsigned)n.font, (unsigned)n.digit_style, (unsigned)n.text_color);
  }
  return ch;
}

/* Riga 0 della strip (PNG) per la taglia caricata, dato il riempimento che parte a fill_y: l'anello
 * sta `ring` righe più su (D20). Con la taglia non caricata vale l'anello di 1 px di prima. */
static int16_t prv_strip_y(uint8_t size, int16_t fill_y) {
  const DigitStripMetrics *m = ui_digits_metrics(size);
  return (int16_t)(fill_y - (m ? (int16_t)m->ring : 1));
}

/* La strip caricata deve corrispondere alla griglia cablata (regola 1: nessun legame implicito fra
 * digit_metrics.h generato e le costanti di layout): passo di cella e altezza dentro lo schermo. */
static bool prv_strip_fits(uint8_t size) {
  const DigitStripMetrics *m = ui_digits_metrics(size);
  if (!m) {
    return false;
  }
  const bool a = (size == DIGITS_SIZE_A);
  const int16_t cell = a ? s_lay.a_cell : s_lay.b_cell;
  const int16_t top = prv_strip_y(size, a ? s_lay.a_fill_y : s_lay.b_hh_fill_y);   /* riga 0 della strip (in B: riga HH) */
  const int16_t last_top = a ? top : prv_strip_y(size, s_lay.b_mm_fill_y);          /* in B la riga MM è la più bassa */
  const int16_t bottom = (int16_t)(last_top + m->strip_h);
  const int16_t limit = a ? s_lay.info_y : s_lay.full.size.h;
  const bool rows_overlap = !a && (int16_t)(top + m->strip_h) > last_top;            /* HH sopra MM senza toccarsi */
  if ((int16_t)m->cell_w != cell || top < 0 || bottom > limit || rows_overlap) {
    APP_LOG(APP_LOG_LEVEL_ERROR, "digits: size=%u cell_w=%u h=%u vs grid cell %d top %d bottom %d > %d",
            (unsigned)size, (unsigned)m->cell_w, (unsigned)m->strip_h, (int)cell, (int)top, (int)bottom, (int)limit);
    return false;
  }
  return true;
}

static bool prv_load_checked(uint8_t size, uint8_t strip) {
  if (!ui_digits_load(size, strip)) {
    return false;
  }
  if (!prv_strip_fits(size)) {
    ui_digits_unload(size);
    return false;
  }
  return true;
}

/* Carica/scarica le strip secondo impostazioni e area non ostruita (D16, S7); no-op se già nello stato giusto
 * (ui_digits_load ritorna subito con lo stesso font).
 *   need_b = layout B (font = quello dell'aspetto effettivo se sprite, altrimenti Anton);
 *   need_a = (layout A e font sprite) oppure (layout B, B caricata e Quick View attiva): in B la A serve solo alla riga
 *            singola sotto il peek, con lo stesso font della B, e viene scaricata al did_change che chiude la Quick View
 *            (−7.932 B di heap a regime, misurato nel gate S7); se la B non è caricabile (heap) si ripiega sul layout A con sprite (revisione S7).
 * Chiamata da prv_refresh_mode (window_load, ui_time_layout_changed, did_change dell'area non ostruita e, con l'aspetto per foto,
 * ui_time_photo_changed e ui_time_look_changed quando cambiano disposizione o font): MAI da update_proc (regola 3). Ordine: prima la B,
 * poi la A, così il blocco A vive in cima all'heap sopra foto e strip B e il suo alloc/free non lascia buchi. Ogni fallimento lascia la
 * taglia scarica (prv_pick_mode ripiega: senza A sotto Quick View → MODE_A_LECO). */
static void prv_load_strips(void) {
  const int8_t strip = prv_strip_index(s_look.font);
  const bool sprite = strip >= 0;
  const bool layout_b = s_look.layout == GAL_LAYOUT_B;
  const bool obstructed = s_unob_h < s_lay.full.size.h;
  const uint8_t strip_b = sprite ? (uint8_t)strip : 0;   /* LECO in B → strip 0 (Anton) */
  bool need_a;
  uint8_t strip_a;

  if (layout_b) {
    if (!obstructed) {
      /* AF (D211): con l'aspetto per foto si passa da un layout A a «Ora grande» anche a ogni cambio foto. Senza
       * Quick View la strip A non serve più: via PRIMA di caricare la B, così non ci sono mai due strip insieme
       * (se la B non entra, il ripiego qui sotto ricarica la A). */
      ui_digits_unload(DIGITS_SIZE_A);
    }
    prv_load_checked(DIGITS_SIZE_B, strip_b);
    if (ui_digits_is_loaded(DIGITS_SIZE_B)) {
      need_a = obstructed;               /* D16: la A solo sotto Quick View, con il font della B */
      strip_a = strip_b;
    } else {
      need_a = sprite;                   /* B non caricabile (heap): ripiego sul layout A con sprite (come prima di S7) */
      strip_a = strip_b;
    }
  } else {
    ui_digits_unload(DIGITS_SIZE_B);
    need_a = sprite;
    strip_a = strip_b;
  }
  if (need_a) {
    prv_load_checked(DIGITS_SIZE_A, strip_a);
  } else {
    ui_digits_unload(DIGITS_SIZE_A);
  }
}

/* Modalità e fascia dinamica da impostazioni, strip disponibili e area non ostruita. */
static void prv_pick_mode(void) {
  const bool obstructed = s_unob_h < s_lay.full.size.h;
  uint8_t mode = MODE_A_LECO;
  if (s_look.layout == GAL_LAYOUT_B && ui_digits_is_loaded(DIGITS_SIZE_B)) {
    if (!obstructed) {
      mode = MODE_B_SPRITE;
    } else if (ui_digits_is_loaded(DIGITS_SIZE_A)) {
      mode = MODE_B_QV;
    } else {
      mode = MODE_A_LECO;               /* senza strip A la riga MM finirebbe sotto il peek: ora intera con LECO */
    }
  } else if (prv_sprite_font() && ui_digits_is_loaded(DIGITS_SIZE_A)) {
    mode = MODE_A_SPRITE;
  }
  s_lay.mode = mode;
  s_lay.band_y = 0;
  s_lay.bottom = false;
  s_lay.luma_y = 0;
  switch (mode) {
    case MODE_B_SPRITE:
      /* Al tick cambia solo la riga MM (+ "PM" in basso): fascia dalla riga MM al fondo; la riga HH
       * (e il cambio AM/PM) si ridisegnano con un redraw completo quando cambia l'ora (D11). */
      s_lay.band_y = (int16_t)(prv_strip_y(DIGITS_SIZE_B, s_lay.b_mm_fill_y) - 1);   /* 1 px di margine sopra l'anello */
      s_lay.band_h = (int16_t)(s_lay.full.size.h - s_lay.band_y);
      s_lay.luma_h = s_lay.full.size.h;                      /* colore deciso su entrambe le righe */
      break;
    case MODE_B_QV:
      s_lay.band_h = (int16_t)(prv_strip_y(DIGITS_SIZE_A, s_lay.a_fill_y) + ui_digits_height(DIGITS_SIZE_A) + 2);   /* riga singola, niente riga info */
      s_lay.luma_h = s_lay.band_h;
      break;
    default:
      /* 2 px di margine sotto la riga info (design §3.1/§3.3: 106 emery, 76 flint; 110 in ExtraLarge) */
      s_lay.band_h = s_lay.info_y + s_lay.info_h + 2;
      s_lay.luma_h = s_lay.band_h;
      /* S14 (D136): «Ora in basso» = la STESSA fascia ancorata al fondo dell'area non ostruita (emery [122,228),
       * flint [92,168); con la Quick View sale: [63,169) / [41,117)); ostruzione più alta della fascia → band_y 0 e
       * percorso compact di update_proc. Solo con layout 2: con layout B ripiegato in A il flag resta falso. */
      s_lay.bottom = (s_look.layout == GAL_LAYOUT_A_BOTTOM);
      if (s_lay.bottom) {
        const int16_t by = (int16_t)(s_unob_h - s_lay.band_h);
        s_lay.band_y = by < 0 ? 0 : by;
        s_lay.luma_y = s_lay.band_y;
      }
      break;
  }
  RND_PICK();                          /* S22: sul rotondo le fasce non partono dalla riga 0 (ui_time_rnd.h) */
}

static bool prv_mode_is_a(void) {
  return s_lay.mode == MODE_A_LECO || s_lay.mode == MODE_A_SPRITE;
}

/* S14 (D136): y effettiva di un box (y, h) del disegno di §3.1 («Ora in alto»): in «Ora in basso» il box si
 * specchia dentro la fascia [band_y, band_y + band_h) (y' = band_y + band_h − y − h; sul rotondo in più + RND_AY_TOP, perché lì la
 * fascia alta non parte dalla riga 0), altrimenti resta dov'è. Pura: nessun effetto collaterale; vale per riempimento cifre, box LECO e riga info. */
static int16_t prv_ay(int16_t y, int16_t h) {
  return s_lay.bottom ? (int16_t)(s_lay.band_y + s_lay.band_h + RND_AY_TOP - y - h) : y;
}

static GSize prv_measure(const char *text, GFont font, int16_t h) {
  if (!text || text[0] == '\0') {
    return GSizeZero;
  }
  return graphics_text_layout_get_content_size(text, font, GRect(0, 0, s_lay.full.size.w, h),
                                               GTextOverflowModeWordWrap, GTextAlignmentLeft);
}

static uint8_t prv_glyph_of(char c) {
  return (c >= '0' && c <= '9') ? (uint8_t)(c - '0') : DIGITS_GLYPH_COLON;
}

/* Passi UNIFORMI della griglia per la taglia (D3/S3: celle fisse, le cifre non si spostano al cambio di
 * minuto), adattati al font (D25, terza versione — segnalazione dell'utente 05/09: con anello da 2 px gli
 * anelli di tutti i font tranne Bebas si toccavano nelle celle 40|40|16|40|40 dimensionate per il
 * riempimento). Con ring_gap >= 0: passo cifre = max(cell, nucleo della cifra PIÙ LARGA + ring_gap),
 * passo ':' = max(colon, nucleo del ':' + ring_gap), nucleo = riempimento + 2R → fra due anelli restano
 * almeno ring_gap px. Con ring_gap < 0 la riserva: max(cell, riempimento più largo + R) — l'unica che il
 * generatore garantisce dentro lo schermo (nessun morso dell'anello sul riempimento, anelli sovrapposti al massimo di 1 px). */
static void prv_grid_steps(uint8_t size, int16_t cell, int16_t colon, int8_t ring_gap,
                           int16_t *adv_digit, int16_t *adv_colon) {
  const DigitStripMetrics *m = ui_digits_metrics(size);
  const int16_t ring = m ? (int16_t)m->ring : 0;
  int16_t max_fill = 0;
  for (uint8_t g = 0; g < 10; g++) {
    const int16_t f = ui_digits_fill_width(size, g);
    if (f > max_fill) {
      max_fill = f;
    }
  }
  const int16_t colon_fill = ui_digits_fill_width(size, DIGITS_GLYPH_COLON);
  *adv_digit = cell;
  *adv_colon = colon;
  if (max_fill > 0) {
    const int16_t need = (ring_gap >= 0) ? (int16_t)(max_fill + 2 * ring + ring_gap) : (int16_t)(max_fill + ring);
    if (need > cell) {
      *adv_digit = need;
    }
  }
  if (colon_fill > 0) {
    const int16_t need = (ring_gap >= 0) ? (int16_t)(colon_fill + 2 * ring + ring_gap) : (int16_t)(colon_fill + ring);
    if (need > colon) {
      *adv_colon = need;
    }
  }
}

/* Riga di glifi con i passi dati (cifra / due punti), a partire da x0: ritorna la larghezza totale. */
static int16_t prv_place_row(GlyphPos *row, uint8_t *n, const char *s, uint8_t count,
                             int16_t x0, int16_t adv_digit, int16_t adv_colon, int16_t gap) {
  int16_t x = x0;
  *n = 0;
  for (uint8_t i = 0; i < count && s[i] && *n < MAX_GLYPHS; i++) {
    const uint8_t g = prv_glyph_of(s[i]);
    const int16_t adv = (g == DIGITS_GLYPH_COLON) ? adv_colon : adv_digit;
    row[*n] = (GlyphPos) { .glyph = g, .x = x, .adv = adv };
    (*n)++;
    x += adv + gap;
  }
  return (int16_t)(x - x0 - (*n ? gap : 0));
}

#define FIT_MARGIN 2   /* px liberi per lato richiesti ai tentativi con spazio fra gli anelli (non alla riserva) */

/* Come prv_place_row, ma sceglie la griglia: prova 2, 1, 0 px fra gli anelli e tiene il primo per cui la
 * riga (più `extra`, p.es. gap + "PM") sta in max_w − 2·FIT_MARGIN; altrimenti la riserva (sempre
 * accettata: il generatore la verifica contro lo schermo). La griglia dipende solo da font, taglia e
 * numero di glifi della riga → costante per tutta l'ora: 24 h gap 2 per tutti i font (Francois «00:44»
 * 193 px, Anton 183), 12 h con «PM» Anton gap 0 (195), Francois/Staatliches/Barlow riserva (198). */
static int16_t prv_place_row_fit(GlyphPos *row, uint8_t *n, uint8_t size, const char *s, uint8_t count,
                                 int16_t cell, int16_t colon, int16_t gap, int16_t extra, int16_t max_w) {
  static const int8_t RING_GAPS[] = { 2, 1, 0, -1 };
  int16_t total = 0;
  for (uint8_t k = 0; k < sizeof(RING_GAPS) / sizeof(RING_GAPS[0]); k++) {
    int16_t adv_digit, adv_colon;
    prv_grid_steps(size, cell, colon, RING_GAPS[k], &adv_digit, &adv_colon);
    total = prv_place_row(row, n, s, count, 0, adv_digit, adv_colon, gap);
    if (RING_GAPS[k] < 0 || total + extra <= max_w - 2 * FIT_MARGIN) {
      break;
    }
  }
  return total;
}

static void prv_shift_row(GlyphPos *row, uint8_t n, int16_t dx) {
  for (uint8_t i = 0; i < n; i++) {
    row[i].x += dx;
  }
}

/* R10 (S9): durante la sync il layout B mostra icona + "k/n" in basso a SINISTRA della fascia MM, con il font di
 * AM/PM; misurato fuori da update_proc (regola 12). Sta 2 righe piu' in basso del "PM" (§3.2): il contatore cade
 * SOTTO la prima cifra dei minuti e con il margine del PM toccherebbe l'ombra 3D (righe 217-218 su emery); senza
 * lettere ("0-9/", S10 D32) niente discendenti: l'ultima riga di inchiostro resta dentro lo schermo. D13 resta:
 * fuori sync solo cifre. Il rettangolo comprende l'icona (SYNC_ICON_B a MARGIN_X) e il testo dopo SYNC_GAP. */
static void prv_layout_sync_b(void) {
  RND_TAKES(prv_round_layout_sync_b());
  const GSize sz = prv_measure(s_sync_buf, s_lay.ampm_font, s_lay.info_h);
  s_rc_sync_b = GRect(MARGIN_X, s_lay.full.size.h - sz.h, SYNC_ICON_B + SYNC_GAP + sz.w + 2, sz.h + 2);
}

/* Posiziona ora + AM/PM centrati orizzontalmente (blocco unico) secondo la modalità. */
static void prv_layout_time(void) {
  RND_TAKES(prv_round_layout_time());  /* S22: sul rotondo cifre centrate da sole, «PM» appeso (ui_time_rnd.h) */
  const int16_t w = s_lay.full.size.w;
  GSize as = prv_measure(s_ampm_buf, s_lay.ampm_font, s_lay.info_h);
  s_row1_n = s_row2_n = 0;

  if (s_lay.mode == MODE_A_LECO) {
    GSize ts = prv_measure(s_time_buf, s_lay.leco_font, s_lay.leco_h);
    int16_t total = ts.w + (as.w ? AMPM_GAP + as.w : 0);
    int16_t x0 = (w - total) / 2;
    if (x0 < 0) {
      x0 = 0;
    }
    /* S14 (D136): in «Ora in basso» il box del testo si specchia sulla fascia (emery 162..221, flint 118..161) e la
     * riga sotto le cifre lo segue (leco_bottom' = leco_y' + (leco_bottom − leco_y): 222 / 160) */
    const int16_t leco_y = prv_ay(s_lay.leco_y, s_lay.leco_h);
    const int16_t leco_bottom = (int16_t)(leco_y + (s_lay.leco_bottom - s_lay.leco_y));
    s_rc_time = GRect(x0, leco_y, ts.w + 2, s_lay.leco_h);
    /* AM/PM con la base sulla stessa riga del fondo delle cifre: i glifi di Gothic 14 Bold occupano
     * le righe 5..13 del box da 14 px, quindi box.y = bottom - as.h → fondo glifi = bottom - 1 */
    s_rc_ampm = GRect(x0 + ts.w + AMPM_GAP, leco_bottom - as.h, as.w + 2, as.h + 2);
    return;
  }

  if (s_lay.mode == MODE_B_SPRITE) {
    /* HH sopra MM: celle b_cell con gap, ogni riga centrata; ore a 1 cifra → cella centrata.
     * "H:MM" / "HH:MM": le ore finiscono al primo ':' (nessuna funzione di libreria: regola 5/13). */
    uint8_t hh_n = 0;
    const char *mm = s_time_buf;
    while (*mm && *mm != ':') {
      mm++;
      hh_n++;
    }
    if (*mm == ':') {
      mm++;
    }
    const int16_t hh_w = prv_place_row_fit(s_row1, &s_row1_n, DIGITS_SIZE_B, s_time_buf, hh_n, s_lay.b_cell, s_lay.b_cell, s_lay.b_gap, 0, w);
    const int16_t mm_w = prv_place_row_fit(s_row2, &s_row2_n, DIGITS_SIZE_B, mm, 2, s_lay.b_cell, s_lay.b_cell, s_lay.b_gap, 0, w);
    prv_shift_row(s_row1, s_row1_n, (int16_t)((w - hh_w) / 2));
    prv_shift_row(s_row2, s_row2_n, (int16_t)((w - mm_w) / 2));
    s_row1_y = prv_strip_y(DIGITS_SIZE_B, s_lay.b_hh_fill_y);
    s_row2_y = prv_strip_y(DIGITS_SIZE_B, s_lay.b_mm_fill_y);
    /* 12 h: "PM" in basso a destra (§3.2), base a 2 px dal bordo */
    s_rc_ampm = GRect(w - MARGIN_X - as.w, s_lay.full.size.h - 2 - as.h, as.w + 2, as.h + 2);
    if (s_sync_index) {                /* R10: cambio layout / fine Quick View a sync in corso */
      prv_layout_sync_b();
    }
    return;
  }

  /* MODE_A_SPRITE e MODE_B_QV: riga unica con la strip A; in 12 h le celle delle cifre si
   * stringono di 2 px, i due punti tengono la cella piena (§3.1); la griglia si allarga in modo
   * UNIFORME se il nucleo della cifra più larga + lo spazio fra gli anelli non ci sta (prv_place_row_fit, D25). */
  const bool ampm = s_ampm_buf[0] != '\0';
  const int16_t cell = s_lay.a_cell - (ampm ? AMPM_SHRINK : 0);
  const int16_t colon = s_lay.a_colon;
  const int16_t ampm_w = as.w ? (int16_t)(AMPM_GAP + as.w) : 0;
  const int16_t total = prv_place_row_fit(s_row1, &s_row1_n, DIGITS_SIZE_A, s_time_buf, MAX_GLYPHS, cell, colon, 0, ampm_w, w);
  const int16_t block = total + ampm_w;
  int16_t x0 = (w - block) / 2;
  if (x0 < 0) {
    x0 = 0;
  }
  prv_shift_row(s_row1, s_row1_n, x0);
  /* S14 (D136): il riempimento si specchia sul SUO box (a_fill_y, digit_h reale della strip): in «Ora in basso» il
   * riempimento finisce SEMPRE alla riga 218 su emery (digits_bottom 219) e 160 su flint (161), con ogni font (prima
   * riga: Anton 153, Barlow/Francois 158, Staatliches 154; flint 119/121/120); in MODE_B_QV bottom è falso. */
  const DigitStripMetrics *m = ui_digits_metrics(DIGITS_SIZE_A);
  const int16_t digit_h = m ? (int16_t)m->digit_h : 0;
  const int16_t fill_y = prv_ay(s_lay.a_fill_y, digit_h);
  s_row1_y = prv_strip_y(DIGITS_SIZE_A, fill_y);
  const int16_t digits_bottom = (int16_t)(fill_y + digit_h);   /* riga sotto l'ultimo pixel del riempimento */
  s_rc_ampm = GRect(x0 + total + AMPM_GAP, digits_bottom - as.h, as.w + 2, as.h + 2);
}

/* Riga info: [passi | icona BT] a sinistra, batteria al centro, data a destra.
 * Se non ci sta, la data si accorcia ("mer 26", poi "26"). */
static void prv_format_date(const struct tm *t, uint8_t level);
static struct tm s_last_tm;   /* copia dell'ultimo tick per riformattare la data */

static void prv_layout_info(void) {
  const GalSettings *st = settings_get();
  const int16_t w = s_lay.full.size.w;
  const int16_t usable = w - 2 * RND_INFO_MX;

  s_show_sync = s_sync_index > 0;                                /* S5a: icona di sync + "k/n" al posto di passi/BT */
  s_show_bt_icon = !s_show_sync && (st->info_row & GAL_INFO_BT) && !s_connected;
  s_show_left = s_show_sync || s_show_bt_icon || (st->info_row & GAL_INFO_STEPS);
  s_show_batt = (st->info_row & GAL_INFO_BATTERY) != 0;
  s_show_date = (st->info_row & GAL_INFO_DATE) != 0;

  int16_t left_w = 0;
  if (s_show_sync) {                                             /* S10 (D32): icona + 3 px + testo */
    left_w = (int16_t)(s_lay.sync_icon + SYNC_GAP + prv_measure(s_sync_buf, s_lay.info_font, s_lay.info_h).w);
  } else if (s_show_bt_icon) {
    left_w = BT_ICON_W;
  } else if (s_show_left) {
    left_w = prv_measure(s_steps_buf, s_lay.info_font, s_lay.info_h).w;
  }
  int16_t batt_w = s_show_batt ? prv_measure(s_batt_buf, s_lay.info_font, s_lay.info_h).w : 0;
  if (s_show_batt && s_batt.is_charging) {
    batt_w += BOLT_W + BOLT_GAP;
  }

  int16_t date_w = 0;
  for (uint8_t level = 0; level < 3 && s_show_date; level++) {
    prv_format_date(&s_last_tm, level);
    date_w = prv_measure(s_date_buf, s_lay.info_font, s_lay.info_h).w;
    int16_t need = left_w + batt_w + date_w;
    int16_t items = (left_w ? 1 : 0) + (batt_w ? 1 : 0) + 1;
    if (need + (items - 1) * INFO_GAP <= usable) {
      break;
    }
  }

  const int16_t y = prv_ay(s_lay.info_y, s_lay.info_h), h = s_lay.info_h;   /* S14: in «Ora in basso» in cima alla fascia (band_y + 2) */
  s_rc_left = GRect(RND_INFO_MX, y, left_w + 2, h);
  s_rc_date = GRect(w - RND_INFO_MX - date_w, y, date_w + 2, h);
  /* batteria: centrata nello spazio fra sinistra e destra */
  int16_t lo = s_show_left ? (int16_t)(RND_INFO_MX + left_w) : RND_INFO_MX;
  int16_t hi = s_show_date ? (int16_t)(w - RND_INFO_MX - date_w) : (int16_t)(w - RND_INFO_MX);
  int16_t bx = (int16_t)((lo + hi) / 2 - batt_w / 2);
  if (bx < lo + INFO_GAP && s_show_left) {
    bx = lo + INFO_GAP;
  }
  s_rc_batt = GRect(bx, y, batt_w + 2, h);
}

/* ---------------------------------------------------------------- dati */

/* S18 (D173, prende D155): mese della data in lingua AUTOMATICA. Se la lingua del locale e' it/de/fr/es/pt e il
 * language pack non traduce i mesi (sonda su dicembre: datefmt_auto_month) il mese viene dalla tabella di
 * datefmt.c; altrimenti da strftime del pack, scritto in buf. Nessuna cache: il pack puo' cambiare a watchface
 * accesa e la sonda costa una strftime in piu', solo per quelle cinque lingue e solo al livello 0 della data.
 * La usa anche il log di ui_time_lang_changed, cosi' schermo e log non possono divergere. Ritorna buf (pack) o
 * un puntatore dentro la tabella. La sonda copia *t e cambia solo mese e giorno: resta una data valida. */
static const char *prv_auto_month(const struct tm *t, char *buf, size_t cap) {
  uint8_t al = gal_lang_from_locale(i18n_get_system_locale());
#ifdef GALLERIA_DEBUG_AUTO_LANG
  al = GALLERIA_DEBUG_AUTO_LANG;       /* hook: finge la lingua del locale (l'emulatore e' en_US: strftime da' "Dec") */
#endif
  if (al != GAL_LANG_EN) {             /* inglese o locale sconosciuto: nessuna sonda, il pack come prima del S18 */
    struct tm probe = *t;
    probe.tm_mon = 11;
    probe.tm_mday = 1;
    char dec[12] = "";
    strftime(dec, sizeof(dec), "%b", &probe);
    const char *m = datefmt_auto_month(al, (uint8_t)t->tm_mon, dec);
    if (m) {
      return m;
    }
  }
  buf[0] = '\0';
  strftime(buf, cap, "%b", t);
  return buf;
}

static void prv_format_date(const struct tm *t, uint8_t level) {
  const uint8_t lang = settings_get()->lang;
  if (lang != GAL_LANG_AUTO) {
    /* S10 (D34): lingua forzata → tabelle proprie (identiche ai pack) e formato per lingua, indici clampati */
    datefmt_format(s_date_buf, sizeof(s_date_buf), lang, (uint8_t)t->tm_wday, (uint8_t)t->tm_mday,
                   (uint8_t)t->tm_mon, level);
    return;
  }
  /* auto: giorno da strftime del firmware (language pack dell'orologio: coincide con notifiche e calendario);
   * mese dal pack se lo traduce, altrimenti dalla tabella della lingua del locale (S18/D173: prv_auto_month) */
  char wd[8] = "";
  char mon[12] = "";                   /* mese del pack: "Juill." del pack francese = 7 B con NUL (S10) */
  strftime(wd, sizeof(wd), "%a", t);
  switch (level) {
    case 0:  snprintf(s_date_buf, sizeof(s_date_buf), "%s %d %s", wd, t->tm_mday,
                      prv_auto_month(t, mon, sizeof(mon))); break;
    case 1:  snprintf(s_date_buf, sizeof(s_date_buf), "%s %d", wd, t->tm_mday); break;
    default: snprintf(s_date_buf, sizeof(s_date_buf), "%d", t->tm_mday); break;
  }
}

/* S10 (D34) + S11 (D41): separatore delle migliaia dei passi. Lingua forzata → tabella di datefmt (en ',',
 * it/de/es/pt '.', fr ' '); auto → prefisso del locale di sistema con la stessa tabella per le lingue NOTE
 * (en/it/de/fr/es/pt, D39: la lista vive in una sola copia, gal_lang_from_locale) e '.' per QUALUNQUE altro
 * locale (nl, ru, …: com'era prima di S10). gal_lang_from_locale manda gli sconosciuti su EN (per la lingua della
 * pagina): qui "noto" = risultato diverso da EN oppure prefisso "en" vero, cosi' uno sconosciuto non prende la
 * virgola. Corregge il bug pregresso "fr → punto". Chiamata in init e in ui_time_lang_changed. */
static bool prv_locale_is(const char *loc, char a, char b) {
  return loc && loc[0] == a && loc[1] == b;
}

static void prv_update_thousands_sep(void) {
  const uint8_t lang = settings_get()->lang;
  if (lang != GAL_LANG_AUTO) {
    s_thousands_sep = datefmt_thousands_sep(lang);
    return;
  }
  const char *loc = i18n_get_system_locale();
  uint8_t auto_lang = gal_lang_from_locale(loc);
  bool known = auto_lang != GAL_LANG_EN || prv_locale_is(loc, 'e', 'n');
#ifdef GALLERIA_DEBUG_AUTO_LANG
  auto_lang = GALLERIA_DEBUG_AUTO_LANG;   /* S18: lo stesso hook di prv_auto_month finge il locale anche qui */
  known = true;
#endif
  s_thousands_sep = known ? datefmt_thousands_sep(auto_lang) : '.';
}

static void prv_format_battery(void) {
  snprintf(s_batt_buf, sizeof(s_batt_buf), "%u%%", (unsigned)s_batt.charge_percent);
}

static void prv_read_steps(void) {
  s_steps_ok = false;
#if defined(PBL_HEALTH)
  const time_t now = time(NULL);
  const time_t start = time_start_of_today();
  HealthServiceAccessibilityMask mask =
      health_service_metric_accessible(HealthMetricStepCount, start, now);
  if (mask & HealthServiceAccessibilityMaskAvailable) {
    HealthValue steps = health_service_sum_today(HealthMetricStepCount);
    if (steps >= 0) {
      timefmt_grouped_uint(s_steps_buf, sizeof(s_steps_buf), (uint32_t)steps, s_thousands_sep);
      s_steps_ok = true;
    }
  }
#endif
  if (!s_steps_ok) {
    snprintf(s_steps_buf, sizeof(s_steps_buf), "-");
  }
}

/* ---------------------------------------------------------------- disegno */

static void prv_draw_bt_lines(GContext *ctx, GPoint o) {
  const int16_t x0 = o.x + 1, x1 = o.x + BT_ICON_W - 2;      /* 1 .. 8 */
  const int16_t y0 = o.y + 1, y1 = o.y + BT_ICON_H - 2;      /* 1 .. 14 */
  const int16_t cx = o.x + BT_ICON_W / 2;
  graphics_draw_line(ctx, GPoint(cx, y0), GPoint(cx, y1));
  graphics_draw_line(ctx, GPoint(cx, y0), GPoint(x1, y0 + 3));
  graphics_draw_line(ctx, GPoint(x1, y0 + 3), GPoint(x0, y1 - 3));
  graphics_draw_line(ctx, GPoint(x0, y0 + 3), GPoint(x1, y1 - 3));
  graphics_draw_line(ctx, GPoint(x1, y1 - 3), GPoint(cx, y1));
  graphics_draw_line(ctx, GPoint(x0, y1), GPoint(x1, y0));
}

static void prv_draw_bt_icon(GContext *ctx, GPoint o) {
  /* Runa Bluetooth + barra diagonale (disconnesso), TUTTA dentro il box BT_ICON_W×BT_ICON_H:
   * tratto 3 (solo valori dispari sono supportati: pebble.h) → raggio 1, quindi ogni estremo
   * sta a 1 px dal bordo del box. Con l'alone le stesse linee vengono prima tracciate con
   * tratto 5 (raggio 2) nel colore opposto: sbordano di 1 px dal box, che il chiamante riserva.
   * Il tutto deve stare in [band_y, band_y + band_h) (repaint mirato, D11; S14: band_y 0 salvo A in basso e, sul rotondo, ogni A). */
  if (s_halo) {
    graphics_context_set_stroke_color(ctx, s_bg);
    graphics_context_set_stroke_width(ctx, 5);
    prv_draw_bt_lines(ctx, o);
  }
  graphics_context_set_stroke_color(ctx, s_fg);
  graphics_context_set_stroke_width(ctx, 3);
  prv_draw_bt_lines(ctx, o);
  graphics_context_set_stroke_width(ctx, 1);
}

/* S10 (D32): icona di sincronizzazione = freccia circolare nel box size×size con origine o: arco in senso
 * orario da SYNC_ARC_START gradi (0 = ore 12) fino alla base della punta, poi punta TRIANGOLARE PIENA con il
 * vertice a SYNC_ARC_END e la base `head` px dentro e fuori il raggio, `back` gradi indietro lungo l'arco
 * (back = 480/size: 40° a 12 px, 30° a 16, 24° a 20 → punta lunga ≈ 4 px in tutte le taglie). La punta sta
 * vicino alla diagonale alto-sinistra del box, dove c'è più spazio: sporge di ≤ 1,3 px a sinistra (dentro
 * MARGIN_X) e ≤ 1 px in alto, come l'alone dell'icona BT. Solo primitive dell'SDK e aritmetica intera
 * (gpoint_from_polar = sin/cos_lookup); il GPath è STATICO (niente gpath_create) e i suoi 3 vertici vengono
 * ricalcolati a ogni disegno: nessuna allocazione, niente float. Tratti: arco 2 px su emery, 1 con `thin`
 * (flint). Alone (s_halo): arco con tratto +2 e contorno del triangolo (3 px → 1 px attorno) nel colore opposto, prima del disegno nel colore del testo, come prv_draw_bt_icon e il fulmine della batteria. */
#define SYNC_ARC_START  40
#define SYNC_ARC_END    335

static GPoint s_sync_tri[3];                                        /* vertice, base dentro, base fuori */
static GPath  s_sync_head = { .num_points = 3, .points = s_sync_tri };

static void prv_draw_sync_icon(GContext *ctx, GPoint o, int16_t size, bool thin) {
  const GRect box = GRect(o.x, o.y, size, size);
  const int16_t head = (size >= 20) ? 3 : 2;                        /* semi-apertura radiale della punta */
  const int32_t back = (size > 0) ? 480 / size : 30;                /* gradi indietro per la base della punta */
  const int32_t a_start = DEG_TO_TRIGANGLE(SYNC_ARC_START);
  const int32_t a_tip = DEG_TO_TRIGANGLE(SYNC_ARC_END);
  const int32_t a_base = DEG_TO_TRIGANGLE(SYNC_ARC_END - back);
  s_sync_tri[0] = gpoint_from_polar(box, GOvalScaleModeFitCircle, a_tip);
  s_sync_tri[1] = gpoint_from_polar(grect_inset(box, GEdgeInsets(head)), GOvalScaleModeFitCircle, a_base);
  s_sync_tri[2] = gpoint_from_polar(grect_inset(box, GEdgeInsets(-head)), GOvalScaleModeFitCircle, a_base);
  const uint8_t arc_w = thin ? 1 : 2;
  if (s_halo) {
    graphics_context_set_stroke_color(ctx, s_bg);
    graphics_context_set_stroke_width(ctx, (uint8_t)(arc_w + 2));
    graphics_draw_arc(ctx, box, GOvalScaleModeFitCircle, a_start, a_base);
    graphics_context_set_stroke_width(ctx, 3);
    gpath_draw_outline(ctx, &s_sync_head);
  }
  graphics_context_set_stroke_color(ctx, s_fg);
  graphics_context_set_stroke_width(ctx, arc_w);
  graphics_draw_arc(ctx, box, GOvalScaleModeFitCircle, a_start, a_base);
  graphics_context_set_fill_color(ctx, s_fg);
  gpath_draw_filled(ctx, &s_sync_head);
  graphics_context_set_stroke_width(ctx, 1);
}

/* Testo di sistema nel colore corrente; con l'alone prima n copie sfalsate di 1 px nel colore
 * opposto (4 "a croce" per i font piccoli, 8 per LECO). */
static void prv_draw_text(GContext *ctx, const char *text, GFont font, GRect box, bool big) {
  if (s_halo) {
    const int n = big ? 8 : 4;
    graphics_context_set_text_color(ctx, s_bg);
    for (int i = 0; i < n; i++) {
      GRect o = box;
      o.origin.x += HALO_OFFS[i][0];
      o.origin.y += HALO_OFFS[i][1];
      graphics_draw_text(ctx, text, font, o, GTextOverflowModeTrailingEllipsis, GTextAlignmentLeft, NULL);
    }
  }
  graphics_context_set_text_color(ctx, s_fg);
  graphics_draw_text(ctx, text, font, box, GTextOverflowModeTrailingEllipsis, GTextAlignmentLeft, NULL);
}

/* Colore e alone effettivi da impostazioni + risultato di luma (chiamata fuori dal tick);
 * aggiorna anche le palette delle strip caricate secondo lo stile delle cifre (D21). */
static void prv_apply_text_style(void) {
  const GalSettings *st = settings_get();       /* solo per il Bordo di contrasto, che resta generale (AF, D205) */
  bool light;                                   /* testo chiaro (alone scuro) o viceversa */
  switch (s_look.text_color) {
    case GAL_TEXT_WHITE:  s_fg = GColorWhite; light = true;  break;
    case GAL_TEXT_BLACK:  s_fg = GColorBlack; light = false; break;
    case GAL_TEXT_YELLOW: s_fg = PBL_IF_COLOR_ELSE(GColorPastelYellow, GColorWhite); light = true;  break; /* 19:1 su nero (display.md §4.3) */
    case GAL_TEXT_OXFORD: s_fg = PBL_IF_COLOR_ELSE(GColorOxfordBlue, GColorBlack);   light = false; break; /* 16,6:1 su bianco */
    default:              light = s_luma.white; s_fg = light ? GColorWhite : GColorBlack; break;
  }
  s_bg = light ? GColorBlack : GColorWhite;
  switch (st->outline) {
    case GAL_OUTLINE_ALWAYS: s_halo = true;  break;
    case GAL_OUTLINE_NEVER:  s_halo = false; break;
    default:
      /* auto: % di pixel della fascia in conflitto con il colore EFFETTIVO (luma.h: bianco → Y > 77,
       * nero → Y < 25) ≥ 15 % (S14/D140: era >, stessa regola di luma.c); su flint sempre (design §3.3);
       * senza bitmap (luma non valida) mai. */
#if defined(PBL_COLOR)
      s_halo = s_luma.valid && (light ? s_luma.bad_white : s_luma.bad_black) >= LUMA_HALO_PCT;
#else
      s_halo = s_luma.valid;
#endif
      break;
  }
  /* Stile delle cifre sprite (S8-stile, D21): la stessa strip rende pieno / trasparente / 3D cambiando
   * tre voci di palette. Pieno: riempimento = testo, anello = alone (se acceso), ombra spenta.
   * Trasparente: riempimento GColorClear (la foto si vede dentro), anello = colore del testo, sempre.
   * 3D: in più l'ombra nel colore opposto. Il testo di sistema (LECO, riga info, AM/PM) non cambia. */
  const uint8_t style = s_look.digit_style;
  const bool transparent = gal_style_transparent(style);
  const GColor fill   = transparent ? GColorClear : s_fg;
  const GColor ring   = transparent ? s_fg : (s_halo ? s_bg : GColorClear);
  const GColor shadow = gal_style_shadow(style) ? s_bg : GColorClear;
  ui_digits_set_palette(DIGITS_SIZE_A, fill, ring, shadow);
  ui_digits_set_palette(DIGITS_SIZE_B, fill, ring, shadow);
}

static void prv_draw_row(GContext *ctx, uint8_t size, const GlyphPos *row, uint8_t n, int16_t y) {
  for (uint8_t i = 0; i < n; i++) {
    ui_digits_draw(ctx, size, row[i].glyph, row[i].x, y, row[i].adv);
  }
}

static void prv_update_proc(Layer *layer, GContext *ctx) {
  const GRect full = layer_get_bounds(layer);
  const GRect ub = layer_get_unobstructed_bounds(layer);
  const bool mode_a = prv_mode_is_a();
  const bool compact = mode_a && ub.size.h < RND_AY_TOP + s_lay.band_h;   /* ostruzione più alta della fascia A: solo ora */
#ifdef GALLERIA_DEBUG_TIMING
  time_t t0s = 0;
  uint16_t t0ms = 0;
  time_ms(&t0s, &t0ms);
  const bool full_draw = s_full_redraw || compact;   /* letto PRIMA di azzerare s_full_redraw */
#endif

  graphics_context_set_antialiased(ctx, false);
  if (s_full_redraw || compact) {
    ui_photo_draw_full(ctx, full);                 /* foto intera (nero se non caricata) */
    s_full_redraw = false;
#ifdef GALLERIA_DEBUG_PERSIST
    /* Marker disegnato SOLO nel redraw completo: se sopravvive al tick, il framebuffer
     * fuori dalla fascia persiste (prerequisito del repaint mirato, verificato in S1). */
    graphics_context_set_fill_color(ctx, PBL_IF_COLOR_ELSE(GColorLightGray, GColorWhite));
    graphics_fill_rect(ctx, GRect(4, full.size.h - 12, 40, 8), 0, GCornerNone);
#endif
  } else {
    ui_photo_draw_band(ctx, GRect(0, s_lay.band_y, full.size.w, s_lay.band_h));   /* solo la fascia dinamica */
  }

  int16_t dy = 0;
  if (compact) {
    /* S14: y EFFETTIVA del box (prv_ay: specchiata in «Ora in basso», = s_rc_time.origin.y / s_row1_y di
     * prv_layout_time) → dy centra il box nell'area non ostruita; ui_digits_metrics è una lettura, nessuna allocazione */
    const DigitStripMetrics *m = ui_digits_metrics(DIGITS_SIZE_A);
    const int16_t h = (s_lay.mode == MODE_A_LECO) ? s_lay.leco_h : ui_digits_height(DIGITS_SIZE_A);
    const int16_t y = (s_lay.mode == MODE_A_LECO)
        ? prv_ay(s_lay.leco_y, s_lay.leco_h)
        : prv_strip_y(DIGITS_SIZE_A, prv_ay(s_lay.a_fill_y, m ? (int16_t)m->digit_h : 0));
    dy = RND_COMPACT_DY((int16_t)((ub.size.h - h) / 2 - y));
  }
  GRect rc_ampm = s_rc_ampm;
  rc_ampm.origin.y += dy;

  switch (s_lay.mode) {
    case MODE_A_LECO: {
      GRect rc_time = s_rc_time;
      rc_time.origin.y += dy;
      prv_draw_text(ctx, s_time_buf, s_lay.leco_font, rc_time, true);
      break;
    }
    case MODE_B_SPRITE:
      prv_draw_row(ctx, DIGITS_SIZE_B, s_row1, s_row1_n, s_row1_y);
      prv_draw_row(ctx, DIGITS_SIZE_B, s_row2, s_row2_n, s_row2_y);
      if (s_sync_index) {              /* R10: icona + contatore della sync dentro la fascia dinamica (y >= band_y) */
        GRect rc = s_rc_sync_b;
        prv_draw_sync_icon(ctx, GPoint(rc.origin.x, (int16_t)(rc.origin.y + (rc.size.h - 2 - SYNC_ICON_B) / 2))   /* 14 px: righe 214..227, l'ultima e' la 227 (revisione S10) */,
                           SYNC_ICON_B, SYNC_THIN);
        rc.origin.x += SYNC_ICON_B + SYNC_GAP;
        rc.size.w -= SYNC_ICON_B + SYNC_GAP;
        prv_draw_text(ctx, s_sync_buf, s_lay.ampm_font, rc, false);
      }
      break;
    default:   /* MODE_A_SPRITE, MODE_B_QV */
      prv_draw_row(ctx, DIGITS_SIZE_A, s_row1, s_row1_n, (int16_t)(s_row1_y + dy));
      break;
  }
  if (s_ampm_buf[0]) {
    prv_draw_text(ctx, s_ampm_buf, s_lay.ampm_font, rc_ampm, false);
  }

#ifdef GALLERIA_DEBUG_TIMING
  int32_t info_ms = -1;                          /* S8: costo del solo blocco riga info (-1 = non disegnato) */
  time_t ti_s = 0;
  uint16_t ti_ms = 0;
#endif
  if (mode_a && !compact) {
#ifdef GALLERIA_DEBUG_TIMING
    time_ms(&ti_s, &ti_ms);
#endif
    if (s_show_sync) {                           /* S10 (D32): icona a MARGIN_X, poi "k/n" dopo SYNC_GAP */
      const int16_t size = s_lay.sync_icon;
      const int16_t extra = s_halo ? 1 : 0;      /* l'alone/la punta sbordano di 1 px dal box (come BT) */
      const int16_t band_end = (int16_t)(s_lay.band_y + s_lay.band_h);   /* S14: fondo della fascia EFFETTIVA (band_y 0 in A in alto; 47 sul rotondo) */
      int16_t oy = s_rc_left.origin.y + (s_lay.info_h - size) / 2;
      if (oy + size + extra > band_end) {
        oy = (int16_t)(band_end - size - extra); /* guardia: mai fuori dalla fascia dinamica */
      }
      prv_draw_sync_icon(ctx, GPoint(s_rc_left.origin.x, oy), size, SYNC_THIN);
      GRect rc = s_rc_left;
      rc.origin.x += size + SYNC_GAP;
      rc.size.w -= size + SYNC_GAP;
      prv_draw_text(ctx, s_sync_buf, s_lay.info_font, rc, false);
    } else if (s_show_bt_icon) {
      const int16_t extra = s_halo ? 1 : 0;      /* l'alone sborda di 1 px dal box dell'icona */
      const int16_t band_end = (int16_t)(s_lay.band_y + s_lay.band_h);   /* S14: come per l'icona di sync */
      int16_t oy = s_rc_left.origin.y + (s_lay.info_h - BT_ICON_H) / 2;
      if (oy + BT_ICON_H + extra > band_end) {
        oy = (int16_t)(band_end - BT_ICON_H - extra);   /* guardia: mai fuori dalla fascia dinamica */
      }
      prv_draw_bt_icon(ctx, GPoint(s_rc_left.origin.x, oy));
    } else if (s_show_left) {
      prv_draw_text(ctx, s_steps_buf, s_lay.info_font, s_rc_left, false);
    }
    if (s_show_batt) {
      GRect rc = s_rc_batt;
      if (s_batt.is_charging && s_bolt_path) {
        gpath_move_to(s_bolt_path, GPoint(rc.origin.x, rc.origin.y + (s_lay.info_h - BOLT_H) / 2));
        if (s_halo) {                              /* contorno 1 px nel colore opposto */
          graphics_context_set_stroke_color(ctx, s_bg);
          graphics_context_set_stroke_width(ctx, 3);
          gpath_draw_outline(ctx, s_bolt_path);
          graphics_context_set_stroke_width(ctx, 1);
        }
        graphics_context_set_fill_color(ctx, s_fg);
        gpath_draw_filled(ctx, s_bolt_path);
        rc.origin.x += BOLT_W + BOLT_GAP;
        rc.size.w -= BOLT_W + BOLT_GAP;
      }
      prv_draw_text(ctx, s_batt_buf, s_lay.info_font, rc, false);
    }
    if (s_show_date) {
      prv_draw_text(ctx, s_date_buf, s_lay.info_font, s_rc_date, false);
    }
#ifdef GALLERIA_DEBUG_TIMING
    info_ms = prv_elapsed_ms(ti_s, ti_ms);
#endif
  }
  RND_AFTER_DRAW(ctx);                           /* S22: solo nelle build di prova del rotondo (ui_time_rnd.h) */

  if (!s_first_render_logged) {
    s_first_render_logged = true;
    APP_LOG(APP_LOG_LEVEL_INFO, "heap after first render: used=%u free=%u",
            (unsigned)heap_bytes_used(), (unsigned)heap_bytes_free());
  }
#ifdef GALLERIA_DEBUG_TIMING
  APP_LOG(APP_LOG_LEVEL_INFO, "draw: mode=%u full=%d %d ms info %d", (unsigned)s_lay.mode, (int)full_draw,
          (int)prv_elapsed_ms(t0s, t0ms), (int)info_ms);
#endif
}

/* ---------------------------------------------------------------- luma / stile */

/* Luma sulla fascia dinamica EFFETTIVA (D7; S14/D136: [luma_y, luma_y + luma_h), luma_y = band_y in «Ora in basso» e, sul rotondo, in ogni A; 0 altrove),
 * ritagliata all'altezza della foto (precondizione di luma.h; luma_y ≤ sz.h per costruzione). Senza foto in RAM (alloc fallita) lo
 * sfondo è nero: vale come una fascia tutta nera, così i colori manuali scuri ricevono l'alone bianco. Rotondo: solo pixel visibili. */
static void prv_compute_luma(void) {
  uint16_t stride = 0;
  const uint8_t *data = ui_photo_data(&stride);
  const GSize sz = ui_photo_size();
  const int16_t y0 = s_lay.luma_y;
  int16_t h = s_lay.luma_h;
  if (h > sz.h - y0) {
    h = (int16_t)(sz.h - y0);          /* mai negativa nel ramo sotto: con y0 ≥ sz.h resta ≤ 0 → fascia "tutta nera" */
  }
  if (data && h > 0 && sz.w > 0) {
    const LumaRect band = { 0, y0, sz.w, h };
#if defined(PBL_ROUND)
    luma_compute_raw6r(data, band, &s_luma);
#elif defined(PBL_COLOR)
    luma_compute_8bit(data, stride, band, &s_luma);
#else
    luma_compute_1bit(data, stride, band, &s_luma);
#endif
  } else {
    s_luma = (LumaResult) {
      .valid = true, .white = true, .halo = PBL_IF_BW_ELSE(true, false),
      .bad_pct = 0, .bad_white = 0, .bad_black = 100, .mean = 0,
    };
  }
}

/* Una riga per decisione di colore (produzione): m=modalità b=fascia y+h h=luma_h ph=foto caricata
 * w=testo bianco bad=% in conflitto (bianco/nero) mean=luma media fg=argb halo=alone. */
static void prv_log_style(const char *why) {
  APP_LOG(APP_LOG_LEVEL_INFO, "luma(%s): m=%u b=%d+%d h=%d ph=%d w=%d bad=%u(%u/%u) mean=%u fg=%02x halo=%d",
          why, (unsigned)s_lay.mode, (int)s_lay.band_y, (int)s_lay.band_h, (int)s_lay.luma_h,
          (int)ui_photo_is_loaded(), (int)s_luma.white, (unsigned)s_luma.bad_pct,
          (unsigned)s_luma.bad_white, (unsigned)s_luma.bad_black, (unsigned)s_luma.mean,
          (unsigned)s_fg.argb, (int)s_halo);
}

/* Allinea le strip (D16), ricalcola modalità e fascia; se la fascia cambia aggiorna sub-bitmap e
 * posizioni. Ritorna true se la fascia è cambiata. Unico punto (oltre a ui_time_init) che alloca
 * le strip: mai chiamato da update_proc. S14 (D136): le posizioni si rifanno anche quando cambia SOLO la
 * fascia (in «Ora in basso» la Quick View la sposta senza cambiare modalità: le y assolute vanno ricalcolate
 * prima del redraw). AF (CUI-1): la palette si rimette SEMPRE, perché prv_load_strips può ricreare una
 * strip senza che cambino modalità o fascia («Ora grande» ripiegata sulla A perché la B non si carica:
 * alla chiusura della Quick View la A viene scaricata e ricaricata, con la palette del PNG). */
static bool prv_refresh_mode(void) {
  const int16_t old_band_y = s_lay.band_y, old_band_h = s_lay.band_h;
  const uint8_t old_mode = s_lay.mode;
  prv_load_strips();                   /* prima di scegliere la modalità: la A in B esiste solo sotto Quick View */
  prv_pick_mode();
  const bool band_changed = (s_lay.band_y != old_band_y) || (s_lay.band_h != old_band_h);
  const bool mode_changed = s_lay.mode != old_mode;
  if (band_changed) {
    ui_photo_set_band(s_lay.band_y, s_lay.band_h);
  }
  prv_apply_text_style();              /* una strip appena caricata ha ancora la palette del PNG */
  if (mode_changed || band_changed) {
    prv_layout_time();
    if (prv_mode_is_a()) {             /* la riga info torna visibile o si sposta: dati e posizioni aggiornati */
      prv_read_steps();
      prv_layout_info();
    }
  }
  return band_changed;
}

/* ---------------------------------------------------------------- API */

void ui_time_init(Window *window) {
  s_root = window_get_root_layer(window);
  prv_compute_layout(s_root);
  RND_LAYOUT();                        /* S22: le righe del layout sullo schermo rotondo (ui_time_rnd.h) */
  s_unob_h = layer_get_unobstructed_bounds(s_root).size.h;

  const char *loc = i18n_get_system_locale();
  ui_time_lang_changed();              /* S10: separatore + riga corta `ui_time: lang= sep= mon=` (con s_layer NULL fa solo questo) */

  s_batt = battery_state_service_peek();
  prv_format_battery();
  s_connected = connection_service_peek_pebble_app_connection();
#ifdef GALLERIA_DEBUG_BT_OFF
  s_connected = false;   /* l'emulatore non consegna l'evento di disconnessione: hook di test */
#endif

  prv_sync_look(false);              /* AF: la foto è già scelta (model_init): si carica subito la strip del SUO aspetto */
  prv_load_strips();                 /* strip sprite in heap (window_load; poi solo prv_refresh_mode) */
  prv_pick_mode();
  /* Una riga all'init: cs=content size, loc=locale, unob=altezza non ostruita, lay/font/sty=aspetto effettivo (AF). Formato di 80 caratteri: il firmware
   * tronca il CORPO di APP_LOG a 87 (197 righe mozze nei log reali, revisione S10); la lingua sta nella riga corta `ui_time: lang= sep= mon=` di ui_time_lang_changed(). */
  APP_LOG(APP_LOG_LEVEL_INFO, "ui_time: cs=%d bt=%d loc=%s %dx%d unob=%d lay=%u font=%u sty=%u mode=%u band=%d",
          (int)s_lay.content_size, (int)s_connected, loc ? loc : "?",
          (int)s_lay.full.size.w, (int)s_lay.full.size.h, (int)s_unob_h,
          (unsigned)s_look.layout, (unsigned)s_look.font, (unsigned)s_look.digit_style,
          (unsigned)s_lay.mode, (int)s_lay.band_h);

  s_bolt_path = gpath_create(&s_bolt_info);
  s_layer = layer_create(s_lay.full);
  if (s_layer) {
    layer_set_update_proc(s_layer, prv_update_proc);
    layer_add_child(s_root, s_layer);
  }

  /* Fascia dinamica della foto (sub-bitmap, fuori da update_proc) e colore automatico del testo
   * sulla foto già caricata in init(). */
  ui_photo_set_band(s_lay.band_y, s_lay.band_h);
  luma_reset(&s_luma);
  s_fg = GColorWhite;
  s_bg = GColorBlack;
  s_halo = false;
  ui_time_photo_changed();
  s_full_redraw = true;
}

void ui_time_deinit(void) {
  ui_digits_unload_all();
  ui_photo_set_band(0, 0);           /* creata da ui_time_init: distrutta qui (simmetria) */
  if (s_layer) {
    layer_destroy(s_layer);
    s_layer = NULL;
  }
  if (s_bolt_path) {
    gpath_destroy(s_bolt_path);
    s_bolt_path = NULL;
  }
  s_root = NULL;
}

void ui_time_tick(const struct tm *t) {
  if (!s_layer || !t) {
    return;
  }
#ifdef GALLERIA_DEBUG_TIMING
  time_t t0s = 0;
  uint16_t t0ms = 0;
  time_ms(&t0s, &t0ms);              /* passi Health + layout + misure di testo (il render e' in "draw:") */
#endif
  s_last_tm = *t;
  const bool is24h = settings_is_24h();
  const bool lz = settings_leading_zero(is24h);
  timefmt_hhmm(s_time_buf, sizeof(s_time_buf), t->tm_hour, t->tm_min, is24h, lz);
  snprintf(s_ampm_buf, sizeof(s_ampm_buf), "%s", is24h ? "" : timefmt_ampm(t->tm_hour));

  /* In B la riga HH sta fuori dalla fascia dinamica: redraw completo quando cambiano le ore
   * (anche per salti di orario/DST, non solo al minuto 0). */
  if (s_lay.mode == MODE_B_SPRITE
      && (s_time_buf[0] != s_prev_hh[0] || s_time_buf[1] != s_prev_hh[1])) {
    s_full_redraw = true;
  }
  s_prev_hh[0] = s_time_buf[0];
  s_prev_hh[1] = s_time_buf[1];

  prv_layout_time();
  if (prv_mode_is_a()) {               /* la riga info esiste solo nel layout A (regola 12) */
    prv_read_steps();
    prv_layout_info();
  }
  layer_mark_dirty(s_layer);
#ifdef GALLERIA_DEBUG_TIMING
  APP_LOG(APP_LOG_LEVEL_INFO, "tick: %d ms", (int)prv_elapsed_ms(t0s, t0ms));
#endif
}

void ui_time_set_battery(BatteryChargeState state) {
  /* S18 (D175, prende D157): l'evento arriva anche a ogni minuto con valori identici (fw 4.47.2, 4.44.3). A video
   * ci sono solo la percentuale e il fulmine della carica (is_plugged no): se non cambiano, niente formato,
   * layout né ridisegno. s_batt e il suo testo sono gia' validi: li prepara ui_time_init, che gira prima
   * dell'iscrizione al servizio (main.c). */
  const bool same = state.charge_percent == s_batt.charge_percent && state.is_charging == s_batt.is_charging;
  s_batt = state;
  if (same) {
    return;
  }
  prv_format_battery();
  if (s_layer && prv_mode_is_a()) {    /* in B la riga info non c'è: nessun ridisegno */
    prv_layout_info();
    layer_mark_dirty(s_layer);
  }
}

void ui_time_set_connected(bool connected) {
  if (connected == s_connected) {
    return;
  }
  s_connected = connected;
  APP_LOG(APP_LOG_LEVEL_INFO, "bt: connected=%d", (int)connected);   /* evento raro: una riga per cambio (S8: BT reale) */
  if (s_layer && prv_mode_is_a()) {
    prv_layout_info();
    layer_mark_dirty(s_layer);
  }
}

void ui_time_request_full_redraw(void) {
  s_full_redraw = true;
  if (s_layer) {
    layer_mark_dirty(s_layer);
  }
}

/* Colore deciso A FREDDO sulla fascia in vigore (come photo_prep --stats e come l'anteprima della pagina), palette
 * (una strip appena caricata ha ancora quella del PNG) e un solo ridisegno completo. */
static void prv_cold_style(const char *why) {
  luma_reset(&s_luma);
  prv_compute_luma();
  prv_apply_text_style();
  prv_log_style(why);
  ui_time_request_full_redraw();
}

/* AF (D211): rifà strip, modalità, fascia e posizioni se disposizione o font effettivi sono cambiati. La scossa non
 * è seguita da un tick: le posizioni si rifanno qui, con l'ora già in s_time_buf. Mai da update_proc. */
static void prv_look_geometry(uint8_t ch) {
  if (ch & LOOK_CH_GEOM) {
    prv_refresh_mode();
    prv_layout_time();
  }
}

void ui_time_photo_changed(void) {
  /* AF (D211): la foto nuova può avere un aspetto suo. Ordine obbligato: aspetto effettivo → strip, modalità e
   * fascia → posizioni → luma a freddo sulla fascia NUOVA → palette → un solo ridisegno. Con lo stesso font e la
   * stessa disposizione non si tocca niente, come prima. */
  if (s_layer) {
    prv_look_geometry(prv_sync_look(true));
  }
  prv_cold_style("photo");               /* foto nuova: decisione a freddo */
}

void ui_time_band_changed(void) {
  prv_compute_luma();                  /* stessa foto, fascia diversa: isteresi attiva (D7) */
  prv_apply_text_style();
  prv_log_style("band");
  ui_time_request_full_redraw();
}

void ui_time_style_changed(void) {
  prv_sync_look(true);                 /* AF: stile e colore sono quelli effettivi della foto a video */
  prv_apply_text_style();              /* solo impostazioni: nessun ricalcolo di luma */
  prv_log_style("style");
  ui_time_request_full_redraw();
}

void ui_time_unobstructed_changed(void) {
  if (!s_root || !s_layer) {
    return;
  }
  s_unob_h = layer_get_unobstructed_bounds(s_root).size.h;
  if (prv_refresh_mode()) {            /* in B carica la A all'inizio della Quick View e la scarica alla fine (D16) */
    ui_time_band_changed();            /* layout B ↔ riga singola: fascia e colore ricalcolati */
  } else {
    ui_time_request_full_redraw();
  }
  LOGH("qv");                          /* gate S7: 20 cicli on/off → gli "off" identici (nessuna perdita) */
}

void ui_time_layout_changed(void) {
  if (!s_layer) {
    return;
  }
  prv_sync_look(true);                 /* AF: disposizione e font sono quelli effettivi della foto a video */
  prv_refresh_mode();                  /* ricarica le strip (D16) e rifà modalità e fascia */
  prv_layout_time();
  ui_time_band_changed();
}

void ui_time_look_changed(void) {
  if (!s_layer) {
    return;
  }
  const uint8_t ch = prv_sync_look(true);   /* stessa foto: che cosa è cambiato davvero nel suo aspetto */
  if (ch & LOOK_CH_GEOM) {
    /* Fascia nuova per una scelta dell'utente su QUESTA foto: colore a freddo, cioè quello che mostra l'anteprima
     * della pagina e che la foto avrà al prossimo giro (l'isteresi resta per Quick View e impostazioni generali). */
    prv_look_geometry(ch);
    prv_cold_style("look");
  } else if (ch) {
    ui_time_style_changed();           /* solo palette e colori: la luma della fascia è ancora valida */
  }
}

void ui_time_lang_changed(void) {
  prv_update_thousands_sep();
  /* S18 (D173): mon = da dove viene il mese della data: f lingua forzata (datefmt_format), t automatica con la
   * tabella (il pack non traduce i mesi), p automatica con il pack. Stesso helper della data. */
  char mon_src = 'f';
  if (settings_get()->lang == GAL_LANG_AUTO) {
    char mon[12];
    time_t now = time(NULL);
    const struct tm *lt = localtime(&now);
    mon_src = (lt && prv_auto_month(lt, mon, sizeof(mon)) != mon) ? 't' : 'p';
  }
  APP_LOG(APP_LOG_LEVEL_INFO, "ui_time: lang=%u sep=%d mon=%c", (unsigned)settings_get()->lang,
          (int)s_thousands_sep, mon_src);
  if (!s_layer) {
    return;
  }
  if (prv_mode_is_a()) {               /* la riga info (passi con separatore, data) esiste solo nel layout A */
    prv_read_steps();                  /* i passi vanno riformattati con il separatore nuovo (evento raro) */
    prv_layout_info();                 /* riformatta la data (prv_format_date) e riposiziona le celle */
    layer_mark_dirty(s_layer);
  }
}

void ui_time_set_sync_progress(uint8_t index, uint8_t count) {
  if (index == s_sync_index && count == s_sync_count) {
    return;
  }
  s_sync_index = index;
  s_sync_count = count;
  if (index) {                          /* S10 (D32): niente parole, l'icona dice "sync" */
    if (count) {
      snprintf(s_sync_buf, sizeof(s_sync_buf), "%u/%u", (unsigned)index, (unsigned)count);
    } else {
      snprintf(s_sync_buf, sizeof(s_sync_buf), "%u", (unsigned)index);
    }
  }
  if (!s_layer) {
    return;
  }
  if (prv_mode_is_a()) {
    prv_layout_info();
    layer_mark_dirty(s_layer);
  } else if (s_lay.mode == MODE_B_SPRITE) {   /* R10: contatore nella fascia MM; index 0 → la fascia lo cancella */
    if (index) {
      prv_layout_sync_b();
    }
    layer_mark_dirty(s_layer);
  }
}
