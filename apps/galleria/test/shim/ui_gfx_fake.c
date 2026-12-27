/* ui_gfx_fake.c — vedi ui_gfx_fake.h. Le regole del testo sono quelle del firmware 4.44.3 (sorgente e sonda in emulatore):
 * larghezza = somma degli avanzamenti, altezza = quella del font, inchiostro del glifo in box.x + avanzamenti + left, box.y + top. */
#include <pebble.h>
#include <math.h>
#include "ui_gfx_fake.h"
#include "ui_photo.h"
#include "ui_digits.h"
#include "model.h"
#include "timefmt.h"
#include "sysfont_metrics.h"
#include "strip_ink.h"                   /* generato in OUT da gen_strip_ink.py */
#if defined(PBL_ROUND)
#include "round_ref.h"
#endif

UiWorld g_world;
InkFrame g_frame;
const char *const INK_NAME[INK_GROUPS + 1] = { "cifre", "minuti", "AM/PM", "sinistra", "batteria", "data", "sync", "?" };

static void die(const char *what) {
  printf("ui_gfx_fake: %s\n", what);
  exit(2);
}

static int mn(int a, int b) { return a < b ? a : b; }
static int mx(int a, int b) { return a > b ? a : b; }

/* ---------------------------------------------------------------- margini */

static int16_t s_sq[SCREEN_H][SCREEN_W], s_ci[SCREEN_H][SCREEN_W];

/* sq: il piu' grande m per cui il quadrato di lato 2m + 1 centrato sul pixel sta nella maschera (S22 §3.8, prima misura).
 * ci: il piu' grande m per cui (2x - 259)^2 + (2y - 259)^2 <= (260 - 2m)^2 (seconda misura, la riga `ink:` dell'emulatore).
 * Sugli schermi rettangolari tutte e due sono la distanza dal bordo: 0 = l'ultima riga o colonna. Fuori: -1. */
static void prv_margins(void) {
  for (int y = 0; y < SCREEN_H; y++) {
    for (int x = 0; x < SCREEN_W; x++) {
#if defined(PBL_ROUND)
      int m = -1;
      while (y - m - 1 >= 0 && y + m + 1 < REF_SIDE) {
        const int in = mx(ref_min_x(y - m - 1), ref_min_x(y + m + 1));   /* il cerchio e' piu' stretto a un estremo */
        if (x - m - 1 < in || x + m + 1 > REF_SIDE - 1 - in) {
          break;
        }
        m++;
      }
      s_sq[y][x] = (int16_t)m;
      const int d2 = (2 * x - 259) * (2 * x - 259) + (2 * y - 259) * (2 * y - 259);
      m = -1;
      while (m < 129 && (260 - 2 * (m + 1)) * (260 - 2 * (m + 1)) >= d2) {
        m++;
      }
      s_ci[y][x] = (int16_t)m;
#else
      s_sq[y][x] = s_ci[y][x] = (int16_t)mn(mn(x, SCREEN_W - 1 - x), mn(y, SCREEN_H - 1 - y));
#endif
    }
  }
}

static void prv_margin_at(InkOp *op, int x, int y) {
  const bool in = x >= 0 && y >= 0 && x < SCREEN_W && y < SCREEN_H;
  const int16_t sq = in ? s_sq[y][x] : -1, ci = in ? s_ci[y][x] : -1;
  if (sq < op->m_sq) {
    op->m_sq = sq;
    op->m_x = (int16_t)x;
    op->m_y = (int16_t)y;
  }
  if (ci < op->m_ci) {
    op->m_ci = ci;
  }
}

/* Aggiunge un rettangolo pieno alla voce. Il margine peggiore di un rettangolo sta in uno dei quattro angoli (lo schermo e'
 * convesso). */
static void prv_add_rect(InkOp *op, int x0, int y0, int x1, int y1) {
  op->x0 = (int16_t)mn(op->x0, x0);
  op->y0 = (int16_t)mn(op->y0, y0);
  op->x1 = (int16_t)mx(op->x1, x1);
  op->y1 = (int16_t)mx(op->y1, y1);
  prv_margin_at(op, x0, y0);
  prv_margin_at(op, x1, y0);
  prv_margin_at(op, x0, y1);
  prv_margin_at(op, x1, y1);
}

