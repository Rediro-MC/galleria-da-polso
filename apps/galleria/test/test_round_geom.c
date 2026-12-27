/* test_round_geom.c — test host di round_geom.c (nessun pebble.h, nessuna condizione di piattaforma): la maschera del cerchio
 * 260x260 del Pebble Round 2 e il formato foto 3, «raw6r» (docs/design/galleria-s21-round2.md §3). Compilato due volte: con i
 * flag degli altri test (test_round_geom) e con AddressSanitizer + UBSan (test_round_geom_asan).
 *
 * Copre: la tabella (valori non crescenti, somme, simmetria, uguale alla formula su 260 righe), gli offset di tutte le righe
 * e fuori schermo, i gruppi per riga, il rientro comune a un intervallo di righe (round_rows_inset, S22: contro il massimo
 * calcolato riga per riga, su tutti gli intervalli dentro lo schermo e su quelli a cavallo o fuori), l'espansione 3 byte ->
 * 4 pixel su tutti i valori e con byte di guardia attorno a ogni riga, round_stored_px, e il cardine fra Python e C: la stessa
 * immagine sintetica impacchettata qui e in photo_prep.py deve dare gli stessi due CRC-32. Maschera e impacchettamento di
 * confronto vengono da round_ref.h, non da src/c. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "round_geom.h"
#include "photo_codec.h"
#include "crc.h"
#include "round_ref.h"
#include "fixtures/rt_meta.h"          /* generato da photo_prep.py --fixture: RTR_LEN, RTR_CRC32, RTR_VISIBLE_CRC32 */
#if !defined(RTR_LEN) || !defined(RTR_CRC32) || !defined(RTR_VISIBLE_CRC32)
#error "fixtures/rt_meta.h senza i numeri del raw6r (RTR_*): rigenerarlo con tools/photo_prep.py --fixture"
#endif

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

/* CARDINE FRA PYTHON E C. Immagine LCG con seme 1 (round_ref.h). Gli stessi due numeri stanno nel --selftest di
 * tools/photo_prep.py, che li ricalcola in fixtures/rt_meta.h: se uno dei due lati cambia tabella, impacchettamento o ordine
 * delle righe, i CRC non tornano piu'. Il formato 3 e' permanente (D226, D227): questi due numeri NON si aggiornano, si cerca
 * l'errore. */
#define LCG_SEED         1u
#define LCG_CRC_PAYLOAD  0x05F64C73u    /* i 40.680 byte raw6r */
#define LCG_CRC_VISIBLE  0xF6AFB7CDu    /* i 53.560 pixel visibili espansi (0xC0 | indice), riga per riga da min_x a max_x */

static uint8_t g_idx[REF_PIXELS];
static uint8_t g_raw[REF_BYTES];
static uint8_t g_vis[REF_VISIBLE];

/* ---- tabella ---- */

