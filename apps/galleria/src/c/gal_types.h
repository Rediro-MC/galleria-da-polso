/* gal_types.h — tipi PERSISTITI condivisi da storage.c, rotation.c, model.c e dai test host
 * (docs/design/galleria.md §4.1–4.2). Header PURO: nessun pebble.h, solo tipi a larghezza fissa.
 * Le struct sono packed e le loro dimensioni sono fissate da _Static_assert: cambiano solo con un
 * nuovo GAL_SCHEMA (versione futura letta da un'app vecchia → reset, mai crash). */
#ifndef GALLERIA_GAL_TYPES_H
#define GALLERIA_GAL_TYPES_H

#include <stdint.h>
#include "settings.h"     /* GalSettings vive nel manifest (schema 2, revisione perf 04/09/2026) */

#define GAL_MAX_SLOTS       12
#define GAL_KEYS_PER_SLOT   256          /* chiavi riservate per slot (64 KiB − 1 max per foto: length è un uint16, AF) */
#define GAL_CHUNK_BYTES     256          /* PERSIST_DATA_MAX_LENGTH: 1 chunk = 1 chiave */
#define GAL_KEY_SCHEMA      0            /* int32: GAL_SCHEMA */
#define GAL_KEY_MANIFEST    1            /* GalManifest, scritto PER ULTIMO dopo i chunk */
#define GAL_KEY_ROTSTATE    2            /* schema 1: GalRotState (solo migrazione, mai più scritta) */
#define GAL_KEY_SETTINGS    10           /* schema 1: GalSettings (solo migrazione, mai più scritta) */
#define GAL_KEY_CHUNK(k, i) (1000u + (uint32_t)(k) * GAL_KEYS_PER_SLOT + (uint32_t)(i))
#define GAL_MAGIC           0x314C4147u  /* "GAL1" letto little-endian */
#define GAL_SCHEMA          2            /* 2: impostazioni e shake dentro il manifest (un solo record) */
#define GAL_SCHEMA_LOOKS    3            /* AF (D207): lo STESSO record del 2, ma almeno una foto ha un aspetto suo
                                            (GalSlotMeta.look ≠ 0). Vale solo per manifest.schema, ricalcolato a ogni
                                            scrittura dal contenuto; la chiave 0 resta GAL_SCHEMA */
#define GAL_SLOT_NONE       0xFFu        /* nessuno slot / fine di order[] */
#define GAL_MIN_QUOTA       1048576u     /* persist_get_max_size() minima per l'album (1 MiB) */
#define GAL_LOOKS_BYTES     (GAL_MAX_SLOTS * 2)   /* AF: 12 parole look little endian (tuple LOOKS, storage_set_looks) */

enum { GAL_SLOT_EMPTY = 0, GAL_SLOT_VALID = 1 };

typedef struct __attribute__((packed)) {
  uint8_t  state;        /* GAL_SLOT_EMPTY / GAL_SLOT_VALID */
  uint8_t  format;       /* PHOTO_FMT_* (photo_codec.h) */
  uint16_t generation;   /* +1 a ogni sostituzione */
  uint16_t length;       /* byte del payload (34.200 raw6 / 3.024 raw1 / 40.680 raw6r; ≤ 65.535). Fino alla 1.2.0 era uint32: i 16 bit
                            alti, sempre 0 nei record esistenti, sono diventati `look` (stessi byte, nessuna conversione) */
  uint16_t look;         /* AF (D206): aspetto dell'ora di QUESTA foto, parola di look.h; 0 = come le altre */
  uint32_t crc32;        /* CRC-32 zlib del payload */
  uint32_t photo_id;     /* assegnato dal telefono (≠ 0) */
} GalSlotMeta;           /* 16 B */

/* Schema 2 (04/09/2026): UN solo record di metadati. Sul Pebble Time 2 il file persist da 430 KB
 * (12 foto) è una lista lineare che il firmware scandisce dall'inizio a ogni ricerca (~0,4 s a
 * scansione): manifest, impostazioni e offset dello shake in un record solo costano una ricerca
 * invece di tre (di cui una a vuoto se la chiave 10 non esisteva) e nessuna scrittura in deinit. */
typedef struct __attribute__((packed)) {
  uint32_t    magic;                 /* GAL_MAGIC */
  uint8_t     schema;                /* GAL_SCHEMA, oppure GAL_SCHEMA_LOOKS se una foto ha un aspetto suo (D207) */
  uint8_t     slot_count;            /* GAL_MAX_SLOTS */
  uint8_t     order[GAL_MAX_SLOTS];  /* indici slot in ordine di rotazione, GAL_SLOT_NONE = fine */
  uint16_t    shake_offset;          /* riservato: l'app non lo legge né lo aggiorna (D19); 0 su file nuovo, sul file
                                        migrato resta congelato l'ultimo valore della chiave 2 (storage.c, migrazione) */
  GalSlotMeta slots[GAL_MAX_SLOTS];  /* 192 B */
  GalSettings settings;              /* 20 B (schema 1: chiave 10 separata) */
  uint16_t    crc16;                 /* CRC-16/CCITT-FALSE dei 232 B precedenti */
} GalManifest;                       /* 234 B */

/* Schema 1 (S4–S8): letto UNA volta da storage_init per la migrazione, mai più scritto. */
typedef struct __attribute__((packed)) {
  uint32_t    magic;
  uint8_t     schema;                /* 1 */
  uint8_t     slot_count;
  uint8_t     order[GAL_MAX_SLOTS];
  uint16_t    reserved;
  GalSlotMeta slots[GAL_MAX_SLOTS];
  uint16_t    crc16;                 /* dei 212 B precedenti */
} GalManifestV1;                     /* 214 B */

typedef struct __attribute__((packed)) {
  uint16_t shake_offset; /* avanzamenti manuali (shake) accumulati, modulo ROT_SHAKE_MOD (rotation.h):
                            16 bit perché con 8 il wrap 255 → 0 annullava una scossa per n | 255 (S4).
                            Schema 2: vive in GalManifest.shake_offset; la struct resta per l'API di
                            storage (storage_read/write_rotstate) e per la migrazione della chiave 2. */
  uint16_t crc16;        /* dei 2 B precedenti */
} GalRotState;           /* 4 B */

_Static_assert(sizeof(GalSlotMeta) == 16, "GalSlotMeta deve essere 16 B (design 4.1)");
_Static_assert(sizeof(GalManifest) == 234, "GalManifest deve essere 234 B (design 4.1, schema 2)");
_Static_assert(sizeof(GalManifestV1) == 214, "GalManifestV1 deve essere 214 B (design 4.1, schema 1)");
_Static_assert(sizeof(GalRotState) == 4, "GalRotState deve essere 4 B (design 4.1)");
_Static_assert(sizeof(GalManifest) <= 256, "il manifest deve stare in una chiave persist (256 B)");

#endif /* GALLERIA_GAL_TYPES_H */
