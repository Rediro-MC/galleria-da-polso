/* test/shim/gfx_fake.h — GBitmap a 8 bit, disegno e framebuffer rotondo finti, per compilare INALTERATO su host
 * ui_photo_rnd.c (S21; test_photo_round.c). Lo include pebble.h solo con -DSHIM_GFX: gli altri test non lo vedono.
 * Riproduce solo cio' che quel file usa, con i comportamenti letti nel sorgente di PebbleOS (specifica §2):
 *   - il framebuffer e' 260x260 e ogni disegno scrive, riga per riga, SOLO le colonne dentro il cerchio; la maschera viene
 *     dalla formula di round_ref.h, non dalla tabella di Galleria: due fonti indipendenti;
 *   - graphics_draw_bitmap_in_rect con un rettangolo piu' alto della bitmap la ripete da capo;
 *   - la modalita' di composizione resta quella impostata per ultima: qui parte da GCompOpSet, cosi' chi dimentica di
 *     chiedere GCompOpAssign viene contato (gfx_bad_ops).
 *   - finche' il framebuffer e' catturato i disegni non hanno effetto e una seconda cattura da' NULL (pebble.h,
 *     graphics_capture_frame_buffer_format): chi dimentica di rilasciarlo non disegna piu' niente.
 * In piu': righe di guardia sopra e sotto il framebuffer, malloc e bitmap contate e fatte fallire a comando. */
#ifndef GALLERIA_TEST_SHIM_GFX_FAKE_H
#define GALLERIA_TEST_SHIM_GFX_FAKE_H

#include <stdlib.h>
#include <string.h>

typedef union { uint8_t argb; } GColor8;
typedef GColor8 GColor;
#define GColorBlack ((GColor8) { .argb = 0xC0 })
#define GSizeZero   GSize(0, 0)
#define GRect(x, y, w, h) ((GRect) { { (x), (y) }, { (w), (h) } })
typedef enum { GBitmapFormat8Bit = 1, GBitmapFormat8BitCircular = 5 } GBitmapFormat;
typedef enum { GCompOpAssign = 0, GCompOpSet = 5 } GCompOp;
typedef enum { GCornerNone = 0 } GCornerMask;
typedef struct GBitmap GBitmap;
typedef struct { uint8_t *data; int16_t min_x, max_x; } GBitmapDataRowInfo;

GBitmap *gbitmap_create_blank(GSize size, GBitmapFormat format);
void     gbitmap_destroy(GBitmap *b);
uint8_t *gbitmap_get_data(const GBitmap *b);
uint16_t gbitmap_get_bytes_per_row(const GBitmap *b);
GBitmapFormat gbitmap_get_format(const GBitmap *b);
GBitmapDataRowInfo gbitmap_get_data_row_info(const GBitmap *b, uint16_t y);
void graphics_context_set_compositing_mode(GContext *ctx, GCompOp op);
void graphics_context_set_fill_color(GContext *ctx, GColor c);
void graphics_fill_rect(GContext *ctx, GRect r, uint16_t radius, GCornerMask mask);
void graphics_draw_bitmap_in_rect(GContext *ctx, const GBitmap *b, GRect r);
GBitmap *graphics_capture_frame_buffer(GContext *ctx);
bool     graphics_release_frame_buffer(GContext *ctx, GBitmap *b);

/* ================= hook di test ================= */

#define GFX_SIDE  260
#define GFX_SENT  0x5A                       /* mai un pixel valido: alfa 01 */

void     gfx_reset(void);                    /* framebuffer = sentinella, contatori a 0, nessun guasto, maschera di serie */
uint8_t  gfx_px(int x, int y);
bool     gfx_guards_ok(void);                /* righe di guardia sopra e sotto il framebuffer intatte */
int      gfx_min_x(int y);                   /* maschera in vigore (formula, piu' le colonne di gfx_widen_mask) ... */
int      gfx_max_x(int y);                   /* ... e la sua ultima colonna */
/* Finge un firmware che mostra piu' colonne: `a` a sinistra e `b` a destra nella meta' alta, scambiate nella meta' bassa. Con
 * a diverso da b il cerchio non e' simmetrico: chi guarda un lato solo sbaglia meta' delle righe. */
void     gfx_widen_mask(int a, int b);
int      gfx_draws(void);                    /* graphics_draw_bitmap_in_rect dal reset */
int      gfx_fills(void);                    /* graphics_fill_rect dal reset */
int      gfx_bad_ops(void);                  /* disegni con una composizione diversa da GCompOpAssign */
void     gfx_poison_after_draw(bool on);     /* dopo ogni disegno sporca la bitmap: una riga non riscritta si vede */
int      gfx_live(void);                     /* malloc + GBitmap ancora vivi */
void     gfx_fail_alloc_at(int n);           /* fallisce la n-esima allocazione da adesso (1 = la prossima); 0 = mai */
int      gfx_alloc_size(int i);              /* byte della i-esima allocazione riuscita dal reset (0 = la prima); -1 se non c'e' */
void     gfx_pad_rows(int bytes);            /* le GBitmap dichiarano `bytes` byte in piu' per riga */
void     gfx_fail_capture(bool on);          /* graphics_capture_frame_buffer -> NULL */
bool     gfx_captured(void);                 /* framebuffer catturato e non rilasciato (gfx_reset non lo rilascia) */
void     gfx_taint_on_capture(int x, int y, uint8_t flip);   /* a ogni cattura il pixel (x, y) cambia dei bit `flip` */

void    *gfx_malloc(size_t n);
void     gfx_free(void *p);
#ifndef GFX_FAKE_IMPL                        /* i sorgenti compilati con -DSHIM_GFX usano le allocazioni contate */
#define malloc gfx_malloc
#define free   gfx_free
#endif

#endif /* GALLERIA_TEST_SHIM_GFX_FAKE_H */