/* ---------------------------------------------------------------- voci del disegno */

static uint8_t s_text_c, s_fill_c, s_stroke_c, s_stroke_w = 1;
static GCompOp s_comp;
static int s_row2_seen;                  /* riga 0 della prima riga di cifre B di questo disegno; -1 = nessuna */

static void prv_sig(uint32_t v) {
  g_frame.sig = (g_frame.sig ^ v) * 16777619u;
}

static InkOp *prv_op(uint8_t kind, uint8_t group, int ox, int oy) {
  if (g_frame.n >= INK_OPS_MAX) {
    die("troppe voci in un disegno");
  }
  InkOp *op = &g_frame.op[g_frame.n++];
  *op = (InkOp) { .kind = kind, .group = group, .strip = -1, .glyph = -1, .size = -1, .ox = (int16_t)ox, .oy = (int16_t)oy,
                  .x0 = 9999, .y0 = 9999, .x1 = -9999, .y1 = -9999, .m_sq = 9999, .m_ci = 9999 };
  prv_sig(kind);
  prv_sig(group);
  prv_sig((uint32_t)(ox & 0xFFFF) << 16 | (uint32_t)(oy & 0xFFFF));
  return op;
}

static bool prv_big_row(void) {
  return s_row2_seen != -1;
}

/* ---------------------------------------------------------------- testo */

struct SysFont { const char *key; const SysGlyph *g; int n; int16_t h; SysGlyph map[256]; };
#define FONT(k, t) { k, SYSFONT_##t, (int)(sizeof(SYSFONT_##t) / sizeof(SYSFONT_##t[0])), SYSFONT_##t##_H, { { 0 } } }
static struct SysFont s_fonts[] = {
  FONT(FONT_KEY_GOTHIC_14_BOLD, G14), FONT(FONT_KEY_GOTHIC_18_BOLD, G18), FONT(FONT_KEY_GOTHIC_24_BOLD, G24),
  FONT(FONT_KEY_LECO_42_NUMBERS, L42), FONT(FONT_KEY_LECO_60_BOLD_NUMBERS_AM_PM, L60),
};
#define FONTS_N (sizeof(s_fonts) / sizeof(s_fonts[0]))

GFont fonts_get_system_font(const char *font_key) {
  for (size_t i = 0; i < FONTS_N; i++) {
    if (strcmp(font_key, s_fonts[i].key) == 0) {
      return &s_fonts[i];
    }
  }
  die("font di sistema sconosciuto: aggiungerlo a tools/gen_sysfont_metrics.py");
  return NULL;
}

static uint32_t prv_utf8(const char **p) {
  const uint8_t *s = (const uint8_t *)*p;
  uint32_t c = *s++;
  if (c >= 0xC0 && c < 0xE0 && (*s & 0xC0) == 0x80) {
    c = (c & 0x1F) << 6 | (*s++ & 0x3Fu);
  } else if (c >= 0x80) {
    c = 0xFFFF;                          /* oltre U+07FF o UTF-8 rotto: qui non deve capitare, vale come glifo mancante */
  }
  *p = (const char *)s;
  return c;
}

static const SysGlyph *prv_glyph(GFont f, uint32_t c) {
  return (c < 256 && f->map[c].cp) ? &f->map[c] : NULL;
}

static int prv_text_w(const char *text, GFont f, int *missing) {
  int w = 0;
  while (*text) {
    const SysGlyph *g = prv_glyph(f, prv_utf8(&text));
    if (g) {
      w += g->adv;
    } else {
      (*missing)++;
    }
  }
  return w;
}

GSize graphics_text_layout_get_content_size(const char *text, GFont const f, const GRect box, const GTextOverflowMode o,
                                            const GTextAlignment a) {
  const int w = prv_text_w(text, f, &g_frame.no_glyph);
  if (w > box.size.w) {
    g_frame.too_wide++;
  }
  if (f->h > box.size.h) {
    g_frame.too_low++;
  }
  return GSize((int16_t)w, f->h);
}

