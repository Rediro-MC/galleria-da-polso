/* gal_chk.h — build di PROVA per la robustezza (S22, D253): mai in produzione. Entra da solo, in fondo a gal_log.h,
 * quando la build ha GALLERIA_DEBUG_CHK; senza quella define questo file non viene letto e gal_chk.c è vuoto.
 *
 * Perché serve. In emulatore l'indirizzo 0 si può leggere: una funzione dell'SDK chiamata con NULL (il caso classico è
 * layer_mark_dirty su un layer mai creato) lì torna in silenzio, mentre sul Pebble Time 2 e sul Round 2 veri è un
 * «App fault». Quindi «in emulatore non si è rotto niente» non dice nulla sui puntatori nulli. Questa build fa due cose:
 *  1. NULLCHK: ogni chiamata dell'SDK che riceve un puntatore o un handle lo controlla prima, e se è NULL scrive
 *        NULLCHK <funzione> <file>:<riga>
 *     (livello ERROR) e poi chiama lo stesso la funzione vera, com'è nel programma. Atteso: nessuna riga, mai.
 *  2. creazioni negate: GALLERIA_DEBUG_FAIL=N fa fallire la N-esima creazione di questa esecuzione (window_create,
 *     layer_create, gbitmap_create_blank, _blank_with_palette, _with_resource, _as_sub_bitmap, gpath_create,
 *     app_timer_register, malloc: rende NULL senza chiamare l'SDK) e scrive
 *        FAIL n=<N> <funzione> <file>:<riga>
 *     GALLERIA_DEBUG_FAIL_TO=M le nega tutte da N a M (9999 = da N in poi: memoria finita; _FAIL_TO senza _FAIL parte
 *     da 1, e allora cade anche la finestra: l'app si chiude e non si prova altro). Un contatore a parte,
 *     GALLERIA_DEBUG_FAILIO=N, nega la N-esima chiamata di ingresso/uscita fra queste: app_message_open,
 *     app_message_outbox_begin, persist_read_data, persist_write_data, persist_write_int, resource_get_handle,
 *     resource_load_byte_range, con
 *        FAIL io=<N> <funzione> <file>:<riga>
 *     Non si contano né si negano: app_message_outbox_send (dopo un begin riuscito il firmware resta in scrittura: una
 *     send negata lo lascerebbe bloccato; quel ramo lo prova il test host di sync.c), persist_exists, persist_get_size,
 *     persist_read_int, persist_delete, resource_size.
 *     Atteso con ogni N: l'app resta in piedi (sfondo nero, foto di esempio, cifre di sistema, niente fulmine…),
 *     nessun NULLCHK e nessun «App fault».
 * GALLERIA_DEBUG_CHK=2 scrive anche una riga per ogni creazione e chiamata di I/O contata (`CHK n=…`, `CHK io=…`):
 * serve a sapere fin dove far arrivare N.
 * Esempio: GALLERIA_DEFINES="GALLERIA_DEBUG_CHK=1 GALLERIA_DEBUG_FAIL=4" pebble build
 * GALLERIA_DEBUG_CHK=0 vale come assente; _FAIL, _FAIL_TO e _FAILIO senza GALLERIA_DEBUG_CHK fermano la build con un
 * errore (gal_chk.c): una prova lanciata così sembrerebbe verde senza aver negato nulla.
 *
 * Come è fatto. Ogni macro ha il nome della funzione che avvolge; dentro, (nome)(…) fra parentesi chiama quella vera
 * (una macro non si espande dentro se stessa, né davanti a qualcosa che non sia una parentesi aperta: i gestori
 * passati per nome non cambiano). L'argomento controllato si valuta UNA volta e conserva il suo tipo. I contatori
 * stanno in gal_chk.c, in copia unica. Regola per chi aggiunge un file C che chiama l'SDK: gal_log.h per ultimo fra
 * gli #include. Regola per chi aggiunge una chiamata dell'SDK con un puntatore: aggiungerla anche qui.
 * Non avvolte di proposito: time(NULL), l'ultimo argomento di graphics_draw_text, i dati di app_timer_register e il
 * contesto dell'area non ostruita (NULL voluti); free (NULL ammesso dal linguaggio); resource_size (lo 0 di un handle
 * è una risorsa assente, non un puntatore); time_ms e le iscrizioni ai servizi (tick, batteria, connessione, scossa,
 * focus, area non ostruita, callback di AppMessage: ricevono indirizzi di variabili locali o nomi di funzione, mai
 * NULL); le funzioni della libreria C (memcpy, memset, memcmp, snprintf, strlen, strcmp: un NULL lì lo vedono solo i
 * test su PC con AddressSanitizer). fonts_get_system_font non viene mai negata (il firmware non rende mai NULL) e graphics_capture_frame_buffer
 * nemmeno: la usano solo le build di prova GALLERIA_DEBUG_ROUND e _INK, a ogni disegno, e conterebbe come una creazione
 * spostando N.
 * Che cosa NON vede: un `->campo` su un puntatore nullo dentro il C di Galleria (per quello ci sono i test su PC con
 * AddressSanitizer) e un'ora che sparisce senza errori: ogni corsa va anche guardata.
 * Costa circa 5 KB di memoria statica e altrettanti di heap: le soglie di memoria non valgono per queste build. */
