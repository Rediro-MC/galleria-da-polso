# Test host della logica pura di Galleria (gcc). Flag allineati all'SDK (C99, -Os, -Wall -Wextra
# -Werror, -Wno-unused-parameter) + -funsigned-char perché su ARM EABI `char` è unsigned.
# NON allineabili: size_t/long sono 8 B sull'host → nei moduli puri usare solo tipi a larghezza
# fissa (uint8_t per byte/pixel, uint16_t/uint32_t), mai char/long/size_t in aritmetica.
# Uso: make -C apps/galleria/test            tutti i test (+ selftest Python di photo_prep.py e test JS del PKJS)
#      make -C apps/galleria/test run-test_luma   un solo test
#      make -C apps/galleria/test ctest           S21: tutti e soli i test C (anche con -j8; quelli dello schermo rotondo, `_round` e `_asan`,
#                                                 con AddressSanitizer e UBSan: SAN_FLAGS qui sotto)
#      make -C apps/galleria/test geo-round       S22: OUT/ui_time_geo_round, il programma che scrive le righe `geo:` dell'orologio
#                                                 (tools/gate/gate_round.sh le confronta con quelle dell'emulatore; opzioni in fondo a test_ui_time.c)
#      make -C apps/galleria/test jstest          solo i test JS del PKJS (b64, album, motore, smoke)
#      make -C apps/galleria/test devtest         solo l'autotest del dev server
#      make -C apps/galleria/test pagecheck       S6: i18n.js/fixture_i18n.js, config_page.js e fixture_page.js aggiornati (build_i18n.py --check,
#                                                 build_config_page.py --check, gen_page_fixture.py --check); S12: anche src/pkjs/digit_masks.js
#                                                 (gen_digits.py --check, serve PEBBLE_PY) e test/fixture_preview.js. UX-2 (D95): gen_font_previews.py fuori.
#                                                 S21-S22: round_table.h, sysfont_metrics.h (senza SDK salta con un avviso) e le tripwire testuali sul C,
#                                                 fra cui i valori «zero o niente» di ui_time_rnd.h per gli schermi rettangolari
#      make -C apps/galleria/test pyselftest      gli autotest degli strumenti Python (elenco nel bersaglio); S22: anche gen_preview_fixture.py,
#                                                 gen_tinte.py e foglio.py. Serve Pillow: se manca si ferma e lo dice (gen_strip_ink.py)
#      make -C apps/galleria/test glosscheck      UX-4 (D132): il glossario di docs/design/galleria-s10-i18n.md §3 copre
#                                                 TUTTE le chiavi di i18n/messages.json con gli stessi testi (galleria_gloss_check.py)
#      make -C apps/galleria/test logstats        S8: autotest di tools/galleria_logstats.py (riepilogo dei log dell'orologio reale) + test_logstats.py
#      make -C apps/galleria/test cards           S8: test_cards.py (tools/gen_test_cards.py --selftest e --check; salta se manca Pillow)
#      make -C apps/galleria/test browsertest     S6: autotest del client WebDriver (Firefox headless via geckodriver; fuori da `all`)
#      make -C apps/galleria/test csptest         S20 (D196): config page con e senza la CSP dell'app Pebble (galleria_csp_check.py; Firefox, la prima volta rete; fuori da `all`)
#      make -C apps/galleria/test mutants         S12 (D48), S23: mutation testing di preview.js e pipeline.js (test/mutants_preview.js: 89 mutanti su copie in build/, ~25 s; fuori da `all`)
#      make -C apps/galleria/test previewtest     S23 (D266): l'anteprima della config page contro ui_time.c vero, pixel per pixel, sulle tre piattaforme
#                                                 (preview_oracle.c + test_preview_oracle.js; ~7 s la prima volta, poi ~3; serve Pillow come a test_ui_time)
#      make -C apps/galleria/test clean ; EXTRA_CFLAGS="..." per flag in più
# I test girano con cwd = questa cartella (fixture in fixtures/, generate da photo_prep.py --fixture).
CC      = gcc
CFLAGS  = -std=c99 -Wall -Wextra -Werror -Wno-unused-parameter -Os -g -funsigned-char -I$(SRC_DIR) $(EXTRA_CFLAGS)
EXTRA_CFLAGS ?=
SRC_DIR  = ../src/c
OUT      = build
PYTHON  ?= python3
NODE    ?= node
PHOTO_PREP = ../../../tools/photo_prep.py

TESTS = test_timefmt test_crc test_photo_codec test_luma test_look test_rotation test_storage test_storage_adv test_sync_proto test_model
# S7: test_sync (sync.c compilato INALTERATO su host con lo shim AppMessage/dict) entra in `all` solo se il file esiste.
TESTS += $(if $(wildcard test_sync.c),test_sync,)
# Revisione v1.9 (05/09, F36): test_sync compilato anche come build M (-DGALLERIA_DEBUG_TIMING=1): la riga
# "sync: gap" una sola volta per foto (mai per un PHOTO_END ritrasmesso) e le letture di time_ms della build M.
TESTS += $(if $(wildcard test_sync.c),test_sync_timing,)
# S10 (multilingua): datefmt.c puro (data per lingua con lang forzata, separatore delle migliaia) entra in `all` solo se il test esiste.
TESTS += $(if $(wildcard test_datefmt.c),test_datefmt,)

# S21 (Round 2, docs/design/galleria-s21-round2.md §7): i bersagli dello schermo rotondo. `_round` = la stessa sorgente di test
# compilata come su gabbro (-DPBL_ROUND e compagni), con AddressSanitizer e UBSan; i bersagli senza `_round` restano la prova
# che su emery e flint non cambia nulla. test_round_geom non dipende dalla piattaforma: gira anche con i flag di sempre.
TESTS += test_round_geom test_round_geom_asan test_photo_codec_round test_luma_round \
         test_photo_round test_photo_round_check test_photo_round_alarm \
         test_storage_round test_sync_proto_round test_model_round test_sync_round test_sync_timing_round

# S22 (docs/design/galleria-s22-round2-ora.md §3.8 e §6): dove cade l'inchiostro dell'ora, con ui_time.c e ui_digits.c veri. _alarm = il
# guasto voluto GALLERIA_DEBUG_GEOM=2 (cifre spostate di 40 px): il controllo del margine deve suonare.
TESTS += test_ui_time test_ui_time_flint test_ui_time_round test_ui_time_round_alarm

