/* preview_oracle.c — i pixel di riferimento dell'anteprima della pagina (S23, docs/design/galleria-s23-round2-pagina.md §5).
 * Un programma per piattaforma: data una foto e un elenco di impostazioni, scrive lo schermo che disegnerebbe l'orologio.
 * test_preview_oracle.js lo confronta pixel per pixel con src/pkjs/config/preview.js.
 *
 * ui_time.c, ui_time_rnd.h, ui_digits.c, luma.c e round_geom.c sono quelli dell'orologio, INALTERATI. Il disegno e' quello finto
 * di shim/ui_gfx_fake.c, che registra posizioni e palette ma non ha un framebuffer: qui il linker (--wrap) vi aggiunge la foto e
 * i pixel delle cifre. Le cifre vengono dai PNG delle strip (strip_ink.h), non da digit_masks.js che e' cio' che usa l'anteprima:
 * se i due non andassero d'accordo, il confronto cadrebbe.
 * NON si disegnano i testi di sistema (riga info, AM/PM, ora con il font di sistema): l'anteprima non li mostra (D46).
 *
 * Uso:    preview_oracle FOTO|- < casi > uscita        FOTO = raw6r, raw6 o raw1 secondo la piattaforma; - = senza foto
 * Caso:   una riga «HH MM layout font stile colore bordo» (i valori di settings.h), sempre a 24 ore
 * Uscita: per caso la riga «case <w> <h> out=<n> <riga luma(…) del log>» e poi w*h byte, un indice GColor8 & 63 per pixel; 255 =
 *         fuori dal cerchio. out = pixel di cifra caduti fuori dallo schermo.
 * Senza foto lo sfondo e' il grigio dell'anteprima (indice 21), non il nero dell'orologio. */
#include <pebble.h>
#include "ui_time.h"
#include "ui_photo.h"
#include "luma.h"
#include "round_geom.h"
#include "ui_gfx_fake.h"
#include "strip_ink.h"

#if defined(PBL_ROUND)
#define PHOTO_BYTES  ((int)ROUND_BYTES)
#define PHOTO_STRIDE 0
#elif defined(PBL_COLOR)
#define PHOTO_BYTES  34200
#define PHOTO_STRIDE SCREEN_W
#else
#define PHOTO_BYTES  3024
#define PHOTO_STRIDE 18
#endif
#define NO_SCREEN 255
#define GREY      21

static uint8_t s_file[PHOTO_BYTES];
static uint8_t s_fb[SCREEN_H][SCREEN_W];
static bool s_photo;
static int s_out;

/* La foto come la tiene in memoria l'orologio: a 8 bit su Pebble Time 2, impacchettata sugli altri due. */
#if defined(PBL_COLOR) && !defined(PBL_ROUND)
static uint8_t s_mem[SCREEN_W * SCREEN_H];
#else
#define s_mem s_file
#endif

static bool prv_visible(int x, int y) {
  if (x < 0 || y < 0 || x >= SCREEN_W || y >= SCREEN_H) {
    return false;
  }
#if defined(PBL_ROUND)
  const int m = round_row_min_x((uint16_t)y);
  return x >= m && x <= SCREEN_W - 1 - m;
#else
  return true;
#endif
}

void __real_ui_photo_draw_full(GContext *c, GRect full);
void __wrap_ui_photo_draw_full(GContext *c, GRect full) {
  __real_ui_photo_draw_full(c, full);
#if defined(PBL_ROUND)
  uint8_t row[SCREEN_W];
  const uint8_t *src = s_file;
#endif
  for (int y = 0; y < SCREEN_H; y++) {
#if defined(PBL_ROUND)
    round_expand_row(src, row + round_row_x0((uint16_t)y), round_row_groups((uint16_t)y));
    src += round_row_bytes((uint16_t)y);
#endif
    for (int x = 0; x < SCREEN_W; x++) {
      if (!prv_visible(x, y)) {
        s_fb[y][x] = NO_SCREEN;
        continue;
      }
#if defined(PBL_ROUND)
      const uint8_t v = row[x] & 63;
#elif defined(PBL_COLOR)
      const uint8_t v = s_mem[y * SCREEN_W + x] & 63;
#else
      const uint8_t v = (s_file[y * PHOTO_STRIDE + (x >> 3)] & (0x80u >> (x & 7))) ? 63 : 0;
#endif
      s_fb[y][x] = s_photo ? v : GREY;
    }
  }
}