#ifndef GALLERIA_GAL_CHK_H
#define GALLERIA_GAL_CHK_H

#include <pebble.h>                  /* i prototipi veri, PRIMA delle macro */

void gal_chk_null(const char *fn, const char *file, int line);
bool gal_chk_fail(const char *fn, const char *file, int line);      /* creazioni e memoria: true = questa va negata */
bool gal_chk_failio(const char *fn, const char *file, int line);    /* risorse, persist, AppMessage */

#ifndef GAL_CHK_IMPL                 /* gal_chk.c chiama le funzioni vere */

/* Valuta p una volta, ne conserva il tipo e segnala se è NULL; ((void)0, (p)) fa decadere gli array (stringhe
 * costanti) e regge i tipi opachi come Layer. */
#define GC_(fn, p) ({ __typeof__(((void)0, (p))) gc_v_ = (p); \
                      if (!gc_v_) { gal_chk_null(fn, __FILE_NAME__, __LINE__); } gc_v_; })
#define GF_(fn, call)       (gal_chk_fail(fn, __FILE_NAME__, __LINE__) ? NULL : (call))
#define GIO_(fn, bad, call) (gal_chk_failio(fn, __FILE_NAME__, __LINE__) ? (bad) : (call))
#define GC1_(f, a, ...)     (f)(GC_(#f, a), ##__VA_ARGS__)           /* primo argomento controllato, poi il resto */

/* finestra e layer */
#define window_create()                        GF_("window_create", (window_create)())
#define window_set_background_color(w, ...)    GC1_(window_set_background_color, w, __VA_ARGS__)
#define window_set_window_handlers(w, ...)     GC1_(window_set_window_handlers, w, __VA_ARGS__)
#define window_stack_push(w, ...)              GC1_(window_stack_push, w, __VA_ARGS__)
#define window_destroy(w)                      GC1_(window_destroy, w)
#define window_get_root_layer(w)               GC1_(window_get_root_layer, w)
#define layer_create(...)                      GF_("layer_create", (layer_create)(__VA_ARGS__))
#define layer_destroy(l)                       GC1_(layer_destroy, l)
#define layer_mark_dirty(l)                    GC1_(layer_mark_dirty, l)
#define layer_set_update_proc(l, ...)          GC1_(layer_set_update_proc, l, __VA_ARGS__)
#define layer_get_bounds(l)                    GC1_(layer_get_bounds, l)
#define layer_get_unobstructed_bounds(l)       GC1_(layer_get_unobstructed_bounds, l)
#define layer_add_child(p, c)                  (layer_add_child)(GC_("layer_add_child", p), GC_("layer_add_child", c))

/* bitmap */
#define gbitmap_create_blank(...)              GF_("gbitmap_create_blank", (gbitmap_create_blank)(__VA_ARGS__))
#define gbitmap_create_blank_with_palette(...) GF_("gbitmap_create_blank_pal", (gbitmap_create_blank_with_palette)(__VA_ARGS__))
#define gbitmap_create_with_resource(...)      GF_("gbitmap_create_with_resource", (gbitmap_create_with_resource)(__VA_ARGS__))
#define gbitmap_create_as_sub_bitmap(b, ...)   GF_("gbitmap_create_as_sub_bitmap", GC1_(gbitmap_create_as_sub_bitmap, b, __VA_ARGS__))
#define gbitmap_destroy(b)                     GC1_(gbitmap_destroy, b)
#define gbitmap_get_bounds(b)                  GC1_(gbitmap_get_bounds, b)
#define gbitmap_get_bytes_per_row(b)           GC1_(gbitmap_get_bytes_per_row, b)
#define gbitmap_get_data(b)                    GC1_(gbitmap_get_data, b)
#define gbitmap_get_data_row_info(b, ...)      GC1_(gbitmap_get_data_row_info, b, __VA_ARGS__)
#define gbitmap_get_format(b)                  GC1_(gbitmap_get_format, b)
#define gbitmap_get_palette(b)                 GC1_(gbitmap_get_palette, b)
#define gbitmap_set_bounds(b, ...)             GC1_(gbitmap_set_bounds, b, __VA_ARGS__)

/* path */
#define gpath_create(i)                        GF_("gpath_create", GC1_(gpath_create, i))
#define gpath_destroy(p)                       GC1_(gpath_destroy, p)
#define gpath_move_to(p, ...)                  GC1_(gpath_move_to, p, __VA_ARGS__)
#define gpath_draw_filled(c, p)                (gpath_draw_filled)(GC_("gpath_draw_filled", c), GC_("gpath_draw_filled", p))
#define gpath_draw_outline(c, p)               (gpath_draw_outline)(GC_("gpath_draw_outline", c), GC_("gpath_draw_outline", p))