# S18: pagecheck PRIMA di jstest: se i generati (i18n.js, fixture_i18n.js, config_page.js) non sono aggiornati lo dice
# subito lo strumento giusto, invece di decine di fail di test_page.js sulla fixture vecchia (G45 riconosce solo un
# artefatto assente o di struttura vecchia, non uno ben formato ma non rigenerato).
all: $(addprefix run-,$(TESTS)) geo-round pyselftest pagecheck jstest previewtest devtest dumbtest glosscheck logstats cards

# S21: i soli test C, per chi lavora sull'orologio.
ctest: $(addprefix run-,$(TESTS)) geo-round

# run-<test>: ricompila se serve ed esegue (FORCE: un target .PHONY non attiverebbe la regola a pattern).
run-%: $(OUT)/% FORCE
	./$<

FORCE:

$(OUT)/test_timefmt: test_timefmt.c $(SRC_DIR)/timefmt.c $(SRC_DIR)/timefmt.h | $(OUT)
	$(CC) $(CFLAGS) -o $@ test_timefmt.c $(SRC_DIR)/timefmt.c

$(OUT)/test_crc: test_crc.c $(SRC_DIR)/crc.c $(SRC_DIR)/crc.h | $(OUT)
	$(CC) $(CFLAGS) -o $@ test_crc.c $(SRC_DIR)/crc.c

$(OUT)/test_photo_codec: test_photo_codec.c $(SRC_DIR)/photo_codec.c $(SRC_DIR)/photo_codec.h $(SRC_DIR)/crc.c $(SRC_DIR)/crc.h | $(OUT)
	$(CC) $(CFLAGS) -o $@ test_photo_codec.c $(SRC_DIR)/photo_codec.c $(SRC_DIR)/crc.c

$(OUT)/test_rotation: test_rotation.c $(SRC_DIR)/rotation.c $(SRC_DIR)/rotation.h $(SRC_DIR)/gal_types.h $(SRC_DIR)/settings.h $(SRC_DIR)/photo_codec.c | $(OUT)
	$(CC) $(CFLAGS) -o $@ test_rotation.c $(SRC_DIR)/rotation.c $(SRC_DIR)/photo_codec.c

# storage.c usa <pebble.h>: viene compilato INALTERATO con lo shim host in shim/ (-Ishim davanti
# a -I$(SRC_DIR), che è già dentro CFLAGS).
$(OUT)/test_storage: test_storage.c shim/pebble.h shim/pebble_shim.c $(SRC_DIR)/storage.c $(SRC_DIR)/storage.h $(SRC_DIR)/gal_types.h $(SRC_DIR)/settings.c $(SRC_DIR)/settings.h $(SRC_DIR)/timefmt.c $(SRC_DIR)/crc.c $(SRC_DIR)/crc.h $(SRC_DIR)/look.h | $(OUT)
	$(CC) -Ishim $(CFLAGS) -o $@ test_storage.c shim/pebble_shim.c $(SRC_DIR)/storage.c $(SRC_DIR)/settings.c $(SRC_DIR)/timefmt.c $(SRC_DIR)/crc.c

# Revisione v1.9 (05/09): test adversariali aggiuntivi di storage.c (prima scrittura fallita a metà, album disabilitato,
# ritentativi del timer, open_ms; S22/D239: niente più conversione dello schema 1): stessa ricetta di test_storage.
$(OUT)/test_storage_adv: test_storage_adv.c shim/pebble.h shim/pebble_shim.c $(SRC_DIR)/storage.c $(SRC_DIR)/storage.h $(SRC_DIR)/gal_types.h $(SRC_DIR)/settings.c $(SRC_DIR)/settings.h $(SRC_DIR)/timefmt.c $(SRC_DIR)/crc.c $(SRC_DIR)/crc.h $(SRC_DIR)/look.h | $(OUT)
	$(CC) -Ishim $(CFLAGS) -o $@ test_storage_adv.c shim/pebble_shim.c $(SRC_DIR)/storage.c $(SRC_DIR)/settings.c $(SRC_DIR)/timefmt.c $(SRC_DIR)/crc.c

# sync_proto.c e' puro ma trascina storage.c/settings.c (<pebble.h>): stesso trattamento con -Ishim. S21: con --wrap il test puo'
# dare a sync_proto.c una quota finta, l'unico modo di arrivare al ramo NO_SPACE (test_begin_no_space).
WRAP_QUOTA = -Wl,--wrap=storage_quota
$(OUT)/test_sync_proto: test_sync_proto.c shim/pebble.h shim/pebble_shim.c $(SRC_DIR)/sync_proto.c $(SRC_DIR)/sync_proto.h $(SRC_DIR)/storage.c $(SRC_DIR)/storage.h $(SRC_DIR)/settings.c $(SRC_DIR)/settings.h $(SRC_DIR)/timefmt.c $(SRC_DIR)/photo_codec.c $(SRC_DIR)/photo_codec.h $(SRC_DIR)/gal_types.h $(SRC_DIR)/crc.c $(SRC_DIR)/crc.h $(SRC_DIR)/look.h | $(OUT)
	$(CC) -Ishim $(CFLAGS) $(WRAP_QUOTA) -o $@ test_sync_proto.c shim/pebble_shim.c $(SRC_DIR)/sync_proto.c $(SRC_DIR)/storage.c $(SRC_DIR)/settings.c $(SRC_DIR)/timefmt.c $(SRC_DIR)/photo_codec.c $(SRC_DIR)/crc.c

# model.c usa <pebble.h> e le API di ui_photo/ui_time: compilato INALTERATO con lo shim + shim/ui_fake.c
# (ui_photo_*/ui_time_photo_changed finti che registrano le chiamate). Revisione post code-review 29/08 (F1).
$(OUT)/test_model: test_model.c shim/pebble.h shim/pebble_shim.c shim/ui_fake.c shim/ui_fake.h $(SRC_DIR)/ui_photo.h $(SRC_DIR)/ui_time.h $(SRC_DIR)/model.c $(SRC_DIR)/model.h $(SRC_DIR)/storage.c $(SRC_DIR)/storage.h $(SRC_DIR)/settings.c $(SRC_DIR)/settings.h $(SRC_DIR)/rotation.c $(SRC_DIR)/rotation.h $(SRC_DIR)/timefmt.c $(SRC_DIR)/photo_codec.c $(SRC_DIR)/crc.c $(SRC_DIR)/gal_types.h $(SRC_DIR)/look.h | $(OUT)
	$(CC) -Ishim $(CFLAGS) -o $@ test_model.c shim/pebble_shim.c shim/ui_fake.c $(SRC_DIR)/model.c $(SRC_DIR)/storage.c $(SRC_DIR)/settings.c $(SRC_DIR)/rotation.c $(SRC_DIR)/timefmt.c $(SRC_DIR)/photo_codec.c $(SRC_DIR)/crc.c