static struct { const char *ptr; uint8_t group; } s_names[8];
static int s_names_n;

void ink_name_text(const char *ptr, uint8_t group) {
  if (s_names_n == 8) {
    die("troppi testi");
  }
  s_names[s_names_n].ptr = ptr;
  s_names[s_names_n++].group = group;
}

void graphics_draw_text(GContext *ctx, const char *text, GFont const f, const GRect box, const GTextOverflowMode o,
                        const GTextAlignment a, GTextAttributes *t) {
  uint8_t group = INK_UNKNOWN;
  for (int i = 0; i < s_names_n; i++) {
    if (s_names[i].ptr == text) {
      group = s_names[i].group;
    }
  }
  if (group == INK_LEFT && prv_big_row()) {
    group = INK_SYNC_B;                  /* lo stesso buffer "k/n", ma sotto i minuti di «Ora grande» */
  }
  InkOp *op = prv_op(OP_TEXT, group, box.origin.x, box.origin.y);
  op->text = text;
  op->color = s_text_c;
  prv_sig(s_text_c);
  /* L'ultima copia e' quella buona: le precedenti dello stesso testo erano l'alone. */
  op->front = true;
  for (int i = g_frame.n - 2; i >= 0 && g_frame.op[i].text == text; i--) {
    g_frame.op[i].front = false;
  }
  if (prv_text_w(text, f, &g_frame.no_glyph) > box.size.w) {
    g_frame.too_wide++;
  }
  if (f->h > box.size.h) {
    g_frame.too_low++;
  }
  int x = box.origin.x;
  for (const char *p = text; *p;) {
    const SysGlyph *g = prv_glyph(f, prv_utf8(&p));
    if (!g) {
      continue;
    }
    prv_sig(g->cp);
    if (g->w && g->h) {
      prv_add_rect(op, x + g->l, box.origin.y + g->t, x + g->l + g->w - 1, box.origin.y + g->t + g->h - 1);
    }
    x += g->adv;
  }
}

/* ---------------------------------------------------------------- tratti, poligoni */

void graphics_context_set_antialiased(GContext *c, bool enable) {}
void graphics_context_set_stroke_color(GContext *c, GColor k) { s_stroke_c = k.argb; }
void graphics_context_set_fill_color(GContext *c, GColor k) { s_fill_c = k.argb; }
void graphics_context_set_text_color(GContext *c, GColor k) { s_text_c = k.argb; }
void graphics_context_set_stroke_width(GContext *c, uint8_t w) { s_stroke_w = w; }
void graphics_context_set_compositing_mode(GContext *c, GCompOp m) { s_comp = m; }
void graphics_fill_rect(GContext *c, GRect r, uint16_t radius, GCornerMask m) {}   /* solo build GALLERIA_DEBUG_PERSIST */

static void prv_icon(uint8_t group, uint8_t color, int x0, int y0, int x1, int y1, int extra) {
  InkOp *op = prv_op(OP_ICON, group, x0, y0);
  op->color = color;
  prv_sig(color);
  prv_sig((uint32_t)extra);
  prv_add_rect(op, x0 - extra, y0 - extra, x1 + extra, y1 + extra);
}

void graphics_draw_line(GContext *c, GPoint a, GPoint b) {       /* solo l'icona Bluetooth */
  prv_icon(INK_LEFT, s_stroke_c, mn(a.x, b.x), mn(a.y, b.y), mx(a.x, b.x), mx(a.y, b.y), s_stroke_w / 2);
}

static uint8_t prv_sync_group(void) {
  return prv_big_row() ? INK_SYNC_B : INK_LEFT;
}

/* Solo l'icona di sync: quasi un cerchio intero, quindi il disco che lo contiene, riga per riga (il rettangolo ha gli angoli vuoti
 * proprio verso il bordo del cerchio). Le righe e le colonne sono quelle del firmware: graphics_draw_arc_precise_internal sposta
 * centro e raggio di mezzo pixel e aggiunge meta' spessore (graphics_circle.c, 4.44.3). */
