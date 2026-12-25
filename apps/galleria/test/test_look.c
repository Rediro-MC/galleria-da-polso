/* test_look.c — test host di look.h (AF, D205-D206: aspetto dell'ora foto per foto), header puro: nessuno shim.
 * Esegue: make -C apps/galleria/test run-test_look
 * Copre: gli enum su cui poggia il formato, parole note (le stesse del gate in emulatore, spec AF par. 5), TUTTE le
 * 65.536 parole contro un oracolo aritmetico scritto qui senza le macro di look.h (840 valide), risoluzione campo per
 * campo contro le impostazioni generali (anche le combinazioni che l'orologio converte: LECO con «Ora grande»), parola
 * non valida = come le altre, impacchettamento e ritorno su ogni combinazione. */
#include <stdio.h>
#include <string.h>
#include "look.h"

static int g_ok, g_fail;
#define CHECK(cond) do { if (cond) { g_ok++; } else { g_fail++; printf("FAIL %s:%d: %s\n", __FILE__, __LINE__, #cond); } } while (0)
#define CHECK_EQ(a, b) do { long long _a = (long long)(a), _b = (long long)(b); if (_a == _b) { g_ok++; } else { g_fail++; printf("FAIL %s:%d: %s = %lld, atteso %s = %lld\n", __FILE__, __LINE__, #a, _a, #b, _b); } } while (0)

/* Oracolo: campi per divisione, intervalli scritti a mano dalla tabella di D206. */
static int fld(uint32_t w, uint32_t div, uint32_t mod) {
  return (int)((w / div) % mod);
}

static int oracle_valid(uint32_t w) {
  return w < 2048u && fld(w, 4, 8) <= 6 && fld(w, 32, 8) <= 4 && fld(w, 256, 8) <= 5;
}

static GalSettings mk(uint8_t layout, uint8_t font, uint8_t style, uint8_t color) {
  GalSettings s;
  memset(&s, 0, sizeof(s));
  s.schema = GAL_SETTINGS_SCHEMA;
  s.layout = layout;
  s.font = font;
  s.digit_style = style;
  s.text_color = color;
  s.outline = GAL_OUTLINE_ALWAYS;            /* resta generale: non entra in GalLook */
  return s;
}

static void check_look(GalLook l, int layout, int font, int style, int color) {
  CHECK_EQ(l.layout, layout);
  CHECK_EQ(l.font, font);
  CHECK_EQ(l.digit_style, style);
  CHECK_EQ(l.text_color, color);
}

/* I valori degli enum sono sul filo e nel persist: cambiarli cambia il senso delle parole gia' salvate. */
static void test_enums(void) {
  CHECK_EQ(GAL_LAYOUT_A, 0);
  CHECK_EQ(GAL_LAYOUT_B, 1);
  CHECK_EQ(GAL_LAYOUT_A_BOTTOM, 2);
  CHECK_EQ(GAL_LAYOUT_LAST, 2);
  CHECK_EQ(GAL_FONT_COUNT, 6);
  CHECK_EQ(GAL_STYLE_FILL_3D, 3);
  CHECK_EQ(GAL_TEXT_OXFORD, 4);
  CHECK_EQ(GAL_LOOK_NONE, 0);
  CHECK_EQ(GAL_LOOK_RESERVED, 0xF800);
  CHECK_EQ(sizeof(GalLook), 4);
}