void __real_graphics_draw_bitmap_in_rect(GContext *c, const GBitmap *b, GRect r);
void __wrap_graphics_draw_bitmap_in_rect(GContext *c, const GBitmap *b, GRect r) {
  __real_graphics_draw_bitmap_in_rect(c, b, r);          /* controlla il ritaglio del glifo e registra la voce */
  const InkOp *op = &g_frame.op[g_frame.n - 1];
  const StripInk *s = &STRIP_INK[op->strip * 2 + op->size];
  const GRect src = gbitmap_get_bounds(b);
  const GColor *pal = gbitmap_get_palette(b);
  for (int y = 0; y < src.size.h; y++) {
    for (int x = 0; x < src.size.w; x++) {
      const int sx = src.origin.x + x;
      const int v = (s->px[y * ((s->w + 3) / 4) + sx / 4] >> (6 - 2 * (sx % 4))) & 3;
      if (!v || !(pal[v].argb >> 6)) {
        continue;
      }
      const int px = r.origin.x + x, py = r.origin.y + y;
      if (prv_visible(px, py)) {
        s_fb[py][px] = pal[v].argb & 63;
      } else {
        s_out++;
      }
    }
  }
}

static bool prv_read_photo(const char *path) {
  FILE *f = fopen(path, "rb");
  const bool ok = f && fread(s_file, 1, sizeof(s_file), f) == sizeof(s_file) && fgetc(f) == EOF;
  if (f) {
    fclose(f);
  }
#if defined(PBL_COLOR) && !defined(PBL_ROUND)
  round_expand_row(s_file, s_mem, PHOTO_BYTES / 3);      /* lo stesso passo 3 byte -> 4 pixel del raw6 */
#endif
  return ok;
}

int main(int argc, char **argv) {
  if (argc != 2) {
    fprintf(stderr, "uso: %s FOTO|- < casi\n", argv[0]);
    return 2;
  }
  setenv("LC_ALL", "C", 1);
  setenv("TZ", "UTC", 1);
  ink_init();
  s_photo = strcmp(argv[1], "-") != 0;
  if (s_photo && !prv_read_photo(argv[1])) {
    fprintf(stderr, "preview_oracle: %s non si legge o non e' di %d byte\n", argv[1], PHOTO_BYTES);
    return 2;
  }
  int h, m, layout, font, style, color, outline;
  bool open = false;
  while (scanf("%d %d %d %d %d %d %d", &h, &m, &layout, &font, &style, &color, &outline) == 7) {
    g_world = (UiWorld) {
      .set = { .schema = GAL_SETTINGS_SCHEMA, .clock_mode = GAL_CLOCK_24H, .leading_zero = GAL_LZ_ON, .interval_min = 30,
               .outline = (uint8_t)outline, .layout = (uint8_t)layout, .font = (uint8_t)font, .digit_style = (uint8_t)style,
               .text_color = (uint8_t)color, .lang = GAL_LANG_EN },
      .unob_h = SCREEN_H, .cs = PreferredContentSizeLarge, .steps = -1, .batt = { 100, false, false }, .connected = true,
      .locale = "en_US", .photo = s_photo ? s_mem : NULL, .photo_stride = PHOTO_STRIDE,
    };
    struct tm t = { .tm_year = 126, .tm_mon = 11, .tm_mday = 26, .tm_wday = 6, .tm_hour = h, .tm_min = m };
    if (open) {
      ui_time_deinit();
    }
    ui_time_init(NULL);
    open = true;
    ui_time_photo_changed();
    ui_time_tick(&t);
    s_out = 0;
    if (!ink_render() || !g_frame.full) {
      fprintf(stderr, "preview_oracle: nessun disegno a tutto schermo\n");
      return 3;
    }
    if (log_bad()) {
      fprintf(stderr, "preview_oracle: riga di errore nel log: %s\n", log_last_bad());
      return 3;
    }
    printf("case %d %d out=%d %s\n", SCREEN_W, SCREEN_H, s_out, log_last_luma());
    fwrite(s_fb, 1, sizeof(s_fb), stdout);
  }
  if (!feof(stdin)) {
    fprintf(stderr, "preview_oracle: caso scritto male\n");
    return 2;
  }
  return 0;
}
