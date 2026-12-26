/* test/shim/gfx_fake.c — vedi gfx_fake.h. Compilato solo nei target test_photo_round*. */
#define GFX_FAKE_IMPL 1
#include <pebble.h>
#include "../round_ref.h"

struct GBitmap {
  uint8_t *data;
  int16_t  w, h;
  bool     circular;
};

#define GUARD_ROWS 4
static uint8_t s_fb[(GFX_SIDE + 2 * GUARD_ROWS) * GFX_SIDE];
static GBitmap s_fb_bmp = { s_fb + GUARD_ROWS * GFX_SIDE, GFX_SIDE, GFX_SIDE, true };
static GColor8 s_fill;
static GCompOp s_op = GCompOpSet;
static int     s_draws, s_fills, s_bad_ops, s_live, s_fail_at, s_widen_a, s_widen_b, s_pad;
static int     s_sizes[4], s_allocs;
static bool    s_poison, s_fail_capture, s_captured;
static int     s_taint_x, s_taint_y;
static uint8_t s_taint;

/* ---- memoria ---- */

static bool prv_alloc_fails(void) {
  return s_fail_at > 0 && --s_fail_at == 0;
}

static void prv_count_alloc(size_t n) {
  if (s_allocs < (int)(sizeof(s_sizes) / sizeof(s_sizes[0]))) {
    s_sizes[s_allocs] = (int)n;
  }
  s_allocs++;
  s_live++;
}

void *gfx_malloc(size_t n) {
  void *p = prv_alloc_fails() ? NULL : malloc(n);
  if (p) {
    memset(p, 0xA5, n);                      /* memoria sporca, come sull'orologio */
    prv_count_alloc(n);
  }
  return p;
}

void gfx_free(void *p) {
  if (p) {
    s_live--;
    free(p);
  }
}

GBitmap *gbitmap_create_blank(GSize size, GBitmapFormat format) {
  if (format != GBitmapFormat8Bit || prv_alloc_fails()) {
    return NULL;
  }
  GBitmap *b = malloc(sizeof(*b));
  uint8_t *data = calloc((size_t)size.w, (size_t)size.h);   /* misura esatta: ASan vede un byte oltre */
  if (!b || !data) {
    free(b);
    free(data);
    return NULL;
  }
  *b = (GBitmap) { data, size.w, size.h, false };
  prv_count_alloc((size_t)size.w * (size_t)size.h);
  return b;
}

void gbitmap_destroy(GBitmap *b) {
  if (b) {
    s_live--;
    free(b->data);
    free(b);
  }
}

uint8_t *gbitmap_get_data(const GBitmap *b) {
  return b ? b->data : NULL;
}

uint16_t gbitmap_get_bytes_per_row(const GBitmap *b) {
  return b ? (uint16_t)(b->w + s_pad) : 0;
}

GBitmapFormat gbitmap_get_format(const GBitmap *b) {
  return b->circular ? GBitmapFormat8BitCircular : GBitmapFormat8Bit;
}

GBitmapDataRowInfo gbitmap_get_data_row_info(const GBitmap *b, uint16_t y) {
  GBitmapDataRowInfo ri = { b->data + (size_t)y * (size_t)b->w, 0, (int16_t)(b->w - 1) };
  if (b->circular) {
    ri.min_x = (int16_t)gfx_min_x(y);
    ri.max_x = (int16_t)gfx_max_x(y);
  }
  return ri;
}

/* ---- disegno ---- */

int gfx_min_x(int y) {
  const int m = ref_min_x(y) - (y < GFX_SIDE / 2 ? s_widen_a : s_widen_b);
  return m < 0 ? 0 : m;
}

int gfx_max_x(int y) {
  const int m = GFX_SIDE - 1 - ref_min_x(y) + (y < GFX_SIDE / 2 ? s_widen_b : s_widen_a);
  return m > GFX_SIDE - 1 ? GFX_SIDE - 1 : m;
}