static void test_known_words(void) {
  static const struct { uint16_t w; int8_t l, f, s, c; } K[] = {
    { 0x0000, -1, -1, -1, -1 },
    { 0x0001,  0, -1, -1, -1 },
    { 0x0003,  2, -1, -1, -1 },
    { 0x0004, -1,  0, -1, -1 },
    { 0x0006,  1,  0, -1, -1 },              /* v_b_anton */
    { 0x0013,  2,  3, -1, -1 },              /* «Ora in basso» LECO */
    { 0x0020, -1, -1,  0, -1 },
    { 0x0076,  1,  4,  2, -1 },              /* «Ora grande» Francois One trasparente 3D */
    { 0x007B,  2,  5,  2, -1 },
    { 0x008E,  1,  2,  3, -1 },              /* byte basso >= 0x80: sul filo Android e' negativo */
    { 0x0100, -1, -1, -1,  0 },              /* colore automatico SCELTO: diverso da «come le altre» */
    { 0x0400, -1, -1, -1,  3 },
    { 0x059B,  2,  5,  3,  4 },              /* tutte le voci al massimo */
  };
  for (unsigned i = 0; i < sizeof(K) / sizeof(K[0]); i++) {
    CHECK(gal_look_valid(K[i].w));
    CHECK_EQ(gal_look_pack(K[i].l, K[i].f, K[i].s, K[i].c), K[i].w);
    CHECK_EQ(GAL_LOOK_LAYOUT(K[i].w), K[i].l + 1);
    CHECK_EQ(GAL_LOOK_FONT(K[i].w), K[i].f + 1);
    CHECK_EQ(GAL_LOOK_STYLE(K[i].w), K[i].s + 1);
    CHECK_EQ(GAL_LOOK_COLOR(K[i].w), K[i].c + 1);
  }
  /* un passo oltre ogni limite */
  CHECK(!gal_look_valid(7u << 2));           /* font 7 */
  CHECK(!gal_look_valid(5u << 5));           /* stile 5, 6, 7 */
  CHECK(!gal_look_valid(6u << 5));
  CHECK(!gal_look_valid(7u << 5));
  CHECK(!gal_look_valid(6u << 8));           /* colore 6, 7 */
  CHECK(!gal_look_valid(7u << 8));
  for (int b = 11; b < 16; b++) {            /* bit riservati, da soli e con una parola buona */
    CHECK(!gal_look_valid((uint16_t)(1u << b)));
    CHECK(!gal_look_valid((uint16_t)((1u << b) | 0x0006u)));
  }
  CHECK(!gal_look_valid(0xFFFF));
}

/* Ogni parola di 16 bit: validita' e risoluzione contro l'oracolo, con due impostazioni generali agli estremi. */
static void test_all_words(void) {
  const GalSettings lo = mk(0, 0, 0, 0);
  const GalSettings hi = mk(GAL_LAYOUT_LAST, GAL_FONT_COUNT - 1, GAL_STYLE_FILL_3D, GAL_TEXT_OXFORD);
  int n_valid = 0, bad_valid = 0, bad_res = 0, bad_pack = 0;
  for (uint32_t w = 0; w < 65536u; w++) {
    const int v = oracle_valid(w);
    n_valid += v;
    if (gal_look_valid((uint16_t)w) != (v != 0)) {
      bad_valid++;
    }
    const int f[4] = { fld(w, 1, 4), fld(w, 4, 8), fld(w, 32, 8), fld(w, 256, 8) };
    for (int k = 0; k < 2; k++) {
      const GalSettings *st = k ? &hi : &lo;
      const uint8_t gen[4] = { st->layout, st->font, st->digit_style, st->text_color };
      const GalLook l = gal_look_resolve(st, (uint16_t)w);
      const uint8_t got[4] = { l.layout, l.font, l.digit_style, l.text_color };
      for (int i = 0; i < 4; i++) {
        if (got[i] != ((v && f[i]) ? f[i] - 1 : gen[i])) {
          bad_res++;
        }
      }
    }
    if (v && gal_look_pack(f[0] - 1, f[1] - 1, f[2] - 1, f[3] - 1) != w) {
      bad_pack++;
    }
  }
  CHECK_EQ(n_valid, 4 * 7 * 5 * 6);          /* 840 */
  CHECK_EQ(bad_valid, 0);
  CHECK_EQ(bad_res, 0);
  CHECK_EQ(bad_pack, 0);
}