void graphics_draw_arc(GContext *c, GRect r, GOvalScaleMode m, int32_t a0, int32_t a1) {
  const int e = s_stroke_w / 2;
  const double cx = r.origin.x + (r.size.w - 1) / 2.0, cy = r.origin.y + (r.size.h - 1) / 2.0;
  const double rad = (r.size.w - 1) / 2.0 + e + 0.5;
  InkOp *op = prv_op(OP_ICON, prv_sync_group(), r.origin.x, r.origin.y);
  op->color = s_stroke_c;
  prv_sig(s_stroke_c);
  prv_sig((uint32_t)e);
  for (int y = r.origin.y - e; y < r.origin.y + r.size.h + e; y++) {
    const double half = sqrt(rad * rad - (y - cy) * (y - cy));
    prv_add_rect(op, (int)ceil(cx - half), y, (int)floor(cx + half), y);
  }
}

GPoint gpoint_from_polar(GRect r, GOvalScaleMode m, int32_t angle) {
  const double a = angle * 2 * M_PI / TRIG_MAX_ANGLE;
  const double rad = (mn(r.size.w, r.size.h) - 1) / 2.0;
  return GPoint((int16_t)lround(r.origin.x + (r.size.w - 1) / 2.0 + rad * sin(a)),
                (int16_t)lround(r.origin.y + (r.size.h - 1) / 2.0 - rad * cos(a)));
}

GRect grect_inset(GRect r, GEdgeInsets i) {
  return GRect((int16_t)(r.origin.x + i.left), (int16_t)(r.origin.y + i.top), (int16_t)(r.size.w - i.left - i.right),
               (int16_t)(r.size.h - i.top - i.bottom));
}

static int s_live, s_strips, s_strips_peak;

GPath *gpath_create(const GPathInfo *init) {
  GPath *p = calloc(1, sizeof(*p));
  p->num_points = init->num_points;
  p->points = init->points;
  s_live++;
  return p;
}
void gpath_destroy(GPath *p) { free(p); s_live--; }
void gpath_move_to(GPath *p, GPoint o) { p->offset = o; }

static void prv_path(const GPath *p, uint8_t color, int extra) {
  int x0 = 9999, y0 = 9999, x1 = -9999, y1 = -9999;
  for (uint32_t i = 0; i < p->num_points; i++) {
    x0 = mn(x0, p->points[i].x + p->offset.x);
    x1 = mx(x1, p->points[i].x + p->offset.x);
    y0 = mn(y0, p->points[i].y + p->offset.y);
    y1 = mx(y1, p->points[i].y + p->offset.y);
  }
  prv_icon(p->num_points == 7 ? INK_BATT : prv_sync_group(), color, x0, y0, x1, y1, extra);   /* 7 = fulmine, 3 = punta */
}
void gpath_draw_filled(GContext *c, GPath *p) { prv_path(p, s_fill_c, 0); }
void gpath_draw_outline(GContext *c, GPath *p) { prv_path(p, s_stroke_c, s_stroke_w / 2); }

/* ---------------------------------------------------------------- strip delle cifre */

#define STRIPS_N ((int)(sizeof(STRIP_INK) / sizeof(STRIP_INK[0])))
#define ROWS_MAX 100
struct GBitmap { int id; bool sub; GRect bounds; GColor *pal; GColor own[4]; };

static struct { bool ok; int16_t top, bottom, a[ROWS_MAX], b[ROWS_MAX]; } s_span[STRIPS_N][DIGITS_GLYPHS][8];

GBitmap *gbitmap_create_with_resource(uint32_t id) {
  const int i = (int)id - (int)RESOURCE_ID_DIGITS_ANTON_A;
  if (i < 0 || i >= STRIPS_N) {
    die("risorsa sconosciuta");
  }
  if (g_world.deny_size & (1u << (i % 2))) {
    return NULL;
  }
  GBitmap *b = calloc(1, sizeof(*b));
  b->id = i;
  b->bounds = GRect(0, 0, STRIP_INK[i].w, STRIP_INK[i].h);
  b->pal = b->own;
  b->own[1] = GColorWhite;               /* i colori del PNG: riempimento, anello, ombra (ui_digits.h) */
  b->own[2] = GColorBlack;
#if defined(PBL_COLOR)
  b->own[3].argb = 0xF0;
#endif
  s_live++;
  s_strips++;
  s_strips_peak = mx(s_strips_peak, s_strips);
  return b;
}

