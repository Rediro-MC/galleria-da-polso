/* look.h — aspetto dell'ora di UNA foto (AF, D205–D206: docs/design/galleria-af-aspetto-per-foto.md).
 * Header PURO (nessun pebble.h): lo usano storage/sync_proto/model/ui_time e i test host.
 *
 * Ogni foto può avere le SUE Disposizione, Font, Stile cifre e Colore dell'ora, voce per voce; una voce non scelta
 * vale «come le altre», cioè l'impostazione generale (GalSettings). L'aspetto di una foto è una parola di 16 bit
 * (GalSlotMeta.look nel manifest, 12 parole little endian nelle tuple LOOKS del protocollo):
 *
 *   bit  0–1   layout + 1        0 = come le altre, 1 «Ora in alto», 2 «Ora grande», 3 «Ora in basso»
 *   bit  2–4   font + 1          0 = come le altre, 1..6 = GalFont 0..5
 *   bit  5–7   digit_style + 1   0 = come le altre, 1..4 = GalDigitStyle 0..3
 *   bit  8–10  text_color + 1    0 = come le altre, 1..5 = GalTextColor 0..4 (1 = automatico, scelto per questa foto)
 *   bit 11–15  riservati: DEVONO essere 0 (una parola con questi bit accesi non è valida)
 *
 * 0 = nessuna scelta: è il valore di ogni record scritto fino alla 1.2.0. Il Bordo di contrasto resta generale.
 * La risoluzione è una pura sovrapposizione campo per campo: le combinazioni che l'orologio non sa disegnare
 * restano trattate dove lo erano già (LECO con «Ora grande» → Anton, LECO senza stile: ui_time.c; sul Duo stili 3D
 * piatti e giallo/blu → bianco/nero). */
#ifndef GALLERIA_LOOK_H
#define GALLERIA_LOOK_H

#include <stdbool.h>
#include <stdint.h>
#include "settings.h"

#define GAL_LOOK_NONE      0u                       /* come le altre, per tutte e quattro le voci */
#define GAL_LOOK_RESERVED  0xF800u                  /* bit 11–15 */

#define GAL_LOOK_LAYOUT(w) ((uint8_t)((w) & 0x3u))            /* campi GREZZI: 0 = come le altre, altrimenti valore + 1 */
#define GAL_LOOK_FONT(w)   ((uint8_t)(((w) >> 2) & 0x7u))
#define GAL_LOOK_STYLE(w)  ((uint8_t)(((w) >> 5) & 0x7u))
#define GAL_LOOK_COLOR(w)  ((uint8_t)(((w) >> 8) & 0x7u))

/* Il campo layout ha 2 bit e 4 valori (come le altre + 3 disposizioni): con una quarta disposizione non basta più. */
_Static_assert(GAL_LAYOUT_LAST == 2, "look.h: il campo layout ha 2 bit (come le altre + 3 disposizioni)");
_Static_assert(GAL_FONT_COUNT <= 7 && GAL_STYLE_FILL_3D <= 6 && GAL_TEXT_OXFORD <= 6, "look.h: campi da 3 bit");

/* Aspetto EFFETTIVO: i valori veri delle quattro voci (enum di settings.h), dopo la risoluzione. */
typedef struct {
  uint8_t layout;        /* GalLayout */
  uint8_t font;          /* GalFont */
  uint8_t digit_style;   /* GalDigitStyle */
  uint8_t text_color;    /* GalTextColor */
} GalLook;

/* Parola valida (D206): riservati a 0 e ogni campo nel suo intervallo (il layout, 2 bit, lo è sempre). */
static inline bool gal_look_valid(uint16_t w) {
  return (w & GAL_LOOK_RESERVED) == 0
      && GAL_LOOK_FONT(w) <= GAL_FONT_COUNT
      && GAL_LOOK_STYLE(w) <= GAL_STYLE_FILL_3D + 1
      && GAL_LOOK_COLOR(w) <= GAL_TEXT_OXFORD + 1;
}

/* Aspetto effettivo = impostazioni generali, con sopra le voci che la foto ha scelto. Una parola non valida vale
 * «come le altre» (difesa: storage e sync_proto le scartano prima). st non NULL. */
static inline GalLook gal_look_resolve(const GalSettings *st, uint16_t w) {
  GalLook l = { st->layout, st->font, st->digit_style, st->text_color };
  if (w != GAL_LOOK_NONE && gal_look_valid(w)) {
    if (GAL_LOOK_LAYOUT(w)) {
      l.layout = (uint8_t)(GAL_LOOK_LAYOUT(w) - 1);
    }
    if (GAL_LOOK_FONT(w)) {
      l.font = (uint8_t)(GAL_LOOK_FONT(w) - 1);
    }
    if (GAL_LOOK_STYLE(w)) {
      l.digit_style = (uint8_t)(GAL_LOOK_STYLE(w) - 1);
    }
    if (GAL_LOOK_COLOR(w)) {
      l.text_color = (uint8_t)(GAL_LOOK_COLOR(w) - 1);
    }
  }
  return l;
}

/* Costruisce una parola: ogni argomento è −1 (come le altre) o il valore dell'impostazione. Per i test e per gli
 * hook di debug; non controlla gli intervalli (gal_look_valid sul risultato). */
static inline uint16_t gal_look_pack(int layout, int font, int digit_style, int text_color) {
  return (uint16_t)((unsigned)((layout + 1) & 0x3) | ((unsigned)((font + 1) & 0x7) << 2)
                  | ((unsigned)((digit_style + 1) & 0x7) << 5) | ((unsigned)((text_color + 1) & 0x7) << 8));
}

#endif /* GALLERIA_LOOK_H */