$(OUT)/test_luma: test_luma.c $(SRC_DIR)/luma.c $(SRC_DIR)/luma.h | $(OUT)
	$(CC) $(CFLAGS) -o $@ test_luma.c $(SRC_DIR)/luma.c

# AF (25/12/2026): look.h (aspetto dell'ora di una foto, parola di 16 bit) e' un header puro: nessun .c da collegare.
$(OUT)/test_look: test_look.c $(SRC_DIR)/look.h $(SRC_DIR)/settings.h | $(OUT)
	$(CC) $(CFLAGS) -o $@ test_look.c

$(OUT)/test_datefmt: test_datefmt.c $(SRC_DIR)/datefmt.c $(SRC_DIR)/datefmt.h $(SRC_DIR)/settings.h | $(OUT)
	$(CC) $(CFLAGS) -o $@ test_datefmt.c $(SRC_DIR)/datefmt.c

# S7: sync.c (trasporto AppMessage) compilato INALTERATO con lo shim esteso (app_message_*/dict_*/heap_bytes_*,
# MESSAGE_KEY_*), model.c + rotation.c reali (F1: hold della rotazione durante la sync) e i finti ui_*
# di shim/ui_fake.c (estesi con le ui_time_* usate da sync.c). Pinna F1, F2 (timer di silenzio), F4 (outbox
# esatta + tripwire), coda outbox, decodifica per lunghezza di tupla, negoziazione del chunk.
$(OUT)/test_sync: test_sync.c shim/pebble.h shim/pebble_shim.c shim/ui_fake.c shim/ui_fake.h $(SRC_DIR)/sync.c $(SRC_DIR)/sync.h $(SRC_DIR)/sync_proto.c $(SRC_DIR)/sync_proto.h $(SRC_DIR)/model.c $(SRC_DIR)/model.h $(SRC_DIR)/rotation.c $(SRC_DIR)/rotation.h $(SRC_DIR)/storage.c $(SRC_DIR)/storage.h $(SRC_DIR)/settings.c $(SRC_DIR)/settings.h $(SRC_DIR)/timefmt.c $(SRC_DIR)/photo_codec.c $(SRC_DIR)/crc.c $(SRC_DIR)/gal_types.h $(SRC_DIR)/ui_photo.h $(SRC_DIR)/ui_time.h $(SRC_DIR)/look.h | $(OUT)
	$(CC) -Ishim $(CFLAGS) -o $@ test_sync.c shim/pebble_shim.c shim/ui_fake.c $(SRC_DIR)/sync.c $(SRC_DIR)/sync_proto.c $(SRC_DIR)/model.c $(SRC_DIR)/rotation.c $(SRC_DIR)/storage.c $(SRC_DIR)/settings.c $(SRC_DIR)/timefmt.c $(SRC_DIR)/photo_codec.c $(SRC_DIR)/crc.c

# Build M di test_sync (F36): stesso file e stesse dipendenze, in piu' -DGALLERIA_DEBUG_TIMING=1 (caso gap_once).
$(OUT)/test_sync_timing: test_sync.c shim/pebble.h shim/pebble_shim.c shim/ui_fake.c shim/ui_fake.h $(SRC_DIR)/sync.c $(SRC_DIR)/sync.h $(SRC_DIR)/sync_proto.c $(SRC_DIR)/sync_proto.h $(SRC_DIR)/model.c $(SRC_DIR)/model.h $(SRC_DIR)/rotation.c $(SRC_DIR)/rotation.h $(SRC_DIR)/storage.c $(SRC_DIR)/storage.h $(SRC_DIR)/settings.c $(SRC_DIR)/settings.h $(SRC_DIR)/timefmt.c $(SRC_DIR)/photo_codec.c $(SRC_DIR)/crc.c $(SRC_DIR)/gal_types.h $(SRC_DIR)/gal_log.h $(SRC_DIR)/ui_photo.h $(SRC_DIR)/ui_time.h $(SRC_DIR)/look.h | $(OUT)
	$(CC) -Ishim $(CFLAGS) -DGALLERIA_DEBUG_TIMING=1 -o $@ test_sync.c shim/pebble_shim.c shim/ui_fake.c $(SRC_DIR)/sync.c $(SRC_DIR)/sync_proto.c $(SRC_DIR)/model.c $(SRC_DIR)/rotation.c $(SRC_DIR)/storage.c $(SRC_DIR)/settings.c $(SRC_DIR)/timefmt.c $(SRC_DIR)/photo_codec.c $(SRC_DIR)/crc.c