GBitmap *gbitmap_create_as_sub_bitmap(const GBitmap *base, GRect r) {
  GBitmap *b = calloc(1, sizeof(*b));
  b->id = base->id;
  b->sub = true;
  b->bounds = r;
  b->pal = base->pal;
  s_live++;
  return b;
}

void gbitmap_destroy(GBitmap *b) {
  s_live--;
  s_strips -= b->sub ? 0 : 1;
  free(b);
}

GRect gbitmap_get_bounds(const GBitmap *b) { return b->bounds; }
void gbitmap_set_bounds(GBitmap *b, GRect r) { b->bounds = r; }
GBitmapFormat gbitmap_get_format(const GBitmap *b) { return GBitmapFormat2BitPalette; }
GColor *gbitmap_get_palette(const GBitmap *b) { return b->pal; }

static int prv_px(const StripInk *s, int x, int y) {
  return s->px[y * ((s->w + 3) / 4) + x / 4] >> (6 - 2 * (x % 4)) & 3;
}

static void prv_span(int id, int glyph, int vis, GRect src) {
  const StripInk *s = &STRIP_INK[id];
  s_span[id][glyph][vis].ok = true;
  s_span[id][glyph][vis].top = ROWS_MAX;
  s_span[id][glyph][vis].bottom = -1;
  for (int y = 0; y < ROWS_MAX; y++) {
    int a = -1, b = -1;
    for (int x = 0; x < src.size.w && y < s->h; x++) {
      const int v = prv_px(s, src.origin.x + x, y);
      if (v && (vis >> (v - 1) & 1)) {
        a = a < 0 ? x : a;
        b = x;
      }
    }
    s_span[id][glyph][vis].a[y] = (int16_t)a;
    s_span[id][glyph][vis].b[y] = (int16_t)b;
    if (a >= 0) {
      s_span[id][glyph][vis].top = (int16_t)mn(s_span[id][glyph][vis].top, y);
      s_span[id][glyph][vis].bottom = (int16_t)y;
    }
  }
}

/* Lo stesso glifo nello stesso posto capita migliaia di volte: il risultato si calcola una volta. */
#define MEMO_N (1u << 16)
static struct { uint32_t k1, k2; InkOp op; } s_memo[MEMO_N];

