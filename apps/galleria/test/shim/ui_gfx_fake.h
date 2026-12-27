/* ui_gfx_fake.h — il «disegno» finto per test/test_ui_time.c (S22, catena T): ui_time.c, ui_time_rnd.h e ui_digits.c veri chiamano
 * l'SDK, e qui ogni chiamata diventa una voce con il rettangolo d'inchiostro, il gruppo a cui appartiene e il margine dal bordo.
 *
 * Quanto e' esatto l'inchiostro:
 *   - cifre delle strip: i pixel veri dei PNG, riga per riga, secondo gli indici di palette visibili;
 *   - testi di sistema: il rettangolo d'inchiostro di ogni carattere (sysfont_metrics.h). Contiene i pixel veri, quindi se il
 *     rettangolo sta nel cerchio ci sta anche il testo;
 *   - icone: il rettangolo che contiene il tratto o il poligono, con lo spessore; per l'arco della sync il disco. Idem. */
#ifndef GALLERIA_TEST_UI_GFX_FAKE_H
#define GALLERIA_TEST_UI_GFX_FAKE_H

#include <pebble.h>
#include "settings.h"

#if defined(PBL_ROUND)
#define SCREEN_W 260
#define SCREEN_H 260
#elif defined(PBL_COLOR)
#define SCREEN_W 200
#define SCREEN_H 228
#else
#define SCREEN_W 144
#define SCREEN_H 168
#endif

/* Il mondo che la watchface vede: impostazioni, sensori, area libera, foto. Il test lo cambia e poi chiama ui_time_*. */
typedef struct {
  GalSettings set;
  uint16_t look;                        /* model_current_look(): parola di look.h della foto a video */
  int16_t unob_h;                       /* altezza dell'area non coperta */
  PreferredContentSize cs;
  int32_t steps;                        /* < 0 = dati di salute non accessibili */
  BatteryChargeState batt;
  bool connected;
  const char *locale;
  const uint8_t *photo;                 /* ui_photo_data; NULL = nessuna foto (sfondo nero) */
  uint16_t photo_stride;
  uint8_t deny_size;                    /* bit 0 / bit 1: la strip A / B non si carica (memoria finita) */
} UiWorld;
extern UiWorld g_world;

/* Gruppi d'inchiostro che non si devono toccare. */
enum { INK_ROW1, INK_ROW2, INK_AMPM, INK_LEFT, INK_BATT, INK_DATE, INK_SYNC_B, INK_GROUPS, INK_UNKNOWN = INK_GROUPS };
extern const char *const INK_NAME[INK_GROUPS + 1];
enum { OP_DIGIT, OP_TEXT, OP_ICON };

typedef struct {
  uint8_t kind, group;
  int8_t strip, glyph, size;            /* OP_DIGIT: strip, glifo, taglia (0 A, 1 B) */
  uint8_t vis;                          /* OP_DIGIT: bit k = indice k + 1 di palette visibile */
  uint8_t color;                        /* OP_TEXT, OP_ICON: argb */
  bool front;                           /* OP_TEXT: scritto nel punto giusto e non e' una copia dell'alone (l'ultima della serie) */
  const char *text;
  int16_t x0, y0, x1, y1;               /* inchiostro, estremi compresi (x1 < x0 = niente) */
  int16_t ox, oy;                       /* origine della chiamata */
  int16_t m_sq, m_ci;                   /* margine peggiore: quadrato nella maschera, cerchio ideale (rettangoli: dal bordo) */
  int16_t m_x, m_y;                     /* dove sta il m_sq peggiore */
} InkOp;

#define INK_OPS_MAX 400
typedef struct {
  bool full, band_drawn;                /* foto intera / sola fascia ridisegnata sotto l'ora */
  GRect band;                           /* rettangolo passato a ui_photo_draw_band */
  int n;
  InkOp op[INK_OPS_MAX];
  int no_glyph, too_wide, too_low;      /* caratteri senza glifo; testi piu' larghi / piu' alti del loro box. Contano anche le
                                         * misure fatte prima del disegno: li azzera il test, non ink_render */
  uint32_t sig;                         /* impronta di tutte le chiamate (posizioni e colori) */
} InkFrame;
extern InkFrame g_frame;

void ink_init(void);
/* Dice a quale gruppo appartiene un testo: il puntatore e' quello del buffer statico di ui_time.c. */
void ink_name_text(const char *ptr, uint8_t group);
/* Esegue update_proc se il layer e' da ridisegnare; false = nessun ridisegno richiesto. */
bool ink_render(void);
/* Colonne con inchiostro della voce alla riga y; false = nessuna. */
bool ink_row(const InkOp *op, int y, int *x0, int *x1);

int     ink_dirty_count(void);          /* layer_mark_dirty dall'avvio */
int16_t ink_band_y(void);               /* l'ultima ui_photo_set_band */
int16_t ink_band_h(void);
int     ink_strips_live(void);          /* strip in memoria adesso */
int     ink_strips_peak(void);          /* massimo dall'ultimo ink_strips_peak_reset */
void    ink_strips_peak_reset(void);
int     ink_live(void);                 /* oggetti (bitmap, layer, path) creati e non distrutti */

/* Log finto. */
#define LOG_LINES 64
#define LOG_BODY_MAX 87                 /* oltre, il firmware taglia il corpo di APP_LOG (regola 11) */
int         log_count(void);            /* righe dall'avvio; se ne conservano le ultime LOG_LINES */
const char *log_line(int i);            /* i da 0 a log_count() - 1; NULL se ormai persa */
int         log_bad(void);              /* righe ERROR o WARNING */
int         log_long(void);             /* righe oltre LOG_BODY_MAX */
const char *log_last_bad(void);
const char *log_last_luma(void);        /* ultima riga `luma(...)`, anche se LOG_LINES l'ha gia' persa; "" = nessuna */

#endif /* GALLERIA_TEST_UI_GFX_FAKE_H */