static void test_table(void) {
  uint32_t vis = 0, sum = 0, k_sum = 0, bytes = 0, hidden = 0;
  int not_formula = 0, not_monotone = 0, not_symmetric = 0;
  uint8_t mins[ROUND_SIDE];
  for (int y = 0; y < ROUND_SIDE; y++) {
    const int m = round_row_min_x((uint16_t)y);
    mins[y] = (uint8_t)m;
    not_formula += (m != ref_min_x(y));
    not_symmetric += (m != round_row_min_x((uint16_t)(ROUND_SIDE - 1 - y)));
    if (y > 0 && y < ROUND_HALF) {
      not_monotone += (m > round_row_min_x((uint16_t)(y - 1)));
    }
    vis += (uint32_t)(ROUND_SIDE - 2 * m);
    k_sum += (uint32_t)(m / 4);
    bytes += round_row_bytes((uint16_t)y);
    hidden += (uint32_t)(2 * (m - round_row_x0((uint16_t)y)));
    sum = sum * 31u + (uint32_t)m * 1000u + (uint32_t)(ROUND_SIDE - 1 - m);
  }
  CHECK_EQ(not_formula, 0);                    /* le 260 righe della maschera letta dal firmware */
  CHECK_EQ(not_symmetric, 0);
  CHECK_EQ(not_monotone, 0);                   /* 130 valori non crescenti ... */
  CHECK_EQ(round_row_min_x(0), 113);           /* ... fra 113 ... */
  CHECK_EQ(round_row_min_x(129), 0);           /* ... e 0 */
  CHECK_EQ(round_row_min_x(112), 1);           /* le righe 113..146 sono intere */
  CHECK_EQ(round_row_min_x(113), 0);
  CHECK_EQ(round_row_min_x(146), 0);
  CHECK_EQ(round_row_min_x(147), 1);
  CHECK_EQ(vis, 53560);
  CHECK_EQ(ROUND_VISIBLE, 53560);
  CHECK_EQ(bytes, 40680);
  CHECK_EQ(ROUND_BYTES, 40680);
  CHECK_EQ(k_sum, 1670);
  CHECK_EQ(hidden, 680);                       /* pixel memorizzati e invisibili */
  CHECK_EQ(sum, 0xe9bcc000u);                  /* la somma della sonda (rnd: tab ... sum=) */
  CHECK_EQ(crc32_update(0, mins, 130), 0xF11852ABu);   /* la tabella come byte: gli stessi numeri di gen_round_table.py */
  CHECK_EQ(crc32_update(0, mins, 260), 0xF1C4DDB5u);
  /* fuori schermo: vale l'ultima riga, nessuna lettura oltre la tabella */
  CHECK_EQ(round_row_min_x(260), 113);
  CHECK_EQ(round_row_min_x(389), 113);
  CHECK_EQ(round_row_min_x(65535), 113);
}

/* Righe lette dal firmware in emulatore (S19, 24/12/2026, run_gabbro.log): dati veri, non formula. */
static void test_firmware_rows(void) {
  static const struct { uint16_t y; uint8_t min_x; } ROWS[] = {
    {   0, 113 }, {   1, 107 }, {   2, 102 }, {   3,  98 }, {   5,  90 }, {   8,  82 }, {  10,  77 }, {  15,  67 },
    {  20,  59 }, {  30,  45 }, {  40,  35 }, {  50,  26 }, {  65,  16 }, {  80,   9 }, { 100,   3 }, { 129,   0 },
    { 130,   0 }, { 180,  10 }, { 220,  36 }, { 250,  80 }, { 257, 102 }, { 259, 113 },
  };
  for (unsigned i = 0; i < sizeof(ROWS) / sizeof(ROWS[0]); i++) {
    CHECK_EQ(round_row_min_x(ROWS[i].y), ROWS[i].min_x);
  }
}

/* ---- righe memorizzate e offset ---- */

static void test_rows(void) {
  uint32_t off = 0;
  int bad_x0 = 0, bad_groups = 0, bad_bytes = 0, bad_off = 0;
  uint16_t gmin = 999, gmax = 0;
  for (int y = 0; y < ROUND_SIDE; y++) {
    const uint16_t yy = (uint16_t)y;
    const int m = round_row_min_x(yy), x0 = round_row_x0(yy), g = round_row_groups(yy);
    bad_x0 += !(x0 % 4 == 0 && x0 <= m && m - x0 <= 3);
    bad_groups += !(g * 4 == ROUND_SIDE - 2 * x0);
    bad_bytes += (round_row_bytes(yy) != g * 3);
    bad_off += (round_row_offset(yy) != off);
    off += round_row_bytes(yy);
    gmin = (uint16_t)(g < gmin ? g : gmin);
    gmax = (uint16_t)(g > gmax ? g : gmax);
  }
  CHECK_EQ(bad_x0, 0);
  CHECK_EQ(bad_groups, 0);
  CHECK_EQ(bad_bytes, 0);
  CHECK_EQ(bad_off, 0);
  CHECK_EQ(gmin, 9);                           /* righe 0 e 259: colonne 112..147, 27 byte */
  CHECK_EQ(gmax, ROUND_MAX_GROUPS);
  CHECK_EQ(round_row_x0(0), 112);
  CHECK_EQ(round_row_bytes(0), 27);
  CHECK_EQ(round_row_bytes(130), 195);

  CHECK_EQ(round_row_offset(0), 0);
  CHECK_EQ(round_row_offset(1), 27);
  CHECK_EQ(round_row_offset(130), 20340);      /* meta' esatta: le due calotte sono uguali */
  CHECK_EQ(round_row_offset(259), 40653);      /* 40.680 - 27 */
  CHECK_EQ(round_row_offset(260), 40680);
  CHECK_EQ(round_row_offset(261), 40680);
  CHECK_EQ(round_row_offset(65535), 40680);
}