void graphics_draw_bitmap_in_rect(GContext *c, const GBitmap *b, GRect r) {
  if (s_comp != GCompOpSet) {
    die("cifre disegnate senza GCompOpSet: gli indici trasparenti coprirebbero la foto");
  }
  const DigitStripMetrics *m = &DIGITS_METRICS[b->id / 2][b->id % 2];
  int g = 0;
  while (g < DIGITS_GLYPHS && !(m->ink[g].x == b->bounds.origin.x && m->ink[g].w == b->bounds.size.w)) {
    g++;
  }
  if (g == DIGITS_GLYPHS || b->bounds.origin.y != 0 || b->bounds.size.h != STRIP_INK[b->id].h
      || r.size.w != b->bounds.size.w || r.size.h != b->bounds.size.h) {
    die("cifra ritagliata male dalla strip");
  }
  int vis = 0;
  for (int i = 1; i < 4; i++) {
    vis |= (b->pal[i].argb >> 6) ? 1 << (i - 1) : 0;
  }
  uint8_t group = INK_ROW1;
  if (b->id % 2) {
    s_row2_seen = prv_big_row() ? s_row2_seen : r.origin.y;
    group = r.origin.y == s_row2_seen ? INK_ROW1 : INK_ROW2;
  }
  InkOp *op = prv_op(OP_DIGIT, group, r.origin.x, r.origin.y);
  prv_sig((uint32_t)(b->id * 16 + g));
  prv_sig((uint32_t)b->pal[1].argb << 16 | (uint32_t)b->pal[2].argb << 8 | b->pal[3].argb);

  const uint32_t k1 = 0x80000000u | (uint32_t)b->id << 16 | (uint32_t)g << 8 | (uint32_t)vis << 4 | group;
  const uint32_t k2 = (uint32_t)(r.origin.x & 0xFFFF) << 16 | (uint32_t)(r.origin.y & 0xFFFF);
  uint32_t h = ((k1 * 2654435761u) ^ (k2 * 2246822519u)) >> 7 & (MEMO_N - 1);
  for (uint32_t probe = 0; s_memo[h].k1 && (s_memo[h].k1 != k1 || s_memo[h].k2 != k2); probe++) {
    h = (h + 1) & (MEMO_N - 1);
    if (probe == MEMO_N) {
      die("memoria delle cifre piena");
    }
  }
  if (s_memo[h].k1) {
    *op = s_memo[h].op;
    return;
  }
  op->strip = (int8_t)(b->id / 2);
  op->size = (int8_t)(b->id % 2);
  op->glyph = (int8_t)g;
  op->vis = (uint8_t)vis;
  if (!s_span[b->id][g][vis].ok) {
    prv_span(b->id, g, vis, b->bounds);
  }
  for (int y = s_span[b->id][g][vis].top; y <= s_span[b->id][g][vis].bottom; y++) {
    if (s_span[b->id][g][vis].a[y] >= 0) {
      prv_add_rect(op, r.origin.x + s_span[b->id][g][vis].a[y], r.origin.y + y, r.origin.x + s_span[b->id][g][vis].b[y],
                   r.origin.y + y);
    }
  }
  s_memo[h].k1 = k1;
  s_memo[h].k2 = k2;
  s_memo[h].op = *op;
}

bool ink_row(const InkOp *op, int y, int *x0, int *x1) {
  if (y < op->y0 || y > op->y1) {
    return false;
  }
  if (op->kind != OP_DIGIT) {
    *x0 = op->x0;
    *x1 = op->x1;
    return true;
  }
  const int id = op->strip * 2 + op->size, row = y - op->oy;
  if (s_span[id][op->glyph][op->vis].a[row] < 0) {
    return false;
  }
  *x0 = op->ox + s_span[id][op->glyph][op->vis].a[row];
  *x1 = op->ox + s_span[id][op->glyph][op->vis].b[row];
  return true;
}

/* ---------------------------------------------------------------- layer */

struct Layer { LayerUpdateProc proc; bool dirty; };
static Layer s_root;
static Layer *s_layer;
static int s_dirty_n;

Layer *layer_create(GRect frame) {
  s_layer = calloc(1, sizeof(*s_layer));
  s_layer->dirty = true;                 /* un layer nuovo si disegna */
  s_live++;
  return s_layer;
}
void layer_destroy(Layer *l) {
  s_live--;
  s_layer = NULL;
  free(l);
}
void layer_add_child(Layer *parent, Layer *child) {}
void layer_set_update_proc(Layer *l, LayerUpdateProc proc) { l->proc = proc; }
void layer_mark_dirty(Layer *l) {
  l->dirty = true;                       /* con NULL cade qui, come sull'orologio vero */
  s_dirty_n++;
}
GRect layer_get_bounds(const Layer *l) { return GRect(0, 0, SCREEN_W, SCREEN_H); }
GRect layer_get_unobstructed_bounds(const Layer *l) { return GRect(0, 0, SCREEN_W, g_world.unob_h); }
Layer *window_get_root_layer(const Window *w) { return &s_root; }

bool ink_render(void) {
  static int s_ctx;
  if (!s_layer || !s_layer->dirty) {
    return false;
  }
  s_layer->dirty = false;
  g_frame.full = g_frame.band_drawn = false;
  g_frame.n = 0;
  g_frame.sig = 2166136261u;
  s_row2_seen = -1;
  s_comp = GCompOpAssign;
  s_layer->proc(s_layer, (GContext *)&s_ctx);
  return true;
}

/* ---------------------------------------------------------------- servizi dell'SDK */