static void test_resolve(void) {
  const GalSettings st = mk(GAL_LAYOUT_A_BOTTOM, GAL_FONT_BARLOW, GAL_STYLE_OUTLINE, GAL_TEXT_YELLOW);
  const GalSettings copy = st;
  check_look(gal_look_resolve(&st, GAL_LOOK_NONE), 2, 2, 1, 3);
  /* una voce per volta: le altre tre restano generali */
  check_look(gal_look_resolve(&st, gal_look_pack(0, -1, -1, -1)), 0, 2, 1, 3);
  check_look(gal_look_resolve(&st, gal_look_pack(-1, 0, -1, -1)), 2, 0, 1, 3);
  check_look(gal_look_resolve(&st, gal_look_pack(-1, -1, 0, -1)), 2, 2, 0, 3);
  check_look(gal_look_resolve(&st, gal_look_pack(-1, -1, -1, 0)), 2, 2, 1, 0);   /* automatico scelto per la foto */
  check_look(gal_look_resolve(&st, gal_look_pack(1, 5, 3, 4)), 1, 5, 3, 4);
  /* pura sovrapposizione: le combinazioni «impossibili» non vengono corrette qui */
  check_look(gal_look_resolve(&st, gal_look_pack(1, 3, -1, -1)), 1, 3, 1, 3);    /* «Ora grande» + LECO */
  /* la voce uguale alla generale e' comunque una scelta: non segue piu' le generali */
  {
    const uint16_t w = gal_look_pack(2, 2, 1, 3);
    CHECK(w != GAL_LOOK_NONE);
    const GalSettings other = mk(0, 0, 0, 0);
    check_look(gal_look_resolve(&other, w), 2, 2, 1, 3);
  }
  /* parola non valida: come le altre per INTERO, anche se tre campi su quattro sarebbero buoni */
  check_look(gal_look_resolve(&st, (uint16_t)(gal_look_pack(1, 5, 3, 0) | 0x0800u)), 2, 2, 1, 3);
  check_look(gal_look_resolve(&st, (uint16_t)(gal_look_pack(1, 5, 3, -1) | (6u << 8))), 2, 2, 1, 3);
  check_look(gal_look_resolve(&st, 0xFFFF), 2, 2, 1, 3);
  CHECK(memcmp(&copy, &st, sizeof(st)) == 0);
}

/* pack -> valida -> campi, su ogni combinazione ammessa; parole tutte diverse fra loro. */
static void test_pack(void) {
  static uint8_t seen[2048];
  int bad = 0, dup = 0, n = 0;
  for (int l = -1; l <= 2; l++) {
    for (int f = -1; f <= 5; f++) {
      for (int s = -1; s <= 3; s++) {
        for (int c = -1; c <= 4; c++) {
          const uint16_t w = gal_look_pack(l, f, s, c);
          n++;
          if (!oracle_valid(w) || w != (uint32_t)((l + 1) + (f + 1) * 4 + (s + 1) * 32 + (c + 1) * 256)) {
            bad++;
            continue;
          }
          dup += seen[w];
          seen[w] = 1;
        }
      }
    }
  }
  CHECK_EQ(n, 840);
  CHECK_EQ(bad, 0);
  CHECK_EQ(dup, 0);
  /* pack non controlla gli intervalli: un valore fuori tabella da' una parola che gal_look_valid rifiuta */
  CHECK(!gal_look_valid(gal_look_pack(-1, 6, -1, -1)));
  CHECK(!gal_look_valid(gal_look_pack(-1, -1, 4, -1)));
  CHECK(!gal_look_valid(gal_look_pack(-1, -1, -1, 5)));
}

int main(void) {
  test_enums();
  test_known_words();
  test_all_words();
  test_resolve();
  test_pack();
  printf("look: %d ok, %d falliti\n", g_ok, g_fail);
  return g_fail ? 1 : 0;
}