/* ---- rientro comune a un intervallo di righe (S22) ---- */

#define OUT_LO  (-40)                          /* righe provate fuori dallo schermo: 40 sopra e 40 sotto */
#define OUT_HI  (REF_SIDE + 40)

static void test_rows_inset(void) {
  int ref[REF_SIDE];
  for (int y = 0; y < REF_SIDE; y++) {
    ref[y] = ref_min_x(y);                     /* dalla formula, non dalla tabella del C */
  }

  /* Tutti gli intervalli [y0, y1) con 0 <= y0 <= y1 <= 260: il risultato e' il massimo dei rientri delle righe comprese,
   * 130 se non ce ne sono. Se il massimo e' m, le colonne m e 259 - m si vedono in ogni riga e m - 1 in almeno una no. */
  int n = 0, bad = 0, bad_sym = 0;
  for (int y0 = 0; y0 <= REF_SIDE; y0++) {
    int want = -1;                             /* massimo delle righe y0 .. y1 - 1, aggiornato una riga per volta */
    for (int y1 = y0; y1 <= REF_SIDE; y1++) {
      if (y1 > y0 && ref[y1 - 1] > want) {
        want = ref[y1 - 1];
      }
      const int got = round_rows_inset((int16_t)y0, (int16_t)y1);
      n++;
      if (got != (y1 > y0 ? want : 130)) {
        if (!bad++) {
          printf("  primo intervallo sbagliato: [%d, %d) da' %d, atteso %d\n", y0, y1, got, y1 > y0 ? want : 130);
        }
      }
      /* il cerchio e' simmetrico: l'intervallo capovolto ha lo stesso rientro */
      bad_sym += (got != round_rows_inset((int16_t)(REF_SIDE - y1), (int16_t)(REF_SIDE - y0)));
    }
  }
  CHECK_EQ(n, 34191);                          /* 261 * 262 / 2 */
  CHECK_EQ(bad, 0);
  CHECK_EQ(bad_sym, 0);

  /* Estremi fuori dallo schermo, anche rovesciati (y0 > y1): contano solo le righe 0..259, e se non ne resta nessuna 130. */
  bad = bad_sym = 0;
  for (int y0 = OUT_LO; y0 <= OUT_HI; y0++) {
    int want = 130;
    for (int y1 = OUT_LO; y1 <= OUT_HI; y1++) {
      const int last = y1 - 1;
      if (last >= y0 && last >= 0 && last < REF_SIDE && (want == 130 || ref[last] > want)) {
        want = ref[last];
      }
      const int got = round_rows_inset((int16_t)y0, (int16_t)y1);
      bad += (got != want);
      bad_sym += (got != round_rows_inset((int16_t)(REF_SIDE - y1), (int16_t)(REF_SIDE - y0)));
    }
  }
  CHECK_EQ(bad, 0);
  CHECK_EQ(bad_sym, 0);

  /* gli stessi casi scritti a mano, con i limiti di int16 */
  CHECK_EQ(round_rows_inset(0, 0), 130);       /* vuoti */
  CHECK_EQ(round_rows_inset(130, 130), 130);
  CHECK_EQ(round_rows_inset(260, 260), 130);
  CHECK_EQ(round_rows_inset(100, 99), 130);
  CHECK_EQ(round_rows_inset(-20, 0), 130);     /* tutti fuori */
  CHECK_EQ(round_rows_inset(260, 300), 130);
  CHECK_EQ(round_rows_inset(INT16_MIN, INT16_MIN), 130);
  CHECK_EQ(round_rows_inset(INT16_MAX, INT16_MAX), 130);
  CHECK_EQ(round_rows_inset(INT16_MAX, INT16_MIN), 130);
  CHECK_EQ(round_rows_inset(INT16_MIN, INT16_MAX), 113);
  CHECK_EQ(round_rows_inset(0, 260), 113);
  CHECK_EQ(round_rows_inset(-5, 1), 113);      /* resta la sola riga 0 */
  CHECK_EQ(round_rows_inset(259, 400), 113);   /* resta la sola riga 259 */
  CHECK_EQ(round_rows_inset(-5, 3), 113);
  CHECK_EQ(round_rows_inset(50, 51), 26);      /* una riga: il suo min_x */
  CHECK_EQ(round_rows_inset(113, 147), 0);     /* le righe larghe 260 ... */
  CHECK_EQ(round_rows_inset(112, 147), 1);     /* ... e una in piu', sopra o sotto */
  CHECK_EQ(round_rows_inset(113, 148), 1);

  /* le righe info di docs/design/galleria-s22-round2-ora.md §3.5: rientro 0..2 da sommare ai 20 px di margine */
  CHECK_EQ(round_rows_inset(125, 147), 0);     /* «Ora in alto» */
  CHECK_EQ(round_rows_inset(123, 151), 1);     /* con il testo grande */
  CHECK_EQ(round_rows_inset(110, 132), 1);     /* «Ora in basso» */
  CHECK_EQ(round_rows_inset(106, 134), 2);     /* con il testo grande */
}