PreferredContentSize preferred_content_size(void) { return g_world.cs; }
const char *i18n_get_system_locale(void) { return g_world.locale; }
time_t time_start_of_today(void) { return 0; }
HealthServiceAccessibilityMask health_service_metric_accessible(HealthMetric m, time_t a, time_t b) {
  return g_world.steps < 0 ? (HealthServiceAccessibilityMask)0 : HealthServiceAccessibilityMaskAvailable;
}
HealthValue health_service_sum_today(HealthMetric m) { return g_world.steps; }
BatteryChargeState battery_state_service_peek(void) { return g_world.batt; }
bool connection_service_peek_pebble_app_connection(void) { return g_world.connected; }
uint32_t heap_bytes_free(void) { return 40000; }
uint32_t heap_bytes_used(void) { return 60000; }
uint16_t time_ms(time_t *s, uint16_t *ms) {
  if (s) {
    *s = 0;
  }
  if (ms) {
    *ms = 0;
  }
  return 0;
}

static char s_log[LOG_LINES][300], s_log_bad_line[300], s_log_luma[300];
static int s_log_n, s_log_bad, s_log_long;

void app_log(uint8_t level, const char *file, int line, const char *fmt, ...) {
  char *out = s_log[s_log_n++ % LOG_LINES];
  va_list ap;
  va_start(ap, fmt);
  const int len = vsnprintf(out, sizeof(s_log[0]), fmt, ap);
  va_end(ap);
  s_log_long += len > LOG_BODY_MAX;
  if (strncmp(out, "luma(", 5) == 0) {
    memcpy(s_log_luma, out, sizeof(s_log_luma));
  }
  if (level <= APP_LOG_LEVEL_WARNING) {
    s_log_bad++;
    snprintf(s_log_bad_line, sizeof(s_log_bad_line), "%.280s", out);
  }
}
int log_count(void) { return s_log_n; }
const char *log_line(int i) { return (i < 0 || i >= s_log_n || i < s_log_n - LOG_LINES) ? NULL : s_log[i % LOG_LINES]; }
int log_bad(void) { return s_log_bad; }
int log_long(void) { return s_log_long; }
const char *log_last_bad(void) { return s_log_bad_line; }
const char *log_last_luma(void) { return s_log_luma; }

/* ---------------------------------------------------------------- i moduli vicini di Galleria */

static int16_t s_band_y, s_band_h;
void ui_photo_set_band(int16_t y0, int16_t h) { s_band_y = y0; s_band_h = h; }
void ui_photo_draw_full(GContext *c, GRect full) { g_frame.full = true; }
void ui_photo_draw_band(GContext *c, GRect band) { g_frame.band_drawn = true; g_frame.band = band; }
const uint8_t *ui_photo_data(uint16_t *stride) {
  if (stride) {
    *stride = g_world.photo_stride;
  }
  return g_world.photo;
}
GSize ui_photo_size(void) { return GSize(SCREEN_W, SCREEN_H); }
bool ui_photo_is_loaded(void) { return g_world.photo != NULL; }

uint8_t model_current_slot(void) { return 0; }
uint16_t model_current_look(void) { return g_world.look; }

const GalSettings *settings_get(void) { return &g_world.set; }
bool settings_is_24h(void) { return g_world.set.clock_mode != GAL_CLOCK_12H; }
bool settings_leading_zero(bool is24h) { return timefmt_resolve_leading_zero(g_world.set.leading_zero, is24h); }

/* ---------------------------------------------------------------- stato */

void ink_init(void) {
  for (size_t i = 0; i < FONTS_N; i++) {
    for (int k = 0; k < s_fonts[i].n; k++) {
      s_fonts[i].map[s_fonts[i].g[k].cp] = s_fonts[i].g[k];
    }
  }
  prv_margins();
}
int ink_dirty_count(void) { return s_dirty_n; }
int16_t ink_band_y(void) { return s_band_y; }
int16_t ink_band_h(void) { return s_band_h; }
int ink_strips_live(void) { return s_strips; }
int ink_strips_peak(void) { return s_strips_peak; }
void ink_strips_peak_reset(void) { s_strips_peak = s_strips; }
int ink_live(void) { return s_live; }