/* disegno e testo */
#define graphics_context_set_antialiased(c, ...)      GC1_(graphics_context_set_antialiased, c, __VA_ARGS__)
#define graphics_context_set_compositing_mode(c, ...) GC1_(graphics_context_set_compositing_mode, c, __VA_ARGS__)
#define graphics_context_set_fill_color(c, ...)       GC1_(graphics_context_set_fill_color, c, __VA_ARGS__)
#define graphics_context_set_stroke_color(c, ...)     GC1_(graphics_context_set_stroke_color, c, __VA_ARGS__)
#define graphics_context_set_stroke_width(c, ...)     GC1_(graphics_context_set_stroke_width, c, __VA_ARGS__)
#define graphics_context_set_text_color(c, ...)       GC1_(graphics_context_set_text_color, c, __VA_ARGS__)
#define graphics_draw_arc(c, ...)                     GC1_(graphics_draw_arc, c, __VA_ARGS__)
#define graphics_draw_line(c, ...)                    GC1_(graphics_draw_line, c, __VA_ARGS__)
#define graphics_fill_rect(c, ...)                    GC1_(graphics_fill_rect, c, __VA_ARGS__)
#define graphics_draw_bitmap_in_rect(c, b, ...) \
  (graphics_draw_bitmap_in_rect)(GC_("graphics_draw_bitmap_in_rect", c), GC_("graphics_draw_bitmap_in_rect", b), __VA_ARGS__)
#define graphics_draw_text(c, t, f, ...) \
  (graphics_draw_text)(GC_("graphics_draw_text", c), GC_("graphics_draw_text", t), GC_("graphics_draw_text", f), __VA_ARGS__)
#define graphics_text_layout_get_content_size(t, f, ...) \
  (graphics_text_layout_get_content_size)(GC_("text_get_content_size", t), GC_("text_get_content_size", f), __VA_ARGS__)
#define graphics_capture_frame_buffer(c)       GC1_(graphics_capture_frame_buffer, c)
#define graphics_release_frame_buffer(c, b)    (graphics_release_frame_buffer)(GC_("graphics_release_fb", c), GC_("graphics_release_fb", b))
#define fonts_get_system_font(k)               GC1_(fonts_get_system_font, k)
#define grect_clip(a, b)                       (grect_clip)(GC_("grect_clip", a), GC_("grect_clip", b))

/* memoria e timer */
#define malloc(n)                              GF_("malloc", (malloc)(n))
#define app_timer_register(ms, cb, ...)        GF_("app_timer_register", (app_timer_register)(ms, GC_("app_timer_register", cb), __VA_ARGS__))
#define app_timer_cancel(t)                    GC1_(app_timer_cancel, t)
#define app_timer_reschedule(t, ...)           GC1_(app_timer_reschedule, t, __VA_ARGS__)

/* dizionari di AppMessage */
#define dict_find(i, ...)                      GC1_(dict_find, i, __VA_ARGS__)
#define dict_write_end(i)                      GC1_(dict_write_end, i)
#define dict_write_uint8(i, ...)               GC1_(dict_write_uint8, i, __VA_ARGS__)
#define dict_write_uint16(i, ...)              GC1_(dict_write_uint16, i, __VA_ARGS__)
#define dict_write_uint32(i, ...)              GC1_(dict_write_uint32, i, __VA_ARGS__)
#define dict_write_data(i, k, d, ...)          (dict_write_data)(GC_("dict_write_data", i), k, GC_("dict_write_data", d), __VA_ARGS__)

/* ora */
#define localtime(t)                           GC1_(localtime, t)
#define strftime(s, n, f, t)                   (strftime)(GC_("strftime", s), n, f, GC_("strftime", t))

/* ingresso e uscita: contatore a parte (GALLERIA_DEBUG_FAILIO) */
#define app_message_open(...)                  GIO_("app_message_open", APP_MSG_OUT_OF_MEMORY, (app_message_open)(__VA_ARGS__))
#define app_message_outbox_begin(p)            GIO_("app_message_outbox_begin", APP_MSG_BUSY, GC1_(app_message_outbox_begin, p))
#define persist_read_data(k, b, ...)           GIO_("persist_read_data", E_DOES_NOT_EXIST, (persist_read_data)(k, GC_("persist_read_data", b), __VA_ARGS__))
#define persist_write_data(k, b, ...)          GIO_("persist_write_data", E_OUT_OF_STORAGE, (persist_write_data)(k, GC_("persist_write_data", b), __VA_ARGS__))
#define persist_write_int(...)                 GIO_("persist_write_int", E_OUT_OF_STORAGE, (persist_write_int)(__VA_ARGS__))
#define resource_get_handle(...)               GIO_("resource_get_handle", (ResHandle)0, (resource_get_handle)(__VA_ARGS__))
#define resource_load_byte_range(h, o, b, ...) \
  GIO_("resource_load_byte_range", 0, (resource_load_byte_range)(GC_("resource_load_byte_range", h), o, GC_("resource_load_byte_range", b), __VA_ARGS__))

#endif /* GAL_CHK_IMPL */
#endif /* GALLERIA_GAL_CHK_H */
