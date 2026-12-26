/* test_luma_round.c — test host di luma_compute_raw6r (luma.c con -DPBL_ROUND, S21/D230): il colore automatico del testo sullo
 * schermo rotondo. La regola e' quella del Time 2 (Y da LUMA_SUN, soglie 77/25/46, isteresi 10, alone a >= 15 %, D140), contata
 * SOLO sui pixel dentro il cerchio, una riga su due da band.y e una colonna su due da band.x.
 * test_luma.c resta la prova di luma_compute_8bit/_1bit; qui il confronto e' con un conto ingenuo scritto dalla specifica
 * (naive) e con la maschera di round_ref.h: niente di cio' che si prova entra nel risultato atteso. */
#include <stdio.h>
#include <string.h>
#include "luma.h"
#include "round_geom.h"
#include "round_ref.h"

static int g_fail, g_pass;

#define CHECK(cond) do { \
    if (cond) { g_pass++; } \
    else { g_fail++; printf("FAIL %s:%d: %s\n", __FILE__, __LINE__, #cond); } \
  } while (0)
#define CHECK_EQ(a, b) do { \
    const long long _a = (long long)(a), _b = (long long)(b); \
    if (_a == _b) { g_pass++; } \
    else { g_fail++; printf("FAIL %s:%d: %s = %lld, atteso %s = %lld\n", __FILE__, __LINE__, #a, _a, #b, _b); } \
  } while (0)

/* indici con una Y nota (test_luma.c) */
#define I_BLK    0     /* Y 0: ostile al nero */
#define I_WHT   63     /* Y 255: ostile al bianco */
#define I_MID    7     /* Y 49: neutro */
#define I_DGRAY 21     /* Y 23: ostile al nero */

static uint8_t g_idx[REF_PIXELS];
static uint8_t g_raw[REF_BYTES];
static int     g_min[REF_SIDE];                /* ref_min_x precalcolata */

static void pack(void) {
  CHECK_EQ(ref_pack(g_idx, g_raw), REF_BYTES);
}

static void put(int x, int y, uint8_t v) {
  g_idx[y * REF_SIDE + x] = v;
}

/* ---- conto ingenuo ---- */

static uint32_t naive(LumaRect b, LumaResult *r) {
  uint32_t n = 0, sum = 0, bright = 0, dark = 0;
  for (int32_t y = b.y; y < (int32_t)b.y + b.h && y < REF_SIDE; y += 2) {
    for (int32_t x = b.x; x < (int32_t)b.x + b.w && x < REF_SIDE; x += 2) {
      if (x < g_min[y] || x > REF_SIDE - 1 - g_min[y]) {
        continue;                              /* fuori dal cerchio: come se non ci fosse */
      }
      const uint8_t l = LUMA_SUN[g_idx[y * REF_SIDE + x]];
      n++;
      sum += l;
      bright += l > 77;
      dark += l < 25;
    }
  }
  if (n == 0) {
    r->bad_pct = 0;
    r->halo = false;
    return 0;
  }
  const uint32_t bw = bright * 100 / n, bb = dark * 100 / n, mean = sum / n;
  const bool want = bw != bb ? bw < bb : mean < 46;
  if (!r->valid) {
    r->white = want;
  } else if (want != r->white && (r->white ? bw : bb) >= (want ? bw : bb) + 10) {
    r->white = want;
  }
  r->valid = true;
  r->bad_white = (uint8_t)bw;
  r->bad_black = (uint8_t)bb;
  r->mean = (uint8_t)mean;
  r->bad_pct = (uint8_t)(r->white ? bw : bb);
  r->halo = r->bad_pct >= 15;
  return n;
}

static bool same(const LumaResult *a, const LumaResult *b) {
  return a->valid == b->valid && a->white == b->white && a->halo == b->halo && a->bad_pct == b->bad_pct
      && a->bad_white == b->bad_white && a->bad_black == b->bad_black && a->mean == b->mean;
}

/* Stato di partenza: 0 a freddo, 1 testo bianco, 2 testo nero (isteresi); gli altri campi sporchi, per vedere chi non viene scritto. */
static LumaResult start(int st) {
  LumaResult r;
  luma_reset(&r);
  if (st) {
    r = (LumaResult) { .valid = true, .white = st == 1, .halo = true, .bad_pct = 99, .bad_white = 98, .bad_black = 97, .mean = 96 };
  }
  return r;
}

static void compare(LumaRect b, const char *what) {
  for (int st = 0; st < 3; st++) {
    LumaResult got = start(st), want = start(st);
    (void)naive(b, &want);
    luma_compute_raw6r(g_raw, b, &got);
    if (same(&got, &want)) {
      g_pass++;
    } else {
      g_fail++;
      printf("FAIL %s, fascia {%d,%d,%d,%d}, stato %d: valid=%d white=%d halo=%d bad=%u bw=%u bb=%u mean=%u, atteso "
             "valid=%d white=%d halo=%d bad=%u bw=%u bb=%u mean=%u\n", what, b.x, b.y, b.w, b.h, st,
             got.valid, got.white, got.halo, got.bad_pct, got.bad_white, got.bad_black, got.mean,
             want.valid, want.white, want.halo, want.bad_pct, want.bad_white, want.bad_black, want.mean);
    }
  }
}

/* ---- un pixel per volta: quali si vedono, e da quale byte vengono ---- */

static void test_every_pixel(void) {
  ref_fill_lcg(g_idx, 1);
  pack();
  int bad_visible = 0, bad_value = 0;
  uint32_t seen = 0;
  for (int y = 0; y < REF_SIDE; y++) {
    for (int x = 0; x < REF_SIDE; x++) {
      LumaResult r = start(0);
      luma_compute_raw6r(g_raw, (LumaRect) { (int16_t)x, (int16_t)y, 1, 1 }, &r);
      const bool vis = ref_visible(x, y);
      bad_visible += (r.valid != vis);
      bad_value += (vis && r.mean != LUMA_SUN[g_idx[y * REF_SIDE + x]]);
      seen += r.valid;
    }
  }
  CHECK_EQ(bad_visible, 0);                    /* conta un pixel se e solo se e' dentro il cerchio */
  CHECK_EQ(bad_value, 0);                      /* e legge proprio quello */
  CHECK_EQ(seen, 53560);
}

/* ---- parita' di righe e colonne ---- */

static void test_parity(void) {
  LumaResult r;
  /* Riga 0: colonne visibili 113..146 (34), 17 per parita'. Bianche le sole dispari. */
  memset(g_idx, I_BLK, sizeof(g_idx));
  for (int x = 113; x <= 146; x += 2) {
    put(x, 0, I_WHT);
  }
  pack();
  r = start(0);
  luma_compute_raw6r(g_raw, (LumaRect) { 0, 0, 260, 1 }, &r);     /* da 0: pari, la prima visibile e' la 114, non la 113 */
  CHECK(r.valid && r.white && r.bad_white == 0 && r.bad_black == 100 && r.mean == 0);
  r = start(0);
  luma_compute_raw6r(g_raw, (LumaRect) { 1, 0, 259, 1 }, &r);     /* da 1: dispari, la prima e' la 113 */
  CHECK(r.valid && !r.white && r.bad_white == 100 && r.bad_black == 0 && r.mean == 255);
  r = start(0);
  luma_compute_raw6r(g_raw, (LumaRect) { 112, 0, 2, 1 }, &r);     /* solo la 112: memorizzata ma invisibile */
  CHECK(!r.valid);
  r = start(0);
  luma_compute_raw6r(g_raw, (LumaRect) { 112, 0, 3, 1 }, &r);     /* 112 e 114 */
  CHECK(r.valid && r.mean == 0);
  r = start(0);
  luma_compute_raw6r(g_raw, (LumaRect) { 146, 0, 114, 1 }, &r);   /* 146, l'ultima visibile, poi fuori */
  CHECK(r.valid && r.mean == 0);
  r = start(0);
  luma_compute_raw6r(g_raw, (LumaRect) { 147, 0, 113, 1 }, &r);
  CHECK(!r.valid);

  /* Righe 120 e 122 bianche, 121 nera: da 120 si leggono 120 e 122, da 121 solo la 121 e la 123. */
  memset(g_idx, I_BLK, sizeof(g_idx));
  memset(g_idx + 120 * REF_SIDE, I_WHT, REF_SIDE);
  memset(g_idx + 122 * REF_SIDE, I_WHT, REF_SIDE);
  pack();
  r = start(0);
  luma_compute_raw6r(g_raw, (LumaRect) { 0, 120, 260, 4 }, &r);
  CHECK(!r.white && r.bad_white == 100 && r.bad_black == 0);
  r = start(0);
  luma_compute_raw6r(g_raw, (LumaRect) { 0, 121, 260, 4 }, &r);
  CHECK(r.white && r.bad_white == 0 && r.bad_black == 100);
  r = start(0);
  luma_compute_raw6r(g_raw, (LumaRect) { 0, 119, 260, 2 }, &r);   /* la 119 e mai la 120 */
  CHECK(r.bad_white == 0);
}

/* ---- solo cio' che si vede ---- */

static void test_only_visible(void) {
  /* Fuori dal cerchio tutto bianco, dentro tutto nero: il bianco non deve pesare, nemmeno i 680 pixel memorizzati. */
  for (int y = 0; y < REF_SIDE; y++) {
    for (int x = 0; x < REF_SIDE; x++) {
      put(x, y, ref_visible(x, y) ? I_BLK : I_WHT);
    }
  }
  pack();
  for (int o = 0; o < 4; o++) {                /* le quattro parita' di partenza */
    LumaResult r = start(0);
    luma_compute_raw6r(g_raw, (LumaRect) { (int16_t)(o & 1), (int16_t)(o >> 1), 260, 260 }, &r);
    CHECK(r.valid && r.white && r.bad_white == 0 && r.bad_black == 100 && r.mean == 0 && r.bad_pct == 0 && !r.halo);
  }
  /* e il contrario */
  for (uint32_t i = 0; i < REF_PIXELS; i++) {
    g_idx[i] = g_idx[i] ? I_BLK : I_WHT;
  }
  pack();
  LumaResult r = start(0);
  luma_compute_raw6r(g_raw, (LumaRect) { 0, 0, 260, 260 }, &r);
  CHECK(r.valid && !r.white && r.bad_white == 100 && r.bad_black == 0 && r.mean == 255 && r.bad_pct == 0 && !r.halo);
}

/* ---- fasce vuote, fuori schermo, argomenti mancanti ---- */

static void test_empty_and_outside(void) {
  ref_fill_lcg(g_idx, 5);
  pack();
  static const LumaRect EMPTY[] = {
    { 0, 0, 0, 0 }, { 0, 0, 260, 0 }, { 0, 0, 0, 260 }, { 0, 0, 260, -1 }, { 0, 0, -1, 260 },
    { -2, 0, 260, 260 }, { 0, -2, 260, 260 },                       /* origine negativa: tocca al chiamante, qui vale vuota */
    { 260, 0, 10, 260 }, { 0, 260, 260, 10 }, { 32767, 32767, 1, 1 },  /* tutta oltre lo schermo */
    { 0, 0, 40, 3 }, { 0, 0, 113, 1 }, { 147, 0, 113, 1 }, { 0, 257, 40, 3 }, { 200, 0, 60, 10 },   /* angoli fuori dal cerchio */
  };
  for (unsigned i = 0; i < sizeof(EMPTY) / sizeof(EMPTY[0]); i++) {
    for (int st = 0; st < 3; st++) {
      const LumaResult before = start(st);
      LumaResult r = before;
      luma_compute_raw6r(g_raw, EMPTY[i], &r);
      /* r invariato, salvo bad_pct e halo a zero */
      const bool ok = r.valid == before.valid && r.white == before.white && r.bad_white == before.bad_white
                   && r.bad_black == before.bad_black && r.mean == before.mean && r.bad_pct == 0 && !r.halo;
      if (!ok) {
        printf("fascia vuota %u, stato %d\n", i, st);
      }
      CHECK(ok);
    }
  }
  LumaResult r = start(1);
  luma_compute_raw6r(NULL, (LumaRect) { 0, 0, 260, 106 }, &r);      /* niente foto in RAM */
  CHECK(r.valid && r.white && r.bad_pct == 0 && !r.halo);
  luma_compute_raw6r(g_raw, (LumaRect) { 0, 0, 260, 106 }, NULL);   /* non deve cadere */

  /* una fascia che esce dallo schermo vale come quella ritagliata */
  static const LumaRect OUT[][2] = {
    { { 0, 200, 260, 100 }, { 0, 200, 260, 60 } }, { { 0, 154, 260, 32767 }, { 0, 154, 260, 106 } },
    { { 101, 0, 32767, 260 }, { 101, 0, 159, 260 } }, { { 0, 259, 260, 9 }, { 0, 259, 260, 1 } },
  };
  for (unsigned i = 0; i < sizeof(OUT) / sizeof(OUT[0]); i++) {
    LumaResult a = start(0), b = start(0);
    luma_compute_raw6r(g_raw, OUT[i][0], &a);
    luma_compute_raw6r(g_raw, OUT[i][1], &b);
    CHECK(a.valid && same(&a, &b));
    compare(OUT[i][0], "fuori schermo");
  }
}

/* ---- alone al 15 % esatto e isteresi ---- */

/* Riga 130 (intera), 100 campioni nelle colonne pari 0..198: `white` bianchi, poi `black` neri, il resto neutro. */
static const LumaRect ROW100 = { 0, 130, 200, 1 };
static void row100(int white, int black) {
  memset(g_idx, I_MID, sizeof(g_idx));
  for (int i = 0; i < 100; i++) {
    put(2 * i, 130, i < white ? I_WHT : (i < white + black ? I_BLK : I_MID));
  }
  pack();
}

static void test_halo_threshold(void) {
  static const struct { int white, black; bool text_white, halo; } T[] = {
    { 14, 80, true,  false }, { 15, 80, true,  true  }, { 16, 80, true,  true  },
    { 80, 14, false, false }, { 80, 15, false, true  }, { 80, 16, false, true  },
    {  0, 100, true, false }, { 100, 0, false, false },
  };
  for (unsigned i = 0; i < sizeof(T) / sizeof(T[0]); i++) {
    row100(T[i].white, T[i].black);
    LumaResult r = start(0);
    luma_compute_raw6r(g_raw, ROW100, &r);
    CHECK_EQ(r.white, T[i].text_white);
    CHECK_EQ(r.bad_white, T[i].white);
    CHECK_EQ(r.bad_black, T[i].black);
    CHECK_EQ(r.bad_pct, T[i].text_white ? T[i].white : T[i].black);
    CHECK_EQ(r.halo, T[i].halo);
    compare(ROW100, "alone");
  }
}

static void test_hysteresis(void) {
  static const struct { int white, black; int st; bool text_white; } T[] = {
    { 49, 40, 1, true  },   /* il nero sarebbe meglio di 9 punti: resta bianco */
    { 50, 40, 1, false },   /* di 10: cambia */
    { 50, 40, 0, false },   /* a freddo vince il migliore, senza margine */
    { 41, 40, 0, false },
    { 40, 49, 2, false },   /* lo stesso, partendo dal nero */
    { 40, 50, 2, true  },
    { 40, 41, 0, true  },
    { 40, 40, 1, true  }, { 40, 40, 2, false },   /* parita': con uno stato non cambia */
  };
  for (unsigned i = 0; i < sizeof(T) / sizeof(T[0]); i++) {
    row100(T[i].white, T[i].black);
    LumaResult r = start(T[i].st);
    luma_compute_raw6r(g_raw, ROW100, &r);
    if (r.white != T[i].text_white) {
      printf("isteresi, caso %u\n", i);
    }
    CHECK(r.valid && r.white == T[i].text_white);
    compare(ROW100, "isteresi");
  }
  /* parita' a freddo: decide la media (46). Tutto neutro (Y 49) -> nero; tutto Y 42 -> bianco. */
  row100(0, 0);
  LumaResult r = start(0);
  luma_compute_raw6r(g_raw, ROW100, &r);
  CHECK(!r.white && r.mean == 49);
  memset(g_idx, 37, sizeof(g_idx));
  pack();
  r = start(0);
  luma_compute_raw6r(g_raw, ROW100, &r);
  CHECK(r.white && r.mean == 42);
}

/* ---- confronto a tappeto con il conto ingenuo, e con luma_compute_8bit dove le righe sono intere ---- */

static void test_against_naive(void) {
  static const LumaRect BANDS[] = {
    { 0, 0, 260, 106 }, { 0, 0, 260, 110 }, { 0, 154, 260, 106 }, { 0, 150, 260, 110 },   /* le fasce di oggi (geometria del Time 2) */
    { 0, 118, 260, 142 }, { 0, 95, 260, 106 },                                             /* «Ora grande», Quick View */
    { 0, 0, 260, 147 }, { 0, 113, 260, 147 }, { 0, 0, 260, 260 }, { 1, 1, 259, 259 },
    { 0, 1, 260, 105 }, { 1, 0, 259, 106 }, { 3, 7, 101, 33 }, { 130, 130, 1, 1 }, { 0, 0, 260, 1 }, { 0, 259, 260, 1 },
    { 0, 0, 114, 1 }, { 0, 0, 115, 1 }, { 113, 0, 1, 1 }, { 250, 0, 10, 260 }, { 0, 0, 10, 260 }, { 0, 112, 260, 2 },
  };
  for (int img = 0; img < 5; img++) {
    ref_fill_lcg(g_idx, 7u + (uint32_t)img);
    for (int y = 0; y < REF_SIDE; y++) {
      for (int x = 0; x < REF_SIDE; x++) {
        uint8_t *p = &g_idx[y * REF_SIDE + x];
        switch (img) {
          case 1:  *p &= 0x15; break;                                       /* scura */
          case 2:  *p |= 0x2A; break;                                       /* chiara */
          case 3:  *p = (y < 130) ? I_BLK : I_WHT; break;                   /* meta' e meta' */
          case 4:  *p = ((x + y) & 8) ? I_DGRAY : (uint8_t)(*p & 0x3F); break;
          default: break;                                                   /* rumore */
        }
      }
    }
    pack();
    for (unsigned k = 0; k < sizeof(BANDS) / sizeof(BANDS[0]); k++) {
      compare(BANDS[k], "conto ingenuo");
    }
    /* righe 113..146, intere: raw6r e 8 bit del Time 2 devono decidere allo stesso modo sugli stessi pixel */
    for (int st = 0; st < 3; st++) {
      LumaResult a = start(st), b = start(st);
      luma_compute_raw6r(g_raw, (LumaRect) { 0, 113, 260, 34 }, &a);
      luma_compute_8bit(g_idx, REF_SIDE, (LumaRect) { 0, 113, 260, 34 }, &b);
      CHECK(same(&a, &b));
    }
  }
}

int main(void) {
  setvbuf(stdout, NULL, _IOLBF, 0);          /* anche su una pipe (CI): se il test cade, le righe FAIL sono gia' uscite */
  for (int y = 0; y < REF_SIDE; y++) {
    g_min[y] = ref_min_x(y);
  }
  test_every_pixel();
  test_parity();
  test_only_visible();
  test_empty_and_outside();
  test_halo_threshold();
  test_hysteresis();
  test_against_naive();
  printf("luma_round: %d ok, %d falliti\n", g_pass, g_fail);
  return g_fail ? 1 : 0;
}