/* ---- espansione ---- */

/* Un gruppo di 4 pixel come da specifica (§3), senza passare dal codice sotto prova. */
static void pack_group(const uint8_t p[4], uint8_t b[3]) {
  b[0] = (uint8_t)(p[0] << 2 | p[1] >> 4);
  b[1] = (uint8_t)((p[1] & 15) << 4 | p[2] >> 2);
  b[2] = (uint8_t)((p[2] & 3) << 6 | p[3]);
}

/* Tutti i 64 valori in tutte e quattro le posizioni, con i vicini a 0 e a 63: nessun bit passa da un pixel all'altro. */
static void test_expand_all_values(void) {
  int bad_expand = 0, bad_stored = 0;
  for (int rest = 0; rest < 64; rest += 63) {
    for (int pos = 0; pos < 4; pos++) {
      for (int v = 0; v < 64; v++) {
        uint8_t p[4] = { (uint8_t)rest, (uint8_t)rest, (uint8_t)rest, (uint8_t)rest };
        uint8_t b[3], d[4];
        p[pos] = (uint8_t)v;
        pack_group(p, b);
        round_expand_row(b, d, 1);
        for (int k = 0; k < 4; k++) {
          bad_expand += (d[k] != (uint8_t)(0xC0 | p[k]));
          bad_stored += (round_stored_px(b, (uint16_t)k) != p[k]);
        }
      }
    }
  }
  CHECK_EQ(bad_expand, 0);
  CHECK_EQ(bad_stored, 0);

  /* gli stessi gruppi del raw6 del Time 2: una riga da 65 gruppi decodificata da photo_codec.c da' gli stessi byte */
  static uint8_t src[195], a[260], b[260];
  for (int i = 0; i < 195; i++) {
    src[i] = (uint8_t)(i * 73 + 41);
  }
  Raw6Unpacker u;
  raw6_unpack_init(&u);
  CHECK_EQ(raw6_unpack(&u, src, sizeof(src), a, sizeof(a)), 260);
  round_expand_row(src, b, ROUND_MAX_GROUPS);
  CHECK(memcmp(a, b, sizeof(a)) == 0);

  /* zero gruppi: non legge e non scrive niente */
  uint8_t one = 0x5A;
  round_expand_row(src, &one, 0);
  CHECK_EQ(one, 0x5A);
}