static void prv_put(int x, int y, uint8_t v) {
  if (!s_captured && y >= 0 && y < GFX_SIDE && x >= gfx_min_x(y) && x <= gfx_max_x(y)) {
    s_fb_bmp.data[y * GFX_SIDE + x] = v;
  }
}

void graphics_context_set_compositing_mode(GContext *ctx, GCompOp op) {
  s_op = op;
}

void graphics_context_set_fill_color(GContext *ctx, GColor c) {
  s_fill = c;
}

void graphics_fill_rect(GContext *ctx, GRect r, uint16_t radius, GCornerMask mask) {
  s_fills++;
  for (int y = r.origin.y; y < r.origin.y + r.size.h; y++) {
    for (int x = r.origin.x; x < r.origin.x + r.size.w; x++) {
      prv_put(x, y, s_fill.argb);
    }
  }
}

void graphics_draw_bitmap_in_rect(GContext *ctx, const GBitmap *b, GRect r) {
  s_draws++;
  s_bad_ops += (s_op != GCompOpAssign);
  for (int y = 0; y < r.size.h; y++) {
    for (int x = 0; x < r.size.w; x++) {     /* oltre la misura della bitmap: ripetuta da capo */
      prv_put(r.origin.x + x, r.origin.y + y, b->data[(y % b->h) * b->w + x % b->w]);
    }
  }
  if (s_poison) {
    memset(b->data, 0xEE, (size_t)b->w * (size_t)b->h);
  }
}

GBitmap *graphics_capture_frame_buffer(GContext *ctx) {
  if (s_fail_capture || s_captured) {
    return NULL;
  }
  s_captured = true;
  s_fb_bmp.data[s_taint_y * GFX_SIDE + s_taint_x] ^= s_taint;
  return &s_fb_bmp;
}

bool graphics_release_frame_buffer(GContext *ctx, GBitmap *b) {
  const bool ok = s_captured && b == &s_fb_bmp;
  if (ok) {
    s_captured = false;
  }
  return ok;
}

/* ---- hook ---- */

void gfx_reset(void) {
  memset(s_fb, GFX_SENT, sizeof(s_fb));
  s_draws = 0;
  s_fills = 0;
  s_bad_ops = 0;
  s_fail_at = 0;
  s_widen_a = 0;
  s_widen_b = 0;
  s_pad = 0;
  s_allocs = 0;
  s_taint = 0;
  s_op = GCompOpSet;
  s_poison = false;
  s_fail_capture = false;
}

bool gfx_guards_ok(void) {
  for (int i = 0; i < GUARD_ROWS * GFX_SIDE; i++) {
    if (s_fb[i] != GFX_SENT || s_fb[(GUARD_ROWS + GFX_SIDE) * GFX_SIDE + i] != GFX_SENT) {
      return false;
    }
  }
  return true;
}

uint8_t gfx_px(int x, int y)           { return s_fb_bmp.data[y * GFX_SIDE + x]; }
void    gfx_widen_mask(int a, int b)   { s_widen_a = a; s_widen_b = b; }
int     gfx_draws(void)                { return s_draws; }
int     gfx_fills(void)                { return s_fills; }
int     gfx_bad_ops(void)              { return s_bad_ops; }
int     gfx_live(void)                 { return s_live; }
void    gfx_poison_after_draw(bool on) { s_poison = on; }
void    gfx_fail_alloc_at(int n)       { s_fail_at = n; }
int     gfx_alloc_size(int i)          { return (i >= 0 && i < s_allocs && i < 4) ? s_sizes[i] : -1; }
void    gfx_pad_rows(int bytes)        { s_pad = bytes; }
void    gfx_fail_capture(bool on)      { s_fail_capture = on; }
bool    gfx_captured(void)             { return s_captured; }
void    gfx_taint_on_capture(int x, int y, uint8_t flip) { s_taint_x = x; s_taint_y = y; s_taint = flip; }
