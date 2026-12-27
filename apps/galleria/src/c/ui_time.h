/* ui_time.h — layer dell'ora (layout A, docs/design/galleria.md §3.1) + riga info sopra la foto.
 * Un solo Layer con update_proc; ridisegno mirato: al tick solo la fascia dinamica
 * ([band_y, band_y+band_h): sub-bitmap della foto + testo), foto intera solo quando richiesto (primo
 * render, cambio foto, Quick View, focus). Colore testo automatico (luma.c) + alone opzionale (S2). */
#ifndef GALLERIA_UI_TIME_H
#define GALLERIA_UI_TIME_H

#include <pebble.h>

/* Da chiamare in window_load: crea il layer, sceglie i font, calcola il layout. */
void ui_time_init(Window *window);
/* Da chiamare in window_unload: distrugge tutto ciò che ui_time_init ha creato. */
void ui_time_deinit(void);

/* Tick al minuto (o aggiornamento iniziale): riformatta i testi, rilegge i passi,
 * riposiziona la riga info e chiama layer_mark_dirty() UNA volta. */
void ui_time_tick(const struct tm *t);

/* Eventi (nessuna vibrazione): aggiornano lo stato e ridisegnano la fascia solo se cambia cio' che si vede
 * (S18/D175: l'evento della batteria arriva anche a ogni minuto con valori identici: fw 4.47.2 e 4.44.3). */
void ui_time_set_battery(BatteryChargeState state);
void ui_time_set_connected(bool connected);

/* Il prossimo render ridisegna tutto lo schermo (Quick View, focus riacquisito). */
void ui_time_request_full_redraw(void);

/* Colore automatico del testo (luma.c sulla fascia dinamica, una volta: mai nel tick) + redraw
 * completo. Tutte valide solo dopo ui_time_init().
 *  - ui_time_photo_changed(): la foto è cambiata → decisione a freddo (luma_reset), come
 *    photo_prep.py --stats. S4 la chiama a ogni rotazione.
 *  - ui_time_band_changed(): stessa foto, fascia diversa (S3: layout B / Quick View; S14: «Ora in
 *    alto» ↔ «Ora in basso» e Quick View in «Ora in basso») → isteresi di 10 punti per evitare il
 *    flip del colore a ogni peek (D7).
 *  - ui_time_style_changed(): sono cambiate solo le impostazioni colore/contorno (S6). */
void ui_time_photo_changed(void);
void ui_time_band_changed(void);
void ui_time_style_changed(void);
/* AF (D211): aspetto dell'ora foto per foto. Disposizione, font, stile cifre e colore dell'ora che ui_time usa sono
 * quelli EFFETTIVI della foto a video: impostazioni generali con sopra le voci che la foto ha scelto
 * (gal_look_resolve(settings_get(), model_current_look()), look.h). Li riallineano ui_time_init,
 * ui_time_photo_changed (se cambiano disposizione o font: strip, modalità, fascia e posizioni PRIMA della luma a
 * freddo), ui_time_layout_changed e ui_time_style_changed.
 * ui_time_look_changed(): la foto è la stessa ma il suo aspetto può essere cambiato (ALBUM_LOOKS dal telefono):
 * disposizione o font → strip, fascia e posizioni nuove, poi colore A FREDDO come per una foto nuova (log
 * `luma(look)`); solo stile o colore → come ui_time_style_changed; niente di cambiato → nessun ridisegno. Senza
 * layer non fa nulla. */
void ui_time_look_changed(void);

/* S3: l'area non ostruita è cambiata (unobstructed did_change): nel layout B passa alla riga
 * singola con la strip A e viceversa (fascia e colore ricalcolati); nel layout A in alto solo redraw;
 * in «Ora in basso» (S14/D136) la fascia sale con l'area non ostruita: posizioni, sub-bitmap e colore
 * (isteresi, ui_time_band_changed) ricalcolati come in B.
 * S7 (D16): nel layout B la strip A viene caricata QUI all'inizio della Quick View (una
 * gbitmap_create_with_resource, ≈ 7,5 KB dalla flash, evento raro fuori dal tick) e scaricata al
 * did_change che la chiude; se l'heap non basta si ripiega sull'ora intera in LECO. Le allocazioni
 * delle strip avvengono solo in window_load, in ui_time_layout_changed e qui: mai in update_proc. */
void ui_time_unobstructed_changed(void);
/* S3/S6: sono cambiati layout o font nelle impostazioni: ricarica le strip e rifà il layout. */
void ui_time_layout_changed(void);
/* S10 (D37): è cambiata l'impostazione della lingua (GalSettings.lang): ricalcola il separatore delle
 * migliaia dei passi, riformatta la data (datefmt.c con lingua forzata; in auto strftime del pack, con il mese
 * dalla tabella di datefmt.c se il pack non lo traduce: S18/D173) e ridisegna la fascia info (solo layout A: in B
 * la riga info non c'è). Una riga di log "ui_time: lang= sep= mon=" (mon: f forzata, t tabella, p pack). */
void ui_time_lang_changed(void);

/* S5a: avanzamento della sync nella riga info al posto di passi/icona BT; S10 (D32) senza parole: icona di
 * sincronizzazione (freccia circolare disegnata con primitive) + "index/count" ("index" se count è 0).
 * index 0 = sync finita: torna la riga normale. Layout A: nella riga info (icona 16 px, 20 con ExtraLarge,
 * 12 su flint). Layout B (R10, deroga a D13 per la sola durata della sync): icona 12 px + "k/n" in Gothic 14
 * Bold in basso a sinistra della fascia MM, 2 righe sotto il "PM"; niente in Quick View (riga singola);
 * index 0 → la fascia ridisegnata lo cancella. Ridisegna la sola fascia. Valida anche prima di ui_time_init.
 * Schermo rotondo (S22): nel layout B icona e "k/n" stanno sotto i minuti, al centro, e «PM» a destra dei minuti, in
 * cima (ui_time_rnd.h); nel layout A come sopra, con il margine della riga info del rotondo. */
void ui_time_set_sync_progress(uint8_t index, uint8_t count);

#endif /* GALLERIA_UI_TIME_H */