# ---- S21: schermo rotondo (Round 2, gabbro) ----
# Sanitizer: si usano se questo gcc li ha E se un programma compilato cosi' parte davvero (su certi kernel ASan non parte);
# altrimenti un avviso, e gli stessi test girano senza. -Wno-error: con i sanitizer gli avvisi di gcc hanno falsi allarmi che
# cambiano da una versione all'altra (documentazione di gcc); gli stessi sorgenti passano da -Werror nella build dell'SDK.
# `make SAN_FLAGS= OUT=<altra cartella>` li toglie. In CI ($CI non vuota, come su GitHub Actions) un gcc che non li sa usare e'
# un ERRORE: li' l'avviso non lo leggerebbe nessuno, e senza ASan una lettura un byte oltre round_table.h passa (rilievo H-1).
SAN_FLAGS  ?= -fsanitize=address,undefined -fno-sanitize-recover=all -O1 -Wno-error
SAN_OK      = $(OUT)/san_flags
ROUND_DEFS  = -DPBL_ROUND -DPBL_COLOR -DPBL_DISPLAY_WIDTH=260 -DPBL_DISPLAY_HEIGHT=260
ROUND_CC    = $(CC) -Ishim $(CFLAGS) $(ROUND_DEFS) $$(cat $(SAN_OK))
# Dipendenze larghe apposta: un header toccato in src/c ricompila tutti i bersagli rotondi.
ROUND_HDRS  = $(wildcard $(SRC_DIR)/*.h) shim/pebble.h round_ref.h Makefile
C_CODEC_R   = $(SRC_DIR)/photo_codec.c $(SRC_DIR)/round_geom.c
C_STORE     = $(SRC_DIR)/storage.c $(SRC_DIR)/settings.c $(SRC_DIR)/timefmt.c $(SRC_DIR)/crc.c

$(SAN_OK): Makefile | $(OUT)
	@echo 'int main(void) { return 0; }' > $(OUT)/san_probe.c; \
	if $(CC) $(SAN_FLAGS) -o $(OUT)/san_probe $(OUT)/san_probe.c > /dev/null 2>&1 && ./$(OUT)/san_probe > /dev/null 2>&1; then \
	  echo '$(SAN_FLAGS)' > $@; \
	elif [ -n "$$CI" ]; then \
	  echo "ERRORE: $(CC) senza AddressSanitizer/UBSan funzionanti (SAN_FLAGS): in CI i test rotondi li vogliono"; exit 1; \
	else echo > $@; echo "AVVISO: $(CC) senza AddressSanitizer/UBSan funzionanti: test rotondi compilati senza"; fi

# Tabella, offset, espansione e i due CRC condivisi con tools/photo_prep.py. round_geom.c non ha condizioni di piattaforma.
SRC_GEOM = test_round_geom.c $(SRC_DIR)/round_geom.c $(SRC_DIR)/photo_codec.c $(SRC_DIR)/crc.c
$(OUT)/test_round_geom: $(SRC_GEOM) $(ROUND_HDRS) | $(OUT)
	$(CC) $(CFLAGS) -o $@ $(SRC_GEOM)
$(OUT)/test_round_geom_asan: $(SRC_GEOM) $(ROUND_HDRS) $(SAN_OK) | $(OUT)
	$(CC) $(CFLAGS) $$(cat $(SAN_OK)) -o $@ $(SRC_GEOM)

# I casi raw6/raw1 di sempre, piu' il formato 3: ha una lunghezza (solo qui) e non si decodifica.
$(OUT)/test_photo_codec_round: test_photo_codec.c $(C_CODEC_R) $(SRC_DIR)/crc.c $(ROUND_HDRS) $(SAN_OK) | $(OUT)
	$(ROUND_CC) -o $@ test_photo_codec.c $(C_CODEC_R) $(SRC_DIR)/crc.c

$(OUT)/test_luma_round: test_luma_round.c $(SRC_DIR)/luma.c $(SRC_DIR)/round_geom.c $(ROUND_HDRS) $(SAN_OK) | $(OUT)
	$(ROUND_CC) -o $@ test_luma_round.c $(SRC_DIR)/luma.c $(SRC_DIR)/round_geom.c

# ui_photo_rnd.c INALTERATO, con bitmap, disegno e framebuffer rotondo finti (shim/gfx_fake.c, -DSHIM_GFX) e sync_proto.c,
# storage.c veri. _check = build di prova GALLERIA_DEBUG_ROUND=1; _alarm = =2, il guasto voluto: l'allarme deve suonare.
SRC_PHOTO_R = test_photo_round.c shim/pebble_shim.c shim/gfx_fake.c $(SRC_DIR)/ui_photo_rnd.c $(SRC_DIR)/sync_proto.c $(C_CODEC_R) $(C_STORE)
$(OUT)/test_photo_round: $(SRC_PHOTO_R) shim/gfx_fake.h $(ROUND_HDRS) $(SAN_OK) | $(OUT)
	$(ROUND_CC) -DSHIM_GFX -o $@ $(SRC_PHOTO_R)
$(OUT)/test_photo_round_check: $(SRC_PHOTO_R) shim/gfx_fake.h $(ROUND_HDRS) $(SAN_OK) | $(OUT)
	$(ROUND_CC) -DSHIM_GFX -DGALLERIA_DEBUG_ROUND=1 -DGALLERIA_LOG_VERBOSE=1 -o $@ $(SRC_PHOTO_R)
$(OUT)/test_photo_round_alarm: $(SRC_PHOTO_R) shim/gfx_fake.h $(ROUND_HDRS) $(SAN_OK) | $(OUT)
	$(ROUND_CC) -DSHIM_GFX -DGALLERIA_DEBUG_ROUND=2 -o $@ $(SRC_PHOTO_R)

# Le suite di sempre con il formato nativo 3 (40.680 B, 159 chunk, 10 messaggi): cambiano solo le costanti in testa al file.
$(OUT)/test_storage_round: test_storage.c shim/pebble_shim.c $(C_STORE) $(ROUND_HDRS) $(SAN_OK) | $(OUT)
	$(ROUND_CC) -o $@ test_storage.c shim/pebble_shim.c $(C_STORE)

$(OUT)/test_sync_proto_round: test_sync_proto.c shim/pebble_shim.c $(SRC_DIR)/sync_proto.c $(C_CODEC_R) $(C_STORE) $(ROUND_HDRS) $(SAN_OK) | $(OUT)
	$(ROUND_CC) $(WRAP_QUOTA) -o $@ test_sync_proto.c shim/pebble_shim.c $(SRC_DIR)/sync_proto.c $(C_CODEC_R) $(C_STORE)

SRC_MODEL_R = shim/pebble_shim.c shim/ui_fake.c $(SRC_DIR)/model.c $(SRC_DIR)/rotation.c $(C_CODEC_R) $(C_STORE)
$(OUT)/test_model_round: test_model.c $(SRC_MODEL_R) shim/ui_fake.h $(ROUND_HDRS) $(SAN_OK) | $(OUT)
	$(ROUND_CC) -o $@ test_model.c $(SRC_MODEL_R)

SRC_SYNC_R = test_sync.c $(SRC_DIR)/sync.c $(SRC_DIR)/sync_proto.c $(SRC_MODEL_R)
$(OUT)/test_sync_round: $(SRC_SYNC_R) shim/ui_fake.h $(ROUND_HDRS) $(SAN_OK) | $(OUT)
	$(ROUND_CC) -o $@ $(SRC_SYNC_R)
$(OUT)/test_sync_timing_round: $(SRC_SYNC_R) shim/ui_fake.h $(ROUND_HDRS) $(SAN_OK) | $(OUT)
	$(ROUND_CC) -DGALLERIA_DEBUG_TIMING=1 -o $@ $(SRC_SYNC_R)

# ---- S22: l'ora dentro lo schermo (test_ui_time.c) ----
# ui_time.c, ui_time_rnd.h, ui_digits.c e luma.c INALTERATI con un disegno finto (shim/ui/pebble.h, shim/ui_gfx_fake.c). I testi di sistema
# hanno solo le misure (shim/sysfont_metrics.h, da tools/gen_sysfont_metrics.py: nessun pixel di PebbleOS nel repo); le cifre i pixel veri
# dei PNG di resources/digits, riscritti in $(OUT)/strip_ink.h quando cambiano. Per quelli serve Pillow: se manca, lo strumento lo dice e
# make si ferma, perche' un test saltato qui non lo noterebbe nessuno.
STRIP_INK  = shim/gen_strip_ink.py
DIGITS_DIR = ../resources/digits
UI_CC      = $(CC) -Ishim/ui -Ishim -I. -I$(OUT) $(CFLAGS) -D_GNU_SOURCE -DPBL_HEALTH
SRC_UI     = test_ui_time.c shim/ui_gfx_fake.c $(addprefix $(SRC_DIR)/,ui_time.c ui_digits.c luma.c timefmt.c datefmt.c round_geom.c)
UI_DEPS    = $(SRC_UI) shim/ui/pebble.h shim/ui_gfx_fake.h shim/sysfont_metrics.h $(OUT)/strip_ink.h $(ROUND_HDRS)

$(OUT)/strip_ink.h: $(STRIP_INK) $(wildcard $(DIGITS_DIR)/*.png) | $(OUT)
	$(PYTHON) $(STRIP_INK) --digits $(DIGITS_DIR) --out $@

$(OUT)/test_ui_time: $(UI_DEPS) | $(OUT)
	$(UI_CC) -DPBL_COLOR -o $@ $(SRC_UI) -lm
$(OUT)/test_ui_time_flint: $(UI_DEPS) | $(OUT)
	$(UI_CC) -DPBL_BW -o $@ $(SRC_UI) -lm
$(OUT)/test_ui_time_round: $(UI_DEPS) $(SAN_OK) | $(OUT)
	$(UI_CC) $(ROUND_DEFS) $$(cat $(SAN_OK)) -O2 -o $@ $(SRC_UI) -lm
$(OUT)/test_ui_time_round_alarm: $(UI_DEPS) | $(OUT)
	$(UI_CC) $(ROUND_DEFS) -DGALLERIA_DEBUG_GEOM=2 -DEXPECT_RED -o $@ $(SRC_UI) -lm

$(OUT)/ui_time_geo_round: $(UI_DEPS) | $(OUT)
	$(UI_CC) $(ROUND_DEFS) -DGALLERIA_DEBUG_GEOM=1 -o $@ $(SRC_UI) -lm
geo-round: $(OUT)/ui_time_geo_round

# ---- S23: l'anteprima della config page contro l'orologio, pixel per pixel (test_preview_oracle.js) ----
# preview_oracle.c compila INALTERATI ui_time.c, ui_time_rnd.h, ui_digits.c, luma.c e round_geom.c con il disegno finto di S22; --wrap vi
# aggiunge la foto e i pixel delle cifre (dai PNG delle strip: serve Pillow, come per test_ui_time). Un programma per piattaforma.
SRC_ORACLE  = preview_oracle.c shim/ui_gfx_fake.c $(addprefix $(SRC_DIR)/,ui_time.c ui_digits.c luma.c timefmt.c datefmt.c round_geom.c)
ORACLE_DEPS = preview_oracle.c $(filter-out test_ui_time.c,$(UI_DEPS)) $(SAN_OK)
ORACLE_WRAP = -Wl,--wrap=ui_photo_draw_full -Wl,--wrap=graphics_draw_bitmap_in_rect
ORACLES     = $(OUT)/preview_oracle $(OUT)/preview_oracle_flint $(OUT)/preview_oracle_round

$(OUT)/preview_oracle: $(ORACLE_DEPS) | $(OUT)
	$(UI_CC) -DPBL_COLOR $$(cat $(SAN_OK)) $(ORACLE_WRAP) -o $@ $(SRC_ORACLE) -lm
$(OUT)/preview_oracle_flint: $(ORACLE_DEPS) | $(OUT)
	$(UI_CC) -DPBL_BW $$(cat $(SAN_OK)) $(ORACLE_WRAP) -o $@ $(SRC_ORACLE) -lm
$(OUT)/preview_oracle_round: $(ORACLE_DEPS) | $(OUT)
	$(UI_CC) $(ROUND_DEFS) $$(cat $(SAN_OK)) $(ORACLE_WRAP) -o $@ $(SRC_ORACLE) -lm

previewtest: $(ORACLES)
	@if command -v $(NODE) >/dev/null 2>&1; then echo "== test_preview_oracle.js"; $(NODE) test_preview_oracle.js $(OUT); \
	else echo "previewtest: $(NODE) non trovato, saltato"; fi


# Autotest del tool Python (pack6/pack1/CRC32 contro i vettori noti; nessuna foto necessaria).
# D165 (22/11/2026): anche tools/pbw_info.py --selftest (.pbw sintetici in memoria, solo stdlib; tools/README.md §20).
# AF (25/12/2026): e tools/gate/looks_parse.py --selftest (parser del caso degli aspetti per foto del gate; serve Pillow).
PBW_INFO = ../../../tools/pbw_info.py
LOOKS_PARSE = ../../../tools/gate/looks_parse.py
# S21 (Round 2): la tabella del cerchio (generata in src/c/round_table.h), l'equivalenza del codice macchina e il lettore dei log
# del gate di gabbro. Senza la guardia «assente, saltato»: se uno di questi file non c'e' (dimenticato in un commit) make fallisce.
GEN_ROUND = ../../../tools/gen_round_table.py
ELF_EQUIV = ../../../tools/gate/elf_equiv.py
ROUND_PARSE = ../../../tools/gate/round_parse.py
ESTRAI_SAVE = ../../../tools/gate/estrai_save.py   # S23: i payload mandati dalla config page, da /save.json del dev server (oracolo dei passi P)
# S22: le misure dei font di sistema; il selftest confronta la tabella del repo con quelle prese in emulatore (shim/sysfont_probe.txt).
GEN_SYSFONT = ../../../tools/gen_sysfont_metrics.py
# S22: le foto a tinta unita e i fogli di scatti del gate di gabbro. Vogliono Pillow: stanno dopo STRIP_INK, che se manca ferma make con un messaggio chiaro.
GEN_TINTE = ../../../tools/gate/gen_tinte.py
FOGLIO = ../../../tools/gate/foglio.py
pyselftest:
	$(PYTHON) $(PHOTO_PREP) --selftest
	@if [ -f $(BUILD_I18N) ]; then $(PYTHON) $(BUILD_I18N) --selftest; else echo "pyselftest: $(BUILD_I18N) assente, saltato"; fi
	@if [ -f $(GLOSS_CHECK) ]; then $(PYTHON) $(GLOSS_CHECK) --selftest; else echo "pyselftest: $(GLOSS_CHECK) assente, saltato"; fi
	@if [ -f $(PBW_INFO) ]; then $(PYTHON) $(PBW_INFO) --selftest; else echo "pyselftest: $(PBW_INFO) assente, saltato"; fi
	@if [ -f $(LOOKS_PARSE) ]; then $(PYTHON) $(LOOKS_PARSE) --selftest; else echo "pyselftest: $(LOOKS_PARSE) assente, saltato"; fi
	$(PYTHON) $(GEN_ROUND) --selftest
	$(PYTHON) $(ELF_EQUIV) --selftest
	$(PYTHON) $(ROUND_PARSE) --selftest
	$(PYTHON) $(ESTRAI_SAVE) --selftest
# S23 (lente L5): l'autotest di build_config_page.py prova anche la guardia sulle chiavi morte (D271): pagecheck fa solo --check, che non
# dice se la guardia funziona ancora. (Quello di round_geom.py gira gia' dentro gen_round_table.py --selftest.)
	$(PYTHON) $(BUILD_PAGE) --selftest
	$(PYTHON) $(GEN_SYSFONT) --selftest
	$(PYTHON) $(STRIP_INK) --selftest
	$(PYTHON) $(GEN_PREVIEW_FIXTURE) --selftest
	$(PYTHON) $(GEN_TINTE) --selftest
	$(PYTHON) $(FOGLIO) --selftest

# Test node del PKJS: base64url (src/pkjs/b64.js + fixture test/fixture_photo.js generata da
# ./gen_sync_fixture.py), album (S5b: src/pkjs/album.js + crc.js), motore di sync (S5b:
# src/pkjs/sync.js con l'orologio finto shim/fakewatch.js) e smoke test end-to-end di index.js.
# NODE_PATH=shim risolve require('message_keys') (chiavi generate dall'SDK) e gli shim.
# Node non è una dipendenza dell'SDK: se manca, avvisa e non fa fallire il make.
# S12: test_preview.js (anteprima della config page) sta nella lista come gli altri: il ciclo qui
# sotto salta i file assenti, quindi finche' V1 non lo scrive il target resta verde. S21: test_formats.js no, deve esserci.
JSTESTS = test_b64.js test_album.js test_formats.js test_sync_engine.js smoke_s5b.js test_index_retry.js test_devstorage.js test_devpage.js test_pipeline.js test_preview.js test_page.js
jstest:
	@if command -v $(NODE) >/dev/null 2>&1; then \
	  for t in $(JSTESTS); do \
	    if [ -f $$t ]; then echo "== $$t"; NODE_PATH=shim $(NODE) $$t || exit 1; \
	    elif [ $$t = test_formats.js ]; then echo "jstest: $$t assente"; exit 1; else echo "jstest: $$t assente, saltato"; fi; \
	  done; \
	else echo "jstest: $(NODE) non trovato, test JS saltati"; fi

# Autotest del dev server di S5b (tools/galleria_devserver.py --selftest): avvia un server su
# porta effimera con 3 PNG sintetici ed esercita ogni endpoint (Pillow per le immagini).
DEVSERVER = ../../../tools/galleria_devserver.py
devtest:
	@if [ -f $(DEVSERVER) ]; then $(PYTHON) $(DEVSERVER) --selftest; else echo "devtest: $(DEVSERVER) assente, saltato"; fi

# Revisione 29/08 (F11): durabilità del localStorage di pypkjs (dbm.dumb) con removeItem+setItem e
# SIGKILL simulato (os._exit): solo stdlib.
dumbtest:
	@if [ -f test_dumb_durability.py ]; then $(PYTHON) test_dumb_durability.py; else echo "dumbtest: test_dumb_durability.py assente, saltato"; fi

$(OUT):
	mkdir -p $(OUT)

clean:
	rm -rf $(OUT)

# S6: la config page inlinata (src/pkjs/config_page.js) e la fixture del round trip (fixture_page.js)
# sono generate: --check fallisce se non sono aggiornate rispetto a src/pkjs/config/ e photo_prep.py.
BUILD_PAGE = ../../../tools/build_config_page.py
BUILD_I18N = ../../../tools/build_i18n.py   # S10: messages.json -> src/pkjs/i18n.js + test/fixture_i18n.js (--check)
BROWSER_TOOL = ../../../tools/galleria_browser.py
# UX-2 (D95): `gen_font_previews.py` non e' piu' nella build (la pagina non mostra piu' la PNG
# «12:34»: previews.js cancellato, tag fuori da page.html, nome fuori da SCRIPT_ORDER), quindi
# il suo --check e' uscito da pagecheck. Il tool resta in tools/ (vedi tools/README.md Sec.14).
# S12 (D45/D48): le maschere delle cifre (src/pkjs/digit_masks.js) e la fixture dell'anteprima sono
# generate. gen_digits.py rasterizza i TTF, quindi vuole l'interprete del pebble-tool (freetype-py):
# se manca, il controllo viene saltato con un avviso (il python3 di sistema basta invece alla fixture,
# che rilegge le maschere dal .js). La tabella delle metriche finisce in $(OUT)/gen_digits_check.log:
# a video vanno solo le ultime righe, tutto il log se il controllo fallisce.
GEN_DIGITS = ../../../tools/gen_digits.py
GEN_PREVIEW_FIXTURE = gen_preview_fixture.py
PEBBLE_PY ?= $(HOME)/.local/share/uv/tools/pebble-tool/bin/python
DIGITS_ARGS = --fonts-dir ../resources/fonts --out ../resources/digits \
              --header ../src/c/digit_metrics.h --masks-js ../src/pkjs/digit_masks.js \
              --fit-width --no-colon-b --pack

pagecheck:
	@if [ -f $(BUILD_I18N) ]; then $(PYTHON) $(BUILD_I18N) --check; else echo "pagecheck: $(BUILD_I18N) assente, saltato"; fi
	@if [ -f $(BUILD_PAGE) ]; then $(PYTHON) $(BUILD_PAGE) --check; else echo "pagecheck: $(BUILD_PAGE) assente, saltato"; fi
	@if [ -f gen_page_fixture.py ]; then $(PYTHON) gen_page_fixture.py --check; else echo "pagecheck: gen_page_fixture.py assente, saltato"; fi
	@mkdir -p $(OUT); if [ -x $(PEBBLE_PY) ] && [ -f $(GEN_DIGITS) ]; then \
	  if $(PEBBLE_PY) $(GEN_DIGITS) --check $(DIGITS_ARGS) > $(OUT)/gen_digits_check.log 2>&1; then \
	    tail -n 2 $(OUT)/gen_digits_check.log; \
	  else cat $(OUT)/gen_digits_check.log; exit 1; fi; \
	else echo "pagecheck: $(PEBBLE_PY) assente, gen_digits.py --check saltato (maschere non verificate)"; fi
	@if [ -f $(GEN_PREVIEW_FIXTURE) ]; then $(PYTHON) $(GEN_PREVIEW_FIXTURE) --check; else echo "pagecheck: $(GEN_PREVIEW_FIXTURE) assente, saltato"; fi
	@$(PYTHON) $(GEN_ROUND) --check
	@$(PYTHON) $(GEN_SYSFONT) --check
# Le tre tripwire testuali qui sotto sono nate quando ui_time.c non si compilava su host. Da S22 gli stessi punti hanno anche una prova
# vera in test_ui_time.c (test_color, test_battery_and_language); restano perche' costano nulla e indicano la riga. main.c su host
# continua a non compilarsi: per la sua guardia della batteria la tripwire e' l'unico controllo.
# S14 (D140): regola dell'alone automatico (`>= LUMA_HALO_PCT` in prv_apply_text_style): le copie di luma.c hanno il
# loro pin in test_luma.c e test_luma_round.c. Esce 1 se una torna a `>`. S21: in luma.c le copie sono DUE, 8 bit e
# raw6r del Round 2; si contano, perche' un grep da solo sarebbe contento anche con una sola.
	@if grep -qF ') >= LUMA_HALO_PCT;' $(SRC_DIR)/ui_time.c && [ "$$(grep -cF 'r->halo = r->bad_pct >= LUMA_HALO_PCT;' $(SRC_DIR)/luma.c)" = 2 ]; then \
	  echo "pagecheck: alone automatico >= LUMA_HALO_PCT in ui_time.c e luma.c (D140; due copie in luma.c, S21)"; \
	else echo "pagecheck: regola dell'alone (>= LUMA_HALO_PCT, D140) cambiata in ui_time.c o luma.c"; exit 1; fi
# S21 (D230, D236): il ramo rotondo della luma. Senza di lui il Round 2 leggerebbe la foto a 6 bit come se fosse a 8
# (ui_photo_data da' stride 0): colore del testo a caso, nessun errore. S22: si guarda solo dentro prv_compute_luma, perche' la
# stessa riga sotto un altro #if del file non basta.
	@if sed -n '/^static void prv_compute_luma(void) {/,/^}/p' $(SRC_DIR)/ui_time.c | grep -A1 -F '#if defined(PBL_ROUND)' \
	  | grep -qF 'luma_compute_raw6r(data, band, &s_luma);'; then \
	  echo "pagecheck: ramo rotondo della luma in ui_time.c (S21)"; \
	else echo "pagecheck: ramo PBL_ROUND di prv_compute_luma (luma_compute_raw6r) sparito da ui_time.c"; exit 1; fi
# S18 (D173, D175): anche il cablaggio C del mese in lingua automatica (B1) e le due guardie della batteria (B3)
# stanno in ui_time.c e main.c. Tripwire testuale sui punti che il collaudo in emulatore ha verificato (hook
# GALLERIA_DEBUG_AUTO_LANG, emu-battery): la data al livello 0 passa da prv_auto_month, la sonda e' su DICEMBRE,
# il log porta mon=, l'hook finge il locale anche per il separatore delle migliaia, la UI esce subito se
# percentuale e carica non cambiano, main.c logga solo sui cambi. Esce 1 se una riga sparisce o cambia: chi la
# tocca di proposito aggiorna qui e rifa' il collaudo in emulatore.
	@if grep -qF 'prv_auto_month(t, mon, sizeof(mon))' $(SRC_DIR)/ui_time.c \
	  && grep -qF 'probe.tm_mon = 11;' $(SRC_DIR)/ui_time.c \
	  && grep -qF '"ui_time: lang=%u sep=%d mon=%c"' $(SRC_DIR)/ui_time.c \
	  && grep -qF 'auto_lang = GALLERIA_DEBUG_AUTO_LANG;' $(SRC_DIR)/ui_time.c \
	  && grep -qF 'const bool same = state.charge_percent == s_batt.charge_percent && state.is_charging == s_batt.is_charging;' $(SRC_DIR)/ui_time.c \
	  && grep -A1 -F '  if (same) {' $(SRC_DIR)/ui_time.c | grep -qF 'return;' \
	  && grep -qF 'if (state.charge_percent != s_batt_logged.charge_percent || state.is_charging != s_batt_logged.is_charging' $(SRC_DIR)/main.c; then \
	  echo "pagecheck: cablaggio C di S18 presente (mese in automatico D173, batteria D175)"; \
	else echo "pagecheck: cablaggio C di S18 (mese in automatico D173 / batteria D175) cambiato in ui_time.c o main.c"; exit 1; fi
# S22: ui_time_rnd.h e' l'ora dello schermo rotondo, ma il suo ramo #else da' alle macro RND_* i valori per Pebble Time 2 e Pebble 2 Duo, che
# devono valere «zero o niente»: una modifica fatta per il Round 2 e finita li' sposterebbe l'ora sugli altri due. Si confrontano tutte le
# righe del preprocessore fra quell'#else e `#endif /* PBL_ROUND */` (commenti e spazi doppi a parte): una cambiata, tolta o aggiunta = rosso.
	@got=$$(awk '/^#else/ { b = ""; on = 1; next } \
	    /^#endif \/\* PBL_ROUND \*\// { if (on) { printf "%s", b } exit } \
	    on && /^[ \t]*#/ { gsub(/\/\*[^*]*\*\//, ""); gsub(/[ \t]+/, " "); sub(/^ /, ""); sub(/ $$/, ""); b = b $$0 "\n" }' $(SRC_DIR)/ui_time_rnd.h); \
	want=$$(printf '%s\n' '#define RND_LAYOUT() ((void)0)' '#define RND_PICK() ((void)0)' '#define RND_TAKES(call) ((void)0)' \
	    '#define RND_AY_TOP 0' '#define RND_INFO_MX MARGIN_X' '#define RND_COMPACT_DY(dy) (dy)' '#define RND_AFTER_DRAW(ctx) ((void)0)'); \
	if [ "$$got" = "$$want" ]; then \
	  echo "pagecheck: macro RND_* di ui_time_rnd.h a zero o niente sugli schermi rettangolari (S22)"; \
	else echo "pagecheck: le macro RND_* di ui_time_rnd.h per gli schermi rettangolari (ramo #else) sono cambiate. Trovate:"; echo "$$got"; \
	  echo "attese:"; echo "$$want"; \
	  echo "Pebble Time 2 e Pebble 2 Duo cambierebbero: se e' voluto, aggiornare la tripwire e rifare elf_equiv.py confronta e il gate di emery e flint"; \
	  exit 1; fi
# S23 (D271): anche test/fixture_photo.js (foto sintetica raw6/raw1/raw6r dei test node): prima nessuno la controllava. Sta in fondo
# perche' vuole Pillow: se manca lo dice chiaro e pagecheck fallisce, ma i controlli qui sopra hanno gia' girato.
	@if $(PYTHON) -c "import PIL" 2>/dev/null; then $(PYTHON) gen_sync_fixture.py --check > $(OUT)/gen_sync_fixture_check.log 2>&1 \
	    && tail -n 1 $(OUT)/gen_sync_fixture_check.log || { cat $(OUT)/gen_sync_fixture_check.log; exit 1; }; \
	else echo "pagecheck: manca Pillow (pacchetto python3-pil): gen_sync_fixture.py --check non si puo' fare"; exit 1; fi

# UX-4 (D132): tripwire del glossario. La tabella «viva» di docs/design/galleria-s10-i18n.md §3 deve
# coprire TUTTE le chiavi di i18n/messages.json con gli stessi testi, parola per parola: il tool
# (solo stdlib) esce 1 elencando le chiavi mancanti o in piu', le righe che non si allineano alle
# chiavi e le celle con parole diverse; le differenze di sola forma le stampa e basta. Il suo
# --selftest sta in `pyselftest`. Uso e formato della tabella: tools/README.md §19.
GLOSS_CHECK = ../../../tools/galleria_gloss_check.py
glosscheck:
	@if [ -f $(GLOSS_CHECK) ]; then $(PYTHON) $(GLOSS_CHECK); else echo "glosscheck: $(GLOSS_CHECK) assente, saltato"; fi

# S8: riepilogo dei log catturati sull'orologio reale (tools/galleria_logstats.py): autotest del tool
# (--selftest, solo stdlib) + test_logstats.py sulle fixture in fixtures/logs/. Saltato se i file mancano.
LOGSTATS = ../../../tools/galleria_logstats.py
logstats:
	@if [ -f $(LOGSTATS) ]; then $(PYTHON) $(LOGSTATS) --selftest; else echo "logstats: $(LOGSTATS) assente, saltato"; fi
	@if [ -f test_logstats.py ]; then $(PYTHON) test_logstats.py; else echo "logstats: test_logstats.py assente, saltato"; fi

# S8: test card per soglie luma/LUT (tools/gen_test_cards.py): --selftest + --check in una dir temporanea.
cards:
	@if [ -f test_cards.py ]; then $(PYTHON) test_cards.py; else echo "cards: test_cards.py assente, saltato"; fi

# Autotest del client WebDriver (S6): serve Firefox + geckodriver; non fa parte di `all`.
browsertest:
	@if [ -f $(BROWSER_TOOL) ]; then $(PYTHON) $(BROWSER_TOOL) --selftest; else echo "browsertest: $(BROWSER_TOOL) assente, saltato"; fi

# S20 (D196): la config page vera, dai sorgenti, si comporta allo stesso modo con e senza la CSP che
# l'app Pebble applica con il manifest 2. Servono Firefox, geckodriver e node; --fetch-guard scarica
# realm_guard.js (GPL-3.0, mai nel repo) solo se manca. Non fa parte di `all` (come browsertest).
CSP_TOOL = ../../../tools/galleria_csp_check.py
csptest:
	@if [ -f $(CSP_TOOL) ]; then $(PYTHON) $(CSP_TOOL) --fetch-guard; else echo "csptest: $(CSP_TOOL) assente, saltato"; fi

# S12 (D48, revisione rv): mutation testing di src/pkjs/config/preview.js. Ogni mutante di
# mutants_preview.js viene applicato a una copia in $(OUT) e test_preview.js deve diventare rosso
# (GAL_PREVIEW=copia); esce 1 se un mutante sopravvive. Non fa parte di `all` (come browsertest).
mutants:
	@mkdir -p $(OUT); if command -v $(NODE) >/dev/null 2>&1; then GAL_MUT_OUT=$(OUT) $(NODE) mutants_preview.js; else echo "mutants: $(NODE) non trovato, saltato"; fi

.PHONY: all ctest geo-round clean pyselftest jstest previewtest devtest dumbtest pagecheck glosscheck logstats cards browsertest csptest mutants FORCE
