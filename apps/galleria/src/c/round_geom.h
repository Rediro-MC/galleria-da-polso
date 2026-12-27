/* round_geom.h — geometria dello schermo rotondo 260×260 (Pebble Round 2) e formato foto 3, «raw6r»
 * (docs/design/galleria-s21-round2.md §3). Modulo PURO: nessun pebble.h, solo tipi a larghezza fissa
 * (test host in test/test_round_geom.c). Si compila per ogni piattaforma; lo usano solo i file sotto
 * #if defined(PBL_ROUND), quindi sugli schermi rettangolari il linker lo scarta per intero.
 *
 * La maschera. Su uno schermo rotondo la riga y mostra solo le colonne min_x(y)..max_x(y). La tabella di
 * Galleria (round_table.h, generata da tools/gen_round_table.py) è quella del firmware, letta riga per riga:
 * simmetrica in orizzontale (max_x = 259 − min_x) e in verticale (riga y = riga 259 − y), 53.560 pixel
 * visibili. È NOSTRA e non cambia più: le foto salvate sull'orologio e sul telefono la danno per buona.
 *
 * raw6r. Della riga y si memorizzano le colonne da x0 = min_x arrotondato in giù a un multiplo di 4 fino a
 * 260 − x0 (escluso): (260 − 2·x0) / 4 gruppi da 4 pixel, 3 byte per gruppo come nel raw6 (photo_codec.h:
 * primo pixel nei bit alti, ogni pixel è l'indice a 6 bit rrggbb). Le righe stanno una dopo l'altra, senza
 * intestazioni: 40.680 byte, 54.240 pixel di cui 680 fuori dal cerchio (al più 3 per lato: chi codifica ci mette
 * il valore vero del dithering, fatto sull'intero quadrato, perché entrano nel CRC; chi disegna non li mostra mai).
 * Sull'orologio la foto resta così, impacchettata, anche in RAM: si espande a 8 bit una riga per volta mentre la
 * si disegna (ui_photo_rnd.c). */
#ifndef GALLERIA_ROUND_GEOM_H
#define GALLERIA_ROUND_GEOM_H

#include <stdint.h>

#define ROUND_SIDE        260       /* lato dello schermo */
#define ROUND_HALF        130       /* righe della tabella: la riga y ≥ 130 è la riga 259 − y */
#define ROUND_BYTES       40680u    /* byte di una foto raw6r */
#define ROUND_VISIBLE     53560u    /* pixel visibili */
#define ROUND_MAX_GROUPS  65        /* gruppi della riga più larga (x0 = 0) */

/* Prima colonna visibile della riga y; l'ultima è ROUND_SIDE − 1 − min_x. y ≥ ROUND_SIDE vale come l'ultima riga. */
uint8_t round_row_min_x(uint16_t y);

/* Prima colonna MEMORIZZATA della riga y: min_x arrotondato in giù a un multiplo di 4 (0..112). */
static inline uint8_t round_row_x0(uint16_t y) {
  return (uint8_t)(round_row_min_x(y) & 0xFCu);
}

/* Gruppi da 4 pixel memorizzati per la riga y (9..65): le colonne x0 .. ROUND_SIDE − x0 − 1. */
static inline uint8_t round_row_groups(uint16_t y) {
  return (uint8_t)((ROUND_SIDE - 2 * (uint16_t)round_row_x0(y)) / 4);
}

/* Byte della riga y dentro la foto (27..195). */
static inline uint16_t round_row_bytes(uint16_t y) {
  return (uint16_t)(3u * round_row_groups(y));
}

/* Rientro comune alle righe [y0, y1): il più grande min_x fra quelle righe. Le colonne visibili in TUTTE sono
 * rientro .. ROUND_SIDE − 1 − rientro (S22: dove stanno le cifre, la riga info, AM/PM). Le righe fuori dallo schermo
 * non contano; un intervallo vuoto, o tutto fuori, dà ROUND_HALF (nessuna colonna). Costo fisso: il cerchio si
 * stringe allontanandosi dal centro, quindi il massimo sta a uno dei due estremi dell'intervallo. */
uint8_t round_rows_inset(int16_t y0, int16_t y1);

/* Byte che precedono la riga y dentro la foto: 0 per y = 0, ROUND_BYTES per y ≥ ROUND_SIDE. Somma le righe
 * precedenti (al più 260 passi): si chiama una volta per disegno o per calcolo, poi si avanza riga per riga. */
uint32_t round_row_offset(uint16_t y);

/* Espande `groups` gruppi: 3 byte → 4 byte GColor8 opachi (0xC0 | indice). src e dst non si sovrappongono. */
void round_expand_row(const uint8_t *src, uint8_t *dst, uint16_t groups);

/* Indice a 6 bit del pixel numero i (da 0, a partire da x0) di una riga memorizzata. */
static inline uint8_t round_stored_px(const uint8_t *row, uint16_t i) {
  const uint8_t *b = row + (uint16_t)(i >> 2) * 3u;
  switch (i & 3u) {
    case 0:  return (uint8_t)(b[0] >> 2);
    case 1:  return (uint8_t)(((b[0] & 3u) << 4) | (b[1] >> 4));
    case 2:  return (uint8_t)(((b[1] & 15u) << 2) | (b[2] >> 6));
    default: return (uint8_t)(b[2] & 63u);
  }
}

#endif /* GALLERIA_ROUND_GEOM_H */