/* ---- la foto intera, e i due CRC condivisi con Python ---- */

#define GUARD  8
#define SENT   0x5A                            /* mai un pixel valido: alfa 01 */

static void test_photo_and_python(void) {
  ref_fill_lcg(g_idx, LCG_SEED);
  CHECK_EQ(ref_pack(g_idx, g_raw), REF_BYTES);

  uint32_t n = 0;
  int bad_px = 0, bad_stored = 0, bad_guard = 0;
  for (int y = 0; y < ROUND_SIDE; y++) {
    const uint16_t yy = (uint16_t)y;
    const uint16_t groups = round_row_groups(yy);
    const int x0 = round_row_x0(yy), m = round_row_min_x(yy);
    /* sorgente grande esattamente quanto la riga e destinazione fra due guardie, tutte e due sull'heap: con ASan anche UN byte
     * letto o scritto fuori posto ferma il test */
    uint8_t *src = malloc(3u * groups);
    uint8_t *dst = malloc(4u * groups + 2u * GUARD);
    if (!src || !dst) {
      printf("FAIL memoria\n");
      exit(1);
    }
    memcpy(src, g_raw + round_row_offset(yy), 3u * groups);
    memset(dst, SENT, 4u * groups + 2u * GUARD);
    round_expand_row(src, dst + GUARD, groups);
    for (int k = 0; k < GUARD; k++) {
      bad_guard += (dst[k] != SENT) + (dst[GUARD + 4 * groups + k] != SENT);
    }
    for (int x = x0; x < ROUND_SIDE - x0; x++) {
      const uint8_t want = g_idx[y * ROUND_SIDE + x];
      const uint8_t got = dst[GUARD + x - x0];
      bad_px += (got != (uint8_t)(0xC0 | want));
      bad_stored += (round_stored_px(src, (uint16_t)(x - x0)) != want);
      if (x >= m && x <= ROUND_SIDE - 1 - m && n < REF_VISIBLE) {
        g_vis[n++] = got;
      }
    }
    free(src);
    free(dst);
  }
  CHECK_EQ(n, ROUND_VISIBLE);
  CHECK_EQ(bad_px, 0);
  CHECK_EQ(bad_stored, 0);
  CHECK_EQ(bad_guard, 0);

  const uint32_t crc_payload = crc32_update(0, g_raw, REF_BYTES);
  const uint32_t crc_visible = crc32_update(0, g_vis, REF_VISIBLE);
  CHECK_EQ(RTR_LEN, REF_BYTES);                /* quelli scritti da Python */
  CHECK_EQ(RTR_CRC32, crc_payload);
  CHECK_EQ(RTR_VISIBLE_CRC32, crc_visible);
  CHECK_EQ(crc_payload, LCG_CRC_PAYLOAD);
  CHECK_EQ(crc_visible, LCG_CRC_VISIBLE);
  if (crc_payload != LCG_CRC_PAYLOAD || crc_visible != LCG_CRC_VISIBLE) {
    printf("*** raw6r: PYTHON E C NON CONCORDANO PIU'. payload %08X (atteso %08X), visibili %08X (atteso %08X). Non cambiare i\n"
           "*** numeri attesi: il formato 3 e' permanente, le foto gia' salvate non si leggerebbero.\n",
           (unsigned)crc_payload, LCG_CRC_PAYLOAD, (unsigned)crc_visible, LCG_CRC_VISIBLE);
  }
}

int main(void) {
  setvbuf(stdout, NULL, _IOLBF, 0);          /* anche su una pipe (CI): se il test cade, le righe FAIL sono gia' uscite */
  test_table();
  test_firmware_rows();
  test_rows();
  test_rows_inset();
  test_expand_all_values();
  test_photo_and_python();
  printf("round_geom: %d ok, %d falliti\n", g_pass, g_fail);
  return g_fail ? 1 : 0;
}
