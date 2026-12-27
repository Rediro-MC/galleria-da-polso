/* gal_chk.c — vedi gal_chk.h: i contatori e le righe di log della build di prova per la robustezza. Senza
 * GALLERIA_DEBUG_CHK questo file non contiene codice (in produzione non pesa un byte). */
#if defined(GALLERIA_DEBUG_CHK) && GALLERIA_DEBUG_CHK
#define GAL_CHK_IMPL 1               /* qui dentro le funzioni dell'SDK sono quelle vere */
#include <pebble.h>
#include "gal_chk.h"

#ifndef GALLERIA_DEBUG_FAIL
#define GALLERIA_DEBUG_FAIL 0        /* 0 = nessuna creazione negata */
#endif
#ifndef GALLERIA_DEBUG_FAIL_TO
#define GALLERIA_DEBUG_FAIL_TO GALLERIA_DEBUG_FAIL
#endif
#ifndef GALLERIA_DEBUG_FAILIO
#define GALLERIA_DEBUG_FAILIO 0
#endif

static int s_n, s_io;                /* creazioni e chiamate di ingresso/uscita contate fin qui, in tutta l'app */

void gal_chk_null(const char *fn, const char *file, int line) {
  APP_LOG(APP_LOG_LEVEL_ERROR, "NULLCHK %s %s:%d", fn, file, line);
}

bool gal_chk_fail(const char *fn, const char *file, int line) {
  s_n++;
#if GALLERIA_DEBUG_CHK >= 2
  APP_LOG(APP_LOG_LEVEL_INFO, "CHK n=%d %s %s:%d", s_n, fn, file, line);
#endif
  if (s_n < GALLERIA_DEBUG_FAIL || s_n > GALLERIA_DEBUG_FAIL_TO) {
    return false;
  }
  APP_LOG(APP_LOG_LEVEL_WARNING, "FAIL n=%d %s %s:%d", s_n, fn, file, line);
  return true;
}

bool gal_chk_failio(const char *fn, const char *file, int line) {
  s_io++;
#if GALLERIA_DEBUG_CHK >= 2
  APP_LOG(APP_LOG_LEVEL_INFO, "CHK io=%d %s %s:%d", s_io, fn, file, line);
#endif
  if (s_io != GALLERIA_DEBUG_FAILIO) {
    return false;
  }
  APP_LOG(APP_LOG_LEVEL_WARNING, "FAIL io=%d %s %s:%d", s_io, fn, file, line);
  return true;
}
#elif defined(GALLERIA_DEBUG_FAIL) || defined(GALLERIA_DEBUG_FAIL_TO) || defined(GALLERIA_DEBUG_FAILIO)
#error "GALLERIA_DEBUG_FAIL, _FAIL_TO e _FAILIO valgono solo insieme a GALLERIA_DEBUG_CHK=1 (o 2)"
#endif /* GALLERIA_DEBUG_CHK */
