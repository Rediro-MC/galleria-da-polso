#!/usr/bin/env python3
"""test_logstats.py — S8: test di `tools/galleria_logstats.py` sulle fixture reali.

Esegue il tool come processo separato (subprocess, `sys.executable`) sui log catturati in
`fixtures/logs/` e confronta i numeri con quelli contati a mano nei file, sia nella resa
testuale sia nel JSON (`--json -`). Copre anche i codici di uscita (file inesistente = 2,
file vuoto = 0), i filtri `--since/--until`, `--threshold-ms` e `--md`.

Esecuzione: `python3 test_logstats.py` con cwd = questa cartella (lo lancia
`make -C apps/galleria/test logstats`, che prima esegue `galleria_logstats.py --selftest`).
I percorsi sono comunque ricavati da __file__, quindi funziona da qualunque cartella.
Stampa 'test_logstats: N ok, M falliti' ed esce con 1 se qualcosa fallisce. Solo stdlib.

`prova_avvio_uscita` copre la sezione 13 (build M): le righe `init:`/`deinit:` e la riga di
migrazione del manifest sulle due fixture nuove (`run_s8_emu_m_init_emery.log`,
`run_s8_emu_m_deinit_restart.log`), e verifica che su tutte le fixture precedenti la sezione resti
vuota — gli altri numeri delle fixture vecchie sono quelli di sempre, controllati uno per uno dalle
prove che c'erano gia'.

Nota: le fixture nuove che venissero aggiunte a `fixtures/logs/` non rompono il test — i
controlli nominano i file uno per uno e l'unico controllo su tutta la cartella guarda solo il
codice di uscita e la presenza delle 12 sezioni.

Le fixture reali hanno un solo `heap main` per file, quindi il caso "riavvio in mezzo al log"
(heap, batteria, sync e stato BT su tutti e due gli avvii) si prova su un log sintetico scritto
in una cartella temporanea da `prova_riavvio_in_mezzo`: pendenze e durate non devono mai
attraversare un riavvio."""
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile

QUI = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.normpath(os.path.join(QUI, '..', '..', '..', 'tools', 'galleria_logstats.py'))
LOGS = os.path.join(QUI, 'fixtures', 'logs')

SINCRO = 'run_s7_emery_b_synced.log'
RIAVVIO = 'run_s7_emery_b_synced_restart.log'
BT_OFF = 'run_s7_emery_a_bt_off.log'
SCOSSA = 'run_s7_emery_a_shake_b.log'
QV = 'run_s7_emery_b_qv.log'
ANTON = 'run_s7_timing_a_anton_emery.log'
ANTON_TICK = 'run_s7_timing_a_anton_emery_tick.log'
LECO = 'run_s7_timing_a_leco_flint.log'
TOOL540 = 'run_tool540_emery.log'
LECO_TICK = 'run_s7_timing_a_leco_flint_tick.log'
S8_M = 'run_s8_emu_m_newlines.log'          # build M in emulatore (righe nuove di S8)
S8_INIT = 'run_s8_emu_m_init_emery.log'     # build M 04/09: riga `init:` + migrazione schema 1->2
S8_DEINIT = 'run_s8_emu_m_deinit_restart.log'   # `deinit:` di un avvio e `init:` di quello dopo
# Estratto (63 righe, 04/09) del log dell'OROLOGIO REALE run_s8_10_fresh.log: le righe PKJS
# hanno il prefisso dell'app Pebble (`Galleria:193:28) `), non quello di pypkjs.
S8_TELEFONO = 'run_s8_phone_fresh.log'
# SINTETICA (S18, 24/12/2026): righe nuove della 1.1.0 nel formato di S8_TELEFONO, non una cattura.
S18 = 'run_s18_sintetico.log'

# SINTETICA (AF, 25/12/2026): righe degli aspetti per foto, formati di src/c/; non una cattura.
AF = 'run_af_sintetico.log'

# Fixture PRECEDENTI alle righe `init:`/`deinit:` (build di produzione o build M piu' vecchia):
# la sezione 13 deve restare vuota e tutti gli altri numeri devono essere quelli di prima.
SENZA_BUILD_M = [SINCRO, RIAVVIO, BT_OFF, SCOSSA, QV, ANTON, ANTON_TICK, LECO, LECO_TICK,
                 TOOL540, S8_M]
# Tutte le registrazioni precedenti a S18: nessuna deve guadagnare eventi o anomalie di S18.
PRIMA_DI_S18 = SENZA_BUILD_M + [S8_INIT, S8_DEINIT, S8_TELEFONO]


class Prova(object):
    """Raccoglitore di controlli: uguale()/vero() non fermano il test, contano i falliti."""

    def __init__(self):
        self.ok = 0
        self.falliti = []

    def vero(self, condizione, descrizione):
        if condizione:
            self.ok += 1
        else:
            self.falliti.append(descrizione)

    def uguale(self, ottenuto, atteso, descrizione):
        if ottenuto == atteso:
            self.ok += 1
        else:
            self.falliti.append('%s: atteso %r, ottenuto %r' % (descrizione, atteso, ottenuto))


def esegui(argomenti):
    """Lancia il tool e ritorna (codice, stdout, stderr)."""
    p = subprocess.run([sys.executable, TOOL] + argomenti, stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE, universal_newlines=True)
    return p.returncode, p.stdout, p.stderr


def log(*nomi):
    return [os.path.join(LOGS, n) for n in nomi]


def dati(nomi, extra=None):
    """JSON del riepilogo dei file indicati (lista di nomi in fixtures/logs/)."""
    codice, out, err = esegui(log(*nomi) + ['--json', '-'] + (extra or []))
    assert codice == 0, 'uscita %d per %s: %s' % (codice, nomi, err)
    return json.loads(out)


# ---------------------------------------------------------------- controlli


def prova_uscite(p):
    codice, out, _ = esegui(['--selftest'])
    p.uguale(codice, 0, 'selftest del tool')
    p.vero('falliti' in out, 'selftest stampa il riepilogo')
    codice, _, err = esegui([os.path.join(LOGS, 'non_esiste.log')])
    p.uguale(codice, 2, 'file inesistente -> 2')
    p.vero('inesistente' in err, 'messaggio del file inesistente')
    codice, _, _ = esegui([])
    p.uguale(codice, 2, 'nessun file -> 2')
    codice, _, _ = esegui(log(SINCRO) + ['--since', '10:46'])
    p.uguale(codice, 2, '--since malformato -> 2')
    with tempfile.TemporaryDirectory() as d:
        vuoto = os.path.join(d, 'vuoto.log')
        open(vuoto, 'w').close()
        codice, out, _ = esegui([vuoto])
        p.uguale(codice, 0, 'file vuoto -> 0')
        p.vero('nessun evento riconosciuto' in out, 'file vuoto: nessun evento riconosciuto')
        # righe sconosciute (formati S5a-S6) ignorate senza errore
        vecchio = os.path.join(d, 'vecchio.log')
        with open(vecchio, 'w') as fh:
            fh.write('[10:00:00] ui_time.c:1> tick: 3 ms\n[10:00:00] boh.c:9> formato ignoto\n'
                     'riga senza timestamp\n')
        codice, out, _ = esegui([vecchio])
        p.uguale(codice, 0, 'righe sconosciute -> 0')
        j = json.loads(esegui([vecchio, '--json', '-'])[1])
        p.uguale(j['rendering']['tick']['n'], 1, 'un tick senza draw')
        p.uguale(j['righe']['ignorate'], 2, 'due righe ignorate')


def prova_sync(p):
    """run_s7_emery_b_synced.log: 73 righe, 1 avvio, 2 END (ch max 49 avg 18 e 103/54)."""
    j = dati([SINCRO])
    p.uguale(j['righe']['totali'], 73, 'righe totali del log di sync')
    p.uguale(j['avvii']['n'], 1, 'un avvio')
    p.uguale(j['avvii']['riavvii_spontanei'], [], 'nessun riavvio spontaneo')
    p.uguale(j['avvii']['app_fault'], [], 'nessun App fault')
    p.uguale(j['orologio']['fw'], None, 'niente riga watch: nei log S7')
    p.uguale(j['orologio']['ui_time'][0]['band'], 109, 'fascia del layout B')
    p.uguale(sorted(j['heap']['fasi'].keys()),
             ['after first render', 'init', 'main', 'services', 'sync_end', 'window_load'],
             'fasi di heap presenti')
    p.uguale(j['heap']['fasi']['main']['primo_free'], 105752, 'heap main free')
    p.uguale(j['init']['storage'][0]['quota'], 1048576, 'quota persist')
    p.uguale(j['init']['sync_open'][0]['chunk'], 4096, 'chunk negoziato')
    end = j['sync']['end']
    p.uguale(len(end), 2, 'due righe sync: end')
    p.uguale([e['slot'] for e in end], [0, 1], 'slot delle due END')
    p.uguale([e['ch_max'] for e in end], [49, 103], 'ch max delle due END')
    p.uguale([e['ch_avg'] for e in end], [18, 54], 'ch avg delle due END')
    p.uguale([e['n'] for e in end], [9, 9], 'PHOTO_DATA per foto')
    p.uguale([e['commit_ms'] for e in end], [2, 5], 'ms di commit')
    p.uguale([e['photo_ms'] for e in end], [669, 0], 'ms per foto')
    p.uguale(end[0]['non_persist_ms'], 669 - 18 * 9, 'stima non-persist della prima foto')
    # la seconda END ha `photo 0` con avg 54 x 9: la stima verrebbe -486 (impossibile) -> n/d
    p.uguale(end[1]['non_persist_ms'], None, 'stima non-persist negativa -> None')
    p.uguale(end[1]['non_persist_grezzo'], -486, 'valore grezzo della stima impossibile')
    p.uguale([e['gap'] for e in end], [None, None], 'nessuna riga sync: gap in S7')
    p.uguale((j['sync']['foto_ok'], j['sync']['foto_fallite']), (2, 0), 'due foto ok')
    p.uguale(j['sync']['msg'], {'1': {'n': 1, 'code_non_zero': 0, 'esempi': []},
                                '3': {'n': 1, 'code_non_zero': 0, 'esempi': []},
                                '5': {'n': 2, 'code_non_zero': 0, 'esempi': []},
                                '9': {'n': 1, 'code_non_zero': 0, 'esempi': []},
                                '11': {'n': 1, 'code_non_zero': 0, 'esempi': []}},
             'sei righe sync: msg= per messaggio')
    p.uguale(len(j['sync']['durate']), 1, 'una sync')
    p.uguale((j['sync']['durate'][0]['durata_s'], j['sync']['durate'][0]['end']), (2, 2),
             'sync di 2 s con 2 END')
    p.uguale((j['sync']['durate'][0]['fine'], j['sync']['durate'][0]['completa']),
             ('10:46:52', True), 'la sync finisce sul SYNC_DONE (msg=9)')
    p.uguale(j['sync']['warning'], {}, 'nessun WARNING di sync')
    p.uguale(j['foto_persist']['righe'],
             [{'ora': '10:46:52', 'slot': 1, 'esito': 'ok', 'chunk': 134, 'ms': 7,
               'heap_used': 66064, 'heap_free': 39712}], 'unica lettura da persist')
    p.uguale(j['rendering']['draw'], {}, 'nessun draw (build di produzione)')
    p.uguale(sorted(j['rotazione'].keys()), ['album', 'init'], 'rotazione init e album')
    p.uguale(j['colore']['per_fg'], {'c0': 2}, 'due decisioni di colore, fg c0')
    p.uguale(j['pkjs']['tag'], {'[album]': 7, '[sync]': 41}, 'righe PKJS per tag')
    p.uguale(j['pkjs']['chunk_ack']['n'], 18, 'ack dei chunk (9 + 9)')
    p.uguale(j['pkjs']['chunk_ack']['max'], 146, 'ack piu lento')
    p.uguale(j['pkjs']['phonesim'], 0, 'nessuna riga PHONESIM')
    tipi = [e['tipo'] for e in j['pkjs']['eventi']]
    p.uguale(tipi.count('foto OK'), 2, 'due foto OK nel PKJS')
    p.uguale(tipi.count('foto k/n'), 2, 'due righe foto k/n')
    p.uguale(j['anomalie'], [], 'nessuna anomalia')


def prova_riavvio_e_bt_off(p):
    j = dati([RIAVVIO])
    p.uguale(j['init']['storage'][0]['schema'], 1, 'schema del persist scritto')
    p.uguale(j['init']['storage'][0]['manifest'], 'persist', 'manifest da persist')
    p.uguale(j['init']['storage'][0]['valid'], 2, 'due slot validi')
    p.uguale(j['foto_persist']['righe'][0]['ms'], 9, 'ms della foto letta al riavvio')
    p.uguale(j['foto_persist']['mismatch'], 0, 'nessun CRC MISMATCH')
    # due file distinti: il secondo `heap main` non e un riavvio spontaneo
    j2 = dati([SINCRO, RIAVVIO])
    p.uguale(j2['avvii']['n'], 2, 'due avvii in due file')
    p.uguale(j2['avvii']['riavvii_spontanei'], [], 'avvii in file diversi: nessuno spontaneo')
    p.uguale(len(j2['file']), 2, 'due file nel riepilogo')
    j3 = dati([BT_OFF])
    p.uguale(j3['orologio']['ui_time'][0]['bt'], 0, 'bt=0 nella riga ui_time')
    p.uguale(len(j3['anomalie']), 1, 'una anomalia PKJS (dev server irraggiungibile)')
    p.uguale(j3['anomalie'][0]['dove'], 'pkjs', 'anomalia lato telefono')
    p.uguale(j3['anomalie'][0]['sorgente'], None, 'nessun file C per un anomalia PKJS')
    p.uguale(j3['anomalie'][0]['n'], 1, 'anomalia vista una volta')
    p.uguale(j3['bt_batteria']['bt'], [], 'nessuna riga bt: connected= nei log S7')


def prova_scossa_e_qv(p):
    j = dati([SCOSSA])
    p.uguale(j['rotazione']['shake']['n'], 20, 'venti rotazioni da scossa')
    p.uguale(j['rotazione']['shake']['ultimo_slot'], 1, 'ultimo slot dopo le scosse')
    p.uguale(j['foto_persist']['ms']['n'], 20, 'venti letture da persist')
    p.uguale((j['foto_persist']['ms']['min'], j['foto_persist']['ms']['max']), (0, 7),
             'ms minimo e massimo delle letture')
    p.uguale(j['foto_persist']['ms']['media'], 5.8, 'media delle letture (115/20)')
    p.uguale(j['colore']['per_fg'], {'ff': 10, 'c0': 10}, 'dieci decisioni per colore')
    p.uguale(j['heap']['fasi']['shake']['n'], 20, 'venti righe heap shake')
    p.uguale(j['pkjs']['phonesim'], 12, 'dodici righe PHONESIM')
    p.uguale(j['pkjs']['tag'], {}, 'nessuna riga PKJS con tag')
    p.uguale(j['anomalie'], [], 'PHONESIM non e un anomalia')
    j2 = dati([QV])
    p.uguale(j2['heap']['fasi']['qv']['n'], 42, 'quarantadue righe heap qv')
    p.uguale(len(j2['colore']['righe']), 42, 'quarantadue righe luma')
    p.uguale(j2['colore']['per_fg'], {'ff': 42}, 'sempre testo bianco in Quick View')
    p.uguale(sorted({r['motivo'] for r in j2['colore']['righe']}), ['band'], 'luma(band)')
    p.uguale(j2['pkjs']['phonesim'], 24, 'ventiquattro righe PHONESIM')
    p.uguale(j2['anomalie'], [], 'le righe digits informative non sono anomalie')


def prova_timing(p):
    """run_s7_timing_a_anton_emery.log: 5 draw: e 2 tick:."""
    j = dati([ANTON])
    g = j['rendering']['draw']
    p.uguale(sorted(g.keys()), ['mode=1 full=0', 'mode=1 full=1'], 'due gruppi di draw')
    p.uguale(g['mode=1 full=0']['n'] + g['mode=1 full=1']['n'], 5, 'cinque righe draw')
    p.uguale(g['mode=1 full=0']['n'], 3, 'tre render parziali')
    p.uguale((g['mode=1 full=0']['min'], g['mode=1 full=0']['max']), (1, 2), 'ms dei parziali')
    p.uguale(g['mode=1 full=1']['media'], 2.5, 'media dei render pieni (3 e 2)')
    p.uguale(g['mode=1 full=0']['info']['n'], 0, 'niente campo info nei log S7')
    p.uguale(g['mode=1 full=0']['sopra_soglia'], 0, 'nessun render lento su emery')
    p.uguale(j['rendering']['tick']['n'], 2, 'due righe tick')
    p.uguale((j['rendering']['tick']['min'], j['rendering']['tick']['max']), (1, 4), 'ms dei tick')
    p.uguale(j['rendering']['sopra_soglia'], 0, 'nessun draw sopra i 10 ms')
    # i due file dello stesso gate si sommano
    j2 = dati([ANTON, ANTON_TICK])
    g2 = j2['rendering']['draw']
    p.uguale(g2['mode=1 full=0']['n'] + g2['mode=1 full=1']['n'], 7, 'sette draw nei due file')
    p.uguale(j2['rendering']['tick']['n'], 3, 'tre tick nei due file')
    # flint: tutti i render stanno sopra i 10 ms (obiettivo O4)
    j3 = dati([LECO])
    g3 = j3['rendering']['draw']
    p.uguale(g3['mode=0 full=0']['n'], 3, 'tre render parziali su flint')
    p.uguale(g3['mode=0 full=0']['sopra_soglia'], 3, 'tre render sopra i 10 ms')
    p.uguale(g3['mode=0 full=1']['sopra_soglia'], 2, 'due render pieni sopra i 10 ms')
    p.uguale(j3['rendering']['sopra_soglia'], 5, 'cinque draw sopra la soglia')
    j4 = dati([LECO], ['--threshold-ms', '30'])
    p.uguale(j4['rendering']['sopra_soglia'], 0, 'con --threshold-ms 30 nessun draw lento')
    p.uguale(j4['filtro']['threshold_ms'], 30, 'soglia nel JSON')
    p.uguale(j4['init']['sync_open'][0]['chunk'], 3072, 'chunk di flint')


def prova_s8_righe_nuove(p):
    """run_s8_emu_m_newlines.log: build M con le righe nuove di S8 (§2.3)."""
    if not os.path.isfile(os.path.join(LOGS, S8_M)):
        sys.stdout.write('test_logstats: %s assente, controlli S8 saltati\n' % S8_M)
        return
    j = dati([S8_M])
    p.uguale(j['orologio']['fw'], '4.33.2', 'firmware dalla riga watch:')
    p.uguale(j['orologio']['model'], 11, 'modello dalla riga watch:')
    p.uguale(len(j['bt_batteria']['batt']), 1, 'una riga batt:')
    p.uguale(j['bt_batteria']['batt'][0]['pct'], 100, 'batteria al 100%')
    p.uguale(j['bt_batteria']['pendenza_pct_ora'], None, 'un solo punto: nessuna pendenza')
    p.uguale(j['heap']['fasi']['tick']['n'], 3, 'tre righe heap tick')
    p.uguale(j['heap']['fasi']['tick']['pendenza_used_b_ora'], 0.0, 'heap tick stabile')
    end = j['sync']['end']
    p.uguale([e['gap'] for e in end],
             [{'n': 8, 'max': 1082, 'avg': 187}, {'n': 8, 'max': 124, 'avg': 79}],
             'due righe sync: gap attaccate alle END')
    p.uguale([e['gap_attendibile'] for e in end], [False, True],
             'gap della prima foto marcato n/d (1082 e 8x187 > photo 651: salto d\'orologio)')
    p.uguale([e['non_persist_ms'] for e in end], [651 - 21 * 9, 771 - 48 * 9],
             'stima non-persist delle due foto')
    g = j['rendering']['draw']
    p.uguale(g['mode=1 full=0']['n'], 6, 'sei render parziali')
    p.uguale(g['mode=1 full=1']['n'], 3, 'tre render pieni')
    p.uguale(g['mode=1 full=0']['info']['n'], 6, 'campo info in ogni draw parziale')
    p.uguale((g['mode=1 full=0']['info']['min'], g['mode=1 full=0']['info']['max']), (0, 1),
             'ms della riga info')
    p.uguale(j['rendering']['tick']['n'], 4, 'quattro righe tick')
    p.uguale(j['pkjs']['chunk_ack']['n'], 18, 'diciotto ack')


def prova_avvio_uscita(p):
    """Sezione 13 (build M): righe `init:`/`deinit:` e migrazione dello schema del manifest."""
    if not os.path.isfile(os.path.join(LOGS, S8_INIT)):
        sys.stdout.write('test_logstats: %s assente, controlli sezione 13 saltati\n' % S8_INIT)
        return
    j = dati([S8_INIT])
    a = j['avvio_uscita']
    p.uguale(j['righe']['totali'], 33, 'righe totali del log con init:')
    p.uguale(j['righe']['ignorate'], 2, 'solo le due righe di `pebble install` ignorate')
    p.uguale(len(a['avvii']), 1, 'un avvio nella sezione 13')
    p.uguale(a['avvii'][0]['init'],
             {'ora': '19:56:14', 'open': 10, 'man': 4, 'sto': 15, 'set': 0, 'mod': 8, 'win': 8,
              'syn': 1, 'resto': 3, 'tot': 35}, 'campi della riga init: (emery)')
    p.uguale(a['avvii'][0]['deinit'], None, 'nessuna riga deinit: nel log')
    p.uguale(a['avvii'][0]['file'], S8_INIT, 'file dell avvio')
    p.uguale(a['stat']['init']['tot'], {'n': 1, 'min': 35, 'max': 35, 'media': 35.0, 'p95': 35},
             'statistica di init tot con un solo avvio')
    p.uguale(a['stat']['deinit']['tot'], {'n': 0}, 'nessuna statistica di deinit')
    p.uguale(a['migrazioni'], [{'ora': '19:56:14', 'file': S8_INIT, 'seg': 2, 'da': 1, 'a': 2,
                                'settings': 1, 'shake': 1}], 'riga di migrazione del manifest')
    p.uguale([x['classe'] for x in j['anomalie']], ['[dev]'],
             'la migrazione non e un anomalia (solo il dev server irraggiungibile)')
    # la riga `storage: quota=` di quell avvio e' letta PRIMA della migrazione: schema ancora 1
    p.uguale(j['init']['storage'][0]['schema'], 1, 'schema letto prima della migrazione')
    # secondo log: un `deinit:` (avvio finito prima dell inizio del log) e l `init:` di quello dopo
    j2 = dati([S8_DEINIT])
    a2 = j2['avvio_uscita']
    p.uguale(len(a2['avvii']), 2, 'due segmenti: uscita del primo avvio, avvio del secondo')
    p.uguale(a2['avvii'][0]['init'], None, 'il primo segmento non ha init: (log cominciato dopo)')
    p.uguale(a2['avvii'][0]['deinit'],
             {'ora': '19:59:06', 'mod': 1, 'fl': 0, 'win': 0, 'resto': 1, 'tot': 2},
             'campi della riga deinit:')
    p.uguale(a2['avvii'][1]['init']['tot'], 38, 'tot dell init: del secondo avvio')
    p.uguale(a2['avvii'][1]['deinit'], None, 'il secondo avvio non si chiude dentro il log')
    p.uguale(a2['migrazioni'], [], 'nessuna migrazione al secondo avvio (schema gia 2)')
    p.uguale(j2['init']['storage'][0]['schema'], 2, 'schema 2 dopo la migrazione')
    p.uguale(j2['avvii']['n'], 1, 'un solo heap main')
    p.uguale(j2['avvii']['deinit'], 1, 'un heap deinit')
    p.uguale(j2['avvii']['riavvii_spontanei'], [],
             'un deinit prima del primo heap main non e un riavvio spontaneo')
    # i due file insieme: le statistiche sommano gli avvii, ognuno resta nel suo file
    j3 = dati([S8_INIT, S8_DEINIT])
    a3 = j3['avvio_uscita']
    p.uguale(len(a3['avvii']), 3, 'tre segmenti nei due file')
    p.uguale([x['file'] for x in a3['avvii']], [S8_INIT, S8_DEINIT, S8_DEINIT],
             'ogni riga resta nel suo file')
    p.uguale(a3['stat']['init']['tot'],
             {'n': 2, 'min': 35, 'max': 38, 'media': 36.5, 'p95': 38}, 'init tot sui due avvii')
    p.uguale(a3['stat']['init']['open']['media'], 11.5, 'media di open sui due avvii')
    p.uguale(a3['stat']['deinit']['tot']['n'], 1, 'una sola riga deinit: nei due file')
    p.uguale(len(a3['migrazioni']), 1, 'una migrazione nei due file')
    p.uguale(a3['campi_init'],
             ['open', 'man', 'sto', 'set', 'mod', 'win', 'syn', 'resto', 'tot'],
             'campi di init: nel JSON')
    p.uguale(a3['campi_deinit'], ['mod', 'fl', 'win', 'resto', 'tot'], 'campi di deinit: nel JSON')
    # resa testuale e markdown
    codice, testo, _ = esegui(log(S8_INIT, S8_DEINIT))
    p.uguale(codice, 0, 'resa testuale con la sezione 13')
    p.vero('13. Avvio/uscita (build M)' in testo, 'titolo della sezione 13')
    p.vero('migrazione del manifest: schema 1 -> 2' in testo, 'migrazione nel testo')
    p.vero('resto negativo' not in testo, 'nessun resto negativo su questi log')
    codice, md, _ = esegui(log(S8_INIT, S8_DEINIT) + ['--md'])
    p.vero('## 13. Avvio/uscita (build M)' in md, 'sezione 13 in markdown')
    # le fixture precedenti non hanno le righe nuove: sezione vuota, niente errori
    for nome in SENZA_BUILD_M:
        jv = dati([nome])
        p.uguale(jv['avvio_uscita']['avvii'], [], 'sezione 13 vuota per %s' % nome)
        p.uguale(jv['avvio_uscita']['migrazioni'], [], 'nessuna migrazione in %s' % nome)
        p.uguale(jv['avvio_uscita']['stat']['init']['tot'], {'n': 0},
                 'nessuna statistica init in %s' % nome)
    codice, testo2, _ = esegui(log(SINCRO))
    p.vero('nessuna riga `init:`/`deinit:`' in testo2, 'nota della build di produzione')
    p.vero('nessuna migrazione dello schema' in testo2, 'nota della migrazione assente')


def prova_pkjs_orologio_reale(p):
    """run_s8_phone_fresh.log: estratto di 63 righe del log dell'orologio REALE (04/09,
    `pebble logs --phone`). Ogni riga PKJS ha il prefisso dell'app Pebble — `Galleria:193:28) `,
    con la parentesi chiusa — invece di `./src/pkjs/index.js:97:0 ` dell'emulatore: prima della
    correzione finivano TUTTE fra le «ignorate» e le sezioni del telefono restavano vuote.
    Numeri contati a mano nel file (grep): 63 righe, 19 PKJS, 9 `chunk`, 1 HELLO, 2 `sync: end`."""
    if not os.path.isfile(os.path.join(LOGS, S8_TELEFONO)):
        sys.stdout.write('test_logstats: %s assente, controlli PKJS reali saltati\n' % S8_TELEFONO)
        return
    j = dati([S8_TELEFONO])
    r = j['righe']
    p.uguale(r['totali'], 63, 'righe totali dell estratto del log reale')
    p.uguale(r['pkjs'], 19, 'diciannove righe PKJS con il prefisso dell app reale')
    p.uguale(r['orologio'], 43, 'quarantatre righe dell orologio')
    p.uguale(r['ignorate'], 1, 'una sola riga ignorata (`Heap Usage for App` del firmware)')
    p.uguale(r['orologio'] + r['pkjs'] + r['fault'] + r['ignorate'] + r['fuori_filtro'],
             r['totali'], 'i conteggi dell intestazione tornano')
    p.uguale(j['pkjs']['tag'], {'[sync]': 17, '[album]': 2}, 'tag PKJS del log reale')
    p.uguale([(e['ora'], e['tipo']) for e in j['pkjs']['eventi']],
             [('20:36:09', 'foto OK'), ('20:36:09', 'foto k/n'), ('20:36:16', 'fine'),
              ('20:36:59', 'pronto'), ('20:37:00', 'HELLO'), ('20:37:00', 'fine')],
             'eventi PKJS riconosciuti nel log reale')
    # orologio pre-v1.9: l'HELLO non porta ancora `open=`
    p.uguale(j['pkjs']['hello'], [{'ora': '20:37:00', 'open_ms': None}],
             'un HELLO senza open= (build precedente alla v1.9)')
    p.uguale((j['pkjs']['chunk_ack']['n'], j['pkjs']['chunk_ack']['min'],
              j['pkjs']['chunk_ack']['max']), (9, 447, 942), 'ack dei nove chunk')
    p.uguale(j['pkjs']['phonesim'], 0, 'nessuna riga PHONESIM sull orologio reale')
    p.uguale(j['anomalie'], [], 'nessuna anomalia in questo estratto')
    # righe dell'orologio dello stesso file (build M di S8, prima di S8-stile: niente `sty=`)
    p.uguale((j['orologio']['fw'], j['orologio']['model']), ('4.36.2', 11), 'firmware e modello')
    p.uguale(len(j['orologio']['ui_time']), 1, 'una riga ui_time')
    p.uguale((j['orologio']['ui_time'][0]['sty'], j['orologio']['ui_time'][0]['band']),
             (None, 106), 'ui_time senza sty= (log precedente a S8-stile)')
    p.uguale((j['init']['settings'][0]['sty'], j['init']['settings'][0]['interval']),
             (None, 180), 'settings senza sty=, intervallo 180 min')
    p.uguale(j['init']['storage'][0]['schema'], 2, 'schema 2 del persist')
    p.uguale([(e['slot'], e['code']) for e in j['sync']['end']], [(4, 0), (5, 0)],
             'due END, tutte e due ok')
    p.uguale([f['ms'] for f in j['foto_persist']['righe']], [31, 59],
             'ms delle due letture da persist')
    a = j['avvio_uscita']['avvii']
    p.uguale(len(a), 2, 'due segmenti (uscita del primo avvio, avvio del secondo)')
    p.uguale(a[1]['init'], {'ora': '20:36:59', 'open': 90, 'man': 47, 'sto': 149, 'set': 7,
                            'mod': 79, 'win': 66, 'syn': 19, 'resto': 23, 'tot': 343},
             'riga init: dell orologio reale (open 90 ms su file nuovo)')
    p.uguale(j['avvio_uscita']['migrazioni'], [], 'nessuna migrazione (schema gia 2)')
    codice, testo, _ = esegui(log(S8_TELEFONO))
    p.uguale(codice, 0, 'resa testuale del log reale')
    p.vero('[sync]' in testo and 'foto OK' in testo, 'la sezione 11 non e piu vuota')


# Formati della build ATTUALE (v1.9 + S8-stile) che le fixture non hanno ancora: `sty=` in
# `settings:`/`ui_time:` e ` open=…ms` / ` open=-` nell'HELLO del telefono, con i tre prefissi
# PKJS (app reale con e senza colonna, pypkjs). Le ultime due righe sono nel formato vecchio.
LOG_V19 = """[21:00:00] main.c:15> heap main: used=24 free=103288
[21:00:00] settings.c:93> settings: persist layout=1 font=4 sty=3 interval=30 order=1 shake=0
[21:00:00] ui_time.c:732> ui_time: cs=3 bt=0 loc=en_US 200x228 unob=169 lay=1 font=4 sty=3 mode=1 band=110
[21:00:01] pkjs> Galleria:193:28) [sync] HELLO proto=1 maxChunk=4096 open=2145ms slots=1016b83c,-,-,-,-,-,-,-,-,-,-,-
[21:00:02] pkjs> Galleria:97 [sync] HELLO proto=1 maxChunk=4096 open=- slots=-,-,-,-,-,-,-,-,-,-,-,-
[21:00:03] pkjs> ./src/pkjs/index.js:97:0 [sync] HELLO proto=1 maxChunk=4096 slots=-,-,-,-,-,-,-,-,-,-,-,-
[21:00:04] pkjs> Galleria:193:28) [config] payload applicato in 1840 ms
[21:00:05] settings.c:93> settings: defaults layout=0 font=0 interval=30 order=0 shake=1
[21:00:06] ui_time.c:732> ui_time: cs=2 bt=1 loc=it_IT 200x228 unob=228 lay=0 font=0 mode=1 band=106
"""


def prova_formati_v19(p):
    """`sty=` e ` open=` sono facoltativi: la build attuale e i log vecchi si leggono uguale."""
    with tempfile.TemporaryDirectory() as d:
        percorso = os.path.join(d, 'run_v19.log')
        with open(percorso, 'w') as fh:
            fh.write(LOG_V19)
        codice, out, err = esegui([percorso, '--json', '-'])
        p.uguale(codice, 0, 'uscita del log v1.9')
        j = json.loads(out)
        p.uguale(j['righe']['ignorate'], 0, 'nessuna riga della build attuale ignorata')
        p.uguale(j['righe']['pkjs'], 4, 'quattro righe PKJS (tre prefissi diversi)')
        p.uguale([s['sty'] for s in j['init']['settings']], [3, None],
                 'sty= letto; senza il campo resta None')
        p.uguale([(s['origine'], s['layout'], s['font'], s['interval'], s['order'], s['shake'])
                  for s in j['init']['settings']],
                 [('persist', 1, 4, 30, 1, 0), ('defaults', 0, 0, 30, 0, 1)],
                 'gli altri campi di settings: non slittano per colpa di sty=')
        p.uguale([u['sty'] for u in j['orologio']['ui_time']], [3, None], 'sty= nella riga ui_time')
        p.uguale([(u['cs'], u['bt'], u['loc'], u['unob'], u['lay'], u['font'], u['mode'],
                   u['band']) for u in j['orologio']['ui_time']],
                 [(3, 0, 'en_US', 169, 1, 4, 1, 110), (2, 1, 'it_IT', 228, 0, 0, 1, 106)],
                 'gli altri campi di ui_time: non slittano per colpa di sty=')
        p.uguale(j['pkjs']['hello'], [{'ora': '21:00:01', 'open_ms': 2145},
                                      {'ora': '21:00:02', 'open_ms': None},
                                      {'ora': '21:00:03', 'open_ms': None}],
                 'open=2145ms letto; open=- e il formato pre-v1.9 danno None')
        p.uguale([e['tipo'] for e in j['pkjs']['eventi']],
                 ['HELLO', 'HELLO', 'HELLO', 'config applicato'],
                 'i tre HELLO e la riga della config page')
        codice, testo, _ = esegui([percorso])
        p.vero('open ms: 2145, -, -' in testo, 'gli open= dell HELLO nella sezione 11')
        p.vero('sty' in testo, 'colonna sty nelle tabelle')


def prova_s18(p):
    """Righe della 1.1.0: mon=, outbox 146, batt: solo ai cambi, impostazioni e slot alti."""
    j = dati([S18])
    p.uguale(j['righe'], {'totali': 25, 'orologio': 15, 'pkjs': 10, 'phonesim': 0, 'fault': 0,
                          'ignorate': 0, 'fuori_filtro': 0}, 'S18: tutte le righe riconosciute')
    p.uguale([(u['ora'], u['lang'], u['sep'], u['mon']) for u in j['orologio']['ui_lang']],
             [('08:00:00', 0, 46, 't'), ('08:10:00', 1, 44, 'f')], 'S18: righe ui_time: lang=')
    p.uguale(len(j['orologio']['ui_time']), 1, 'S18: la riga ui_time: cs= resta a parte')
    p.uguale([(s['inbox'], s['outbox']) for s in j['init']['sync_open']], [(4153, 146)],
             'S18: outbox 146')
    b = j['bt_batteria']
    p.uguale(len(b['batt']), 5, 'S18: cinque righe batt:')
    p.uguale([(s['n'], s['ore'], s['pendenza_pct_ora']) for s in b['pendenza_segmenti']],
             [(3, 10.0, -2.0)], 'S18: righe batt: rade, un solo tratto a -2 %/h')
    p.uguale(b['batt_in_carica'], 2, 'S18: due righe in carica scartate')
    p.uguale(j['pkjs']['impostazioni'],
             {'allineate': 1,
              'rifiutate': [{'ora': '09:00:00', 'motivo': 'crc del blob 0x1234, HELLO 0x7ee7'},
                            {'ora': '09:30:00', 'motivo': 'lunghezza 18'}]},
             'S18: impostazioni allineate e rifiutate')
    p.uguale(j['pkjs']['slot_alti'], {'spostate': 2, 'insufficienti': ['08:06:00']},
             'S18: slot alti')
    p.uguale([e['dati'] for e in j['pkjs']['eventi'] if e['tipo'] == 'slot alti'],
             [["pagina aperta prima dell'HELLO", '0->11,1->10'], ['nessun HELLO ancora', '2->9']],
             'S18: quale caso e quali slot')
    p.uguale([(a['dove'], a['classe'], a['n'], a['prima_ora']) for a in j['anomalie']],
             [('pkjs', '[album]', 1, '09:00:00'), ('pkjs', '[album]', 1, '09:30:00')],
             'S18: solo le due impostazioni rifiutate fra le anomalie')
    codice, testo, _ = esegui(log(S18))
    p.uguale(codice, 0, 'S18: uscita del riepilogo')
    anomalie = testo[testo.find('12. Anomalie'):]
    p.vero('HELLO 0x7ee7)' in anomalie and 'lunghezza 18)' in anomalie,
           'S18: il motivo si legge fra le anomalie')
    p.vero('1 allineate, 2 rifiutate' in testo, 'S18: conteggio nella sezione 11')
    p.vero('!! avviso: slot alti insufficienti alle 08:06:00' in testo, 'S18: avviso degli slot')
    p.vero('origine del mese' in testo, 'S18: tabella lang/sep/mon')
    # le registrazioni vecchie non guadagnano niente
    v = dati(PRIMA_DI_S18)
    p.uguale((v['orologio']['ui_lang'], v['pkjs']['impostazioni'], v['pkjs']['slot_alti']),
             ([], {'allineate': 0, 'rifiutate': []}, {'spostate': 0, 'insufficienti': []}),
             'nessun evento S18 nelle registrazioni vecchie')
    codice, testo, _ = esegui(log(*PRIMA_DI_S18))
    p.vero(codice == 0 and not any(x in testo for x in ('origine del mese', 'slot alti',
                                                        'allineate')),
           'nessuna riga S18 nella resa delle registrazioni vecchie')


def prova_af(p):
    """Aspetto dell'ora per foto: look:, luma(look), record schema 3, MSG 13, outbox 177."""
    j = dati([AF])
    p.uguale(j['righe'], {'totali': 24, 'orologio': 19, 'pkjs': 5, 'phonesim': 0, 'fault': 0,
                          'ignorate': 0, 'fuori_filtro': 0}, 'AF: tutte le righe riconosciute')
    a = j['aspetti']
    p.uguale([(l['ora'], l['slot'], l['raw'], l['scelte'], l['lay'], l['font'], l['sty'], l['col'])
              for l in a['look']],
             [('09:00:01', 2, '0016', '1/4/-/-', 1, 4, 0, 0), ('09:30:00', 0, '0000', '-/-/-/-', 0, 0, 0, 0)],
             'AF: righe look:')
    p.uguale([r['ora'] for r in a['record']], ['09:40:05'], 'AF: record schema 3 solo al secondo avvio')
    p.uguale([s['schema'] for s in j['init']['storage']], [2, 2], 'AF: la chiave 0 resta 2')
    p.uguale(a['telefono'], [{'ora': '09:00:01', 'esito': 'OK'},
                             {'ora': '09:40:10', 'esito': 'NOT_SUPPORTED'}], 'AF: esiti dal telefono')
    p.uguale((j['sync']['msg']['13']['n'], j['sync']['msg']['13']['code_non_zero']), (2, 1), 'AF: MSG 13')
    p.uguale([(s['inbox'], s['outbox'], s['costo']) for s in j['init']['sync_open']], [(4153, 177, 4431)],
             'AF: outbox 177')
    p.uguale([l['motivo'] for l in j['colore']['righe']], ['look', 'photo'], 'AF: luma(look) e luma(photo)')
    p.uguale([(x['dove'], x['classe'], x['n'], x['prima_ora']) for x in j['anomalie']],
             [('pkjs', '[sync]', 1, '09:40:10')], 'AF: sola anomalia la tabella rifiutata')
    codice, testo, _ = esegui(log(AF))
    p.uguale(codice, 0, 'AF: uscita del riepilogo')
    p.vero('!! msg=13 (ALBUM_LOOKS) alle 09:40:10 -> code=6 NOT_SUPPORTED' in testo, 'AF: MSG 13 per nome')
    p.vero('ALBUM_LOOKS dal telefono: 09:00:01 OK, 09:40:10 NOT_SUPPORTED' in testo, 'AF: riga nella sezione 9')
    # le registrazioni vecchie, S18 compresa, non guadagnano niente
    v = dati(PRIMA_DI_S18 + [S18])
    p.uguale(v['aspetti'], {'look': [], 'record': [], 'debug': [], 'telefono': []},
             'nessun aspetto per foto nelle registrazioni vecchie')
    codice, testo, _ = esegui(log(*(PRIMA_DI_S18 + [S18])))
    p.vero(codice == 0 and 'come le altre' not in testo and 'ALBUM_LOOKS' not in testo,
           'nessuna riga AF nella resa delle registrazioni vecchie')


def prova_af_rev(p):
    """AF-rev (revisione della catena D, 25/12/2026): i criteri del gate in `tools/gate` (compare.py, looks_parse.py)
    vedono ogni ERROR/WARNING che il C dell'orologio puo' scrivere, distinguono i messaggi rifiutati e contano ogni
    decisione di colore. Import diretto: sono moduli, e il gate non ha un file di test suo. Serve Pillow."""
    gate = os.path.normpath(os.path.join(QUI, '..', '..', '..', 'tools', 'gate'))
    if importlib.util.find_spec('PIL') is None:
        sys.stdout.write('test_logstats: Pillow assente, prova_af_rev saltata\n')
        return
    prima, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    sys.path.insert(0, gate)
    try:
        import compare
        import looks_parse
    finally:
        sys.path.remove(gate)
        sys.dont_write_bytecode = prima
    # AF-rev 1: ogni formato ERROR/WARNING di src/c e' riconosciuto (spec AF §5.2: elencati «senza tagli»)
    src = os.path.normpath(os.path.join(QUI, '..', 'src', 'c'))
    visti = 0
    for nome in sorted(n for n in os.listdir(src) if n.endswith('.c')):
        with open(os.path.join(src, nome), encoding='utf-8') as f:
            testo = f.read()
        for m in re.finditer(r'APP_LOG\(\s*APP_LOG_LEVEL_(?:ERROR|WARNING),\s*((?:"(?:[^"\\]|\\.)*"\s*)+)', testo):
            fmt = ''.join(re.findall(r'"((?:[^"\\]|\\.)*)"', m.group(1)))
            riga = re.sub(r'%0?\d*[a-z]', '4', fmt)
            visti += 1
            p.vero(compare.BAD.search(riga), 'AF-rev: compare.BAD non vede «%s» (%s)' % (fmt, nome))
    p.vero(visti >= 30, 'AF-rev: trovati i formati ERROR/WARNING di src/c (%d)' % visti)
    # lo stesso per le righe del telefono che dicono che qualcosa e' andato perso
    for riga in ('[sync] nessun evento per 60000 ms: sync abbandonata', '[sync] nessuno STATUS dopo 2 rinvii: abbandono',
                 '[sync] protocollo 2 non supportato (atteso 1)', '[album] salvataggio dell\'album fallito: x',
                 '[config] modifiche annullate: nessuna sync', '[sync] provider.plan ha lanciato: x - nessuna sync'):
        p.vero(compare.BAD.search(riga), 'compare.BAD non vede «%s»' % riga)
    # e le righe normali di una sync riuscita non sono errori
    for riga in ('[sync] ALBUM_LOOKS -> OK', '[sync] foto slot 0 OK: 34200 B in 9 messaggi, 676 ms',
                 'sync: msg=13 f=400 -> act=1 out=8 code=0 off=0 st=0 heap 42880', 'storage: record schema 3 (looks)',
                 'look: slot=1 raw=0076 lay=1 font=4 sty=2 col=0', 'looks: debug -> 0 changed=1 slot0=0013 slot1=0076'):
        p.vero(not compare.BAD.search(riga), 'compare.BAD scambia per errore «%s»' % riga)
    # AF-rev 2: un ALBUM_LOOKS rifiutato non si nasconde dietro un altro messaggio rifiutato gia' nel riferimento
    riga = '[08:00:09] sync.c:396> sync: msg=%d f=%s -> act=1 out=8 code=%d off=0 st=0 heap 42880\n'
    with tempfile.TemporaryDirectory() as d:
        a, b = os.path.join(d, 'a.log'), os.path.join(d, 'b.log')
        with open(a, 'w', encoding='utf-8') as f:
            f.write(riga % (10, '10', 4))
        with open(b, 'w', encoding='utf-8') as f:
            f.write(riga % (10, '10', 4) + riga % (13, '400', 3))
        nuove = set(compare.badlines(b)) - set(compare.badlines(a))
        scr = 'storage.c:%d> storage: write key %d (256 B) -> %d\n'
        with open(a, 'w', encoding='utf-8') as f:
            f.write(scr % (59, 1001, -7) + scr % (61, 1257, -7) + scr % (61, 1257, -4))
        p.uguale(len(compare.badlines(a)), 2, 'badlines: chiave e riga del sorgente coperte, valore di ritorno no')
    p.uguale(len(nuove), 1, 'AF-rev: msg=13 code=3 e\' un errore nuovo anche se il riferimento ha msg=10 code=4')
    # AF-rev 3: nelle scosse una seconda decisione di colore (luma(band)/luma(style)) per lo stesso cambio e' un difetto
    # (D211: un solo ridisegno), e ogni cambio deve avere la sua riga look:
    buono = looks_parse._log([1, 0] * 4, head=False)
    p.uguale(looks_parse.scosse(buono, 8).ko, 0, 'AF-rev: il log di scosse di partenza e\' buono')
    doppio = re.sub(r'(?m)^(.*)luma\(photo\)(.*)$', r'\g<0>\n\1luma(band)\2', buono)
    p.vero(looks_parse.scosse(doppio, 8).ko > 0, 'AF-rev: scosse con luma(photo) + luma(band) a ogni cambio')
    senza = '\n'.join(l for l in buono.splitlines() if '> look: ' not in l)
    p.vero(looks_parse.scosse(senza, 8).ko > 0, 'AF-rev: scosse senza nessuna riga look:')
    r = subprocess.run([sys.executable, os.path.join(gate, 'looks_parse.py'), '--selftest'], stdout=subprocess.PIPE)
    p.uguale(r.returncode, 0, 'looks_parse.py --selftest')


# Log sintetico con DUE avvii (il secondo dopo un `App fault!`, senza `heap deinit`): righe
# `batt:`, `heap tick`, `bt:` e una sync per avvio, con il `sync: open` dell'init in mezzo.
# Scarica reale: -2 %/h in tutti e due gli avvii; heap piatto in tutti e due; sync di 2 s.
RIAVVIO_IN_MEZZO = """[07:59:59] main.c:14> heap main: used=24 free=106040
[07:59:59] main.c:83> watch: fw 4.36.2 model=12
[07:59:59] main.c:23> batt: 90% chg=0 plug=0 up 0 min
[07:59:59] sync.c:470> sync: open(4153/110) -> 0 chunk=4096 heap 58992/47072 (cost 4364)
[07:59:59] ui_time.c:819> bt: connected=1
[08:00:00] sync.c:376> sync: msg=1 f=0 -> act=1 out=2 code=0 off=0 st=0 heap 45880
[08:00:02] sync.c:370> sync: end s=0 c=0 n=9 commit 2 photo 651 ch max 51 avg 21 heap 45880
[08:00:02] sync.c:376> sync: msg=9 f=0 -> act=0 out=0 code=0 off=0 st=0 heap 45880
[08:01:00] main.c:32> heap tick: used=58900 free=45880
[08:31:00] main.c:32> heap tick: used=58900 free=45880
[08:59:59] main.c:23> batt: 88% chg=0 plug=0 up 60 min
[09:00:00] ui_time.c:646> App fault! {6f2dd646-a76a-44ff-8719-b012d04c79a4} PC: 0x08014a2c LR: 0x08014a31
Program Counter (PC)    : 0x08014a2c ui_time.c:646
Link Register (LR)      : 0x08014a31 ui_time.c:700
[09:00:05] main.c:14> heap main: used=24 free=106040
[09:00:05] main.c:23> batt: 87% chg=0 plug=0 up 0 min
[09:00:05] sync.c:470> sync: open(4153/110) -> 0 chunk=4096 heap 58992/47072 (cost 4364)
[09:00:06] ui_time.c:819> bt: connected=1
[09:01:00] main.c:32> heap tick: used=52000 free=52780
[09:02:00] sync.c:345> sync: inbox dropped (2) state=0
[09:31:00] main.c:32> heap tick: used=52000 free=52780
[10:00:05] main.c:23> batt: 85% chg=0 plug=0 up 60 min
[10:00:10] sync.c:376> sync: msg=1 f=0 -> act=1 out=2 code=0 off=0 st=0 heap 45880
[10:00:12] sync.c:370> sync: end s=1 c=0 n=9 commit 5 photo 771 ch max 103 avg 48 heap 45880
[10:00:12] sync.c:376> sync: msg=9 f=0 -> act=0 out=0 code=0 off=0 st=0 heap 45880
[10:00:20] main.c:23> batt: 85% chg=1 plug=1 up 60 min
[10:00:30] main.c:14> heap deinit: used=24 free=106040
"""


def prova_riavvio_in_mezzo(p):
    """Un riavvio dentro il log non deve inquinare pendenze, delta e durate (O7/O8)."""
    with tempfile.TemporaryDirectory() as d:
        percorso = os.path.join(d, 'run_riavvio.log')
        with open(percorso, 'w') as fh:
            fh.write(RIAVVIO_IN_MEZZO)

        def leggi(extra=None):
            codice, out, err = esegui([percorso, '--json', '-'] + (extra or []))
            p.uguale(codice, 0, 'uscita del log con riavvio')
            return json.loads(out)

        j = leggi()
        p.uguale(j['avvii']['n'], 2, 'due avvii nello stesso file')
        p.uguale(len(j['avvii']['riavvii_spontanei']), 1, 'il secondo avvio e spontaneo')
        p.uguale(len(j['avvii']['app_fault']), 1, 'un App fault prima del riavvio')
        p.uguale(j['avvii']['app_fault'][0]['contesto'][0][:20], 'Program Counter (PC)',
                 'prima riga di contesto del fault')
        # batteria: -2 %/h in tutti e due gli avvii (il vecchio calcolo su `up min` dava -5)
        b = j['bt_batteria']
        p.uguale([s['pendenza_pct_ora'] for s in b['pendenza_segmenti']], [-2.0, -2.0],
                 'pendenza batteria per avvio')
        p.uguale([s['n'] for s in b['pendenza_segmenti']], [2, 2], 'due campioni per tratto')
        p.uguale(b['pendenza_pct_ora'], -2.0, 'pendenza batteria complessiva')
        p.uguale(b['batt_in_carica'], 1, 'campione in carica scartato')
        p.uguale([x['connected'] for x in b['bt']], [1, 1], 'stato BT iniziale dei due avvii')
        p.uguale([x['iniziale'] for x in b['bt']], [True, True], 'tutte e due righe iniziali')
        # heap: piatto dentro ogni avvio, nessuna pendenza a cavallo del riavvio
        tick = j['heap']['fasi']['tick']
        p.uguale(tick['n'], 4, 'quattro righe heap tick')
        p.uguale(tick['n_avvii'], 2, 'heap tick su due avvii')
        p.uguale(tick['pendenza_used_b_ora'], None, 'nessuna pendenza aggregata')
        p.uguale(tick['delta_used'], None, 'nessun delta aggregato')
        p.uguale([s['pendenza_used_b_ora'] for s in tick['segmenti']], [0.0, 0.0],
                 'heap piatto in tutti e due gli avvii')
        p.uguale([s['delta_used'] for s in tick['segmenti']], [0, 0], 'delta per avvio')
        # sync: due sync di 2 s. La prima non deve arrivare ne' al `sync: inbox dropped` del
        # secondo avvio (09:02:00) ne' al `sync: open` del suo init (09:00:05).
        durate = j['sync']['durate']
        p.uguale([s['durata_s'] for s in durate], [2, 2], 'due sync di 2 s')
        p.uguale([s['fine'] for s in durate], ['08:00:02', '10:00:12'], 'fine di ogni sync')
        p.uguale([s['end'] for s in durate], [1, 1], 'una END per sync')
        p.uguale([s['completa'] for s in durate], [True, True], 'tutte e due chiuse da SYNC_DONE')
        p.uguale(j['sync']['warning'], {'sync inbox dropped': 1}, 'un WARNING di sync')
        # conteggi dell'intestazione: totali = orologio + pkjs + fault + ignorate + fuori filtro
        r = j['righe']
        p.uguale(r['fault'], 1, 'la riga App fault! contata a parte')
        p.uguale(r['orologio'] + r['pkjs'] + r['fault'] + r['ignorate'] + r['fuori_filtro'],
                 r['totali'], 'i conteggi dell intestazione tornano')
        # --since dentro la finestra: il riavvio spontaneo resta spontaneo (criterio di O8)
        j2 = leggi(['--since', '09:00:00'])
        p.uguale(j2['avvii']['n'], 1, '--since tiene solo il secondo avvio')
        p.uguale(len(j2['avvii']['riavvii_spontanei']), 1,
                 'con --since il riavvio spontaneo resta segnalato')
        p.uguale(j2['righe']['fuori_filtro'] > 0, True, 'righe tagliate dal filtro contate a parte')
        codice, testo, _ = esegui([percorso, '--since', '09:00:00'])
        p.vero('RIAVVIO SPONTANEO' in testo, 'riavvio spontaneo in evidenza anche con --since')
        # due file distinti: le sync non si fondono attraverso i file
        j3 = dati([SINCRO, RIAVVIO])
        p.uguale([s['durata_s'] for s in j3['sync']['durate']], [2, 0],
                 'la sync del primo file non arriva all init del secondo')
        p.uguale([s['file'] for s in j3['sync']['durate']], [SINCRO, RIAVVIO],
                 'ogni sync resta nel suo file')


# `pebble install --logs` attacca il printer DOPO l'installazione: le prime righe (`heap main`)
# possono mancare. Qui il secondo avvio si vede solo dalla riga `sync: open` del suo init.
LOG_SENZA_HEAP_MAIN = """[08:00:00] sync.c:376> sync: msg=1 f=0 -> act=1 out=2 code=0 off=0 st=0 heap 45880
[08:00:01] sync.c:376> sync: msg=5 f=7e -> act=1 out=8 code=0 off=0 st=1 heap 45880
[08:00:02] sync.c:370> sync: end s=0 c=0 n=9 commit 2 photo 651 ch max 51 avg 21 heap 45880
[08:00:02] sync.c:376> sync: msg=9 f=0 -> act=0 out=0 code=0 off=0 st=0 heap 45880
[09:00:05] sync.c:470> sync: open(4153/110) -> 0 chunk=4096 heap 58992/47072 (cost 4364)
[09:00:10] sync.c:376> sync: msg=1 f=0 -> act=1 out=2 code=0 off=0 st=0 heap 45880
[09:00:12] sync.c:376> sync: msg=9 f=0 -> act=0 out=0 code=0 off=0 st=0 heap 45880
"""


def prova_init_senza_heap_main(p):
    """`sync: open` e' dell'init, non della sync: non deve chiudere la sync precedente."""
    with tempfile.TemporaryDirectory() as d:
        percorso = os.path.join(d, 'run_troncato.log')
        with open(percorso, 'w') as fh:
            fh.write(LOG_SENZA_HEAP_MAIN)
        codice, out, err = esegui([percorso, '--json', '-'])
        p.uguale(codice, 0, 'uscita del log senza heap main')
        j = json.loads(out)
        p.uguale(j['avvii']['n'], 0, 'nessun heap main nel log troncato')
        durate = j['sync']['durate']
        p.uguale([s['durata_s'] for s in durate], [2, 2],
                 'la sync finisce sul suo SYNC_DONE, non sul sync: open dell init successivo')
        p.uguale([s['fine'] for s in durate], ['08:00:02', '09:00:12'], 'fine di ogni sync')
        p.uguale(len(j['init']['sync_open']), 1, 'la riga sync: open resta nella sezione Init')


def prova_argomenti_orari(p):
    """--since/--until: orari impossibili e intervallo vuoto sono errori di argomento (2)."""
    for cattivo in ('25:00:00', '09:60:00', '09:00:60', 'ore 9'):
        codice, _, err = esegui(log(SINCRO) + ['--since', cattivo])
        p.uguale(codice, 2, '--since %s -> 2' % cattivo)
        p.vero('orario' in err or 'HH:MM:SS' in err, 'messaggio per --since %s' % cattivo)
    codice, _, _ = esegui(log(SINCRO) + ['--until', '24:00:00'])
    p.uguale(codice, 2, '--until 24:00:00 -> 2')
    codice, _, err = esegui(log(SINCRO) + ['--since', '10:47:00', '--until', '10:46:00'])
    p.uguale(codice, 2, 'intervallo vuoto -> 2')
    p.vero('vuoto' in err, 'messaggio dell intervallo vuoto')
    codice, _, _ = esegui(log(SINCRO) + ['--since', '10:46:50', '--until', '10:46:50'])
    p.uguale(codice, 0, 'since == until e un intervallo valido')


def prova_filtri_e_rese(p):
    j = dati([SINCRO], ['--until', '10:46:51'])
    p.uguale(j['filtro']['until'], '10:46:51', 'filtro nel JSON')
    p.uguale(len(j['sync']['end']), 2, 'le due END restano dentro --until')
    p.uguale(j['foto_persist']['righe'], [], '--until taglia la lettura da persist')
    p.uguale(j['colore']['per_fg'], {'c0': 1}, '--until taglia la seconda luma')
    j2 = dati([SINCRO], ['--since', '10:46:52'])
    p.uguale(j2['avvii']['n'], 0, '--since taglia l avvio')
    p.uguale(len(j2['foto_persist']['righe']), 1, '--since tiene la lettura da persist')
    # resa testuale e markdown: 12 sezioni nell'ordine dato
    titoli = ['1. Avvii', '2. Orologio', '3. Heap per fase', '4. Init', '5. Sync',
              '6. Foto da persist', '7. Rendering', '8. Rotazione', '9. Colore',
              '10. BT e batteria', '11. PKJS', '12. Anomalie', '13. Avvio/uscita']
    codice, testo, _ = esegui(log(SINCRO))
    p.uguale(codice, 0, 'resa testuale')
    posizioni = [testo.find(t) for t in titoli]
    p.vero(all(x > 0 for x in posizioni), 'tutte le 13 sezioni nel testo')
    p.uguale(posizioni, sorted(posizioni), 'sezioni nell ordine della specifica')
    p.vero('ch max' in testo and '10:46:51' in testo, 'numeri delle END nel testo')
    codice, md, _ = esegui(log(SINCRO) + ['--md'])
    p.uguale(codice, 0, 'resa markdown')
    p.vero(md.startswith('# Galleria'), 'titolo markdown')
    p.vero(all(('## ' + t) in md for t in titoli), 'sezioni markdown')
    p.vero(md.count('|---') >= 10, 'tabelle markdown')
    # --json PATH scrive il file e stampa comunque il riepilogo
    with tempfile.TemporaryDirectory() as d:
        fuori = os.path.join(d, 'r.json')
        codice, testo2, _ = esegui(log(SINCRO) + ['--json', fuori])
        p.uguale(codice, 0, '--json PATH')
        p.vero('5. Sync' in testo2, '--json PATH stampa anche il testo')
        with open(fuori) as fh:
            j3 = json.load(fh)
        p.uguale(j3, dati([SINCRO]), '--json PATH uguale a --json -')


def prova_tutte_le_fixture(p):
    """Ultimo controllo: tutta la cartella insieme (non dipende dall'elenco dei file)."""
    nomi = sorted(n for n in os.listdir(LOGS) if n.endswith('.log'))
    p.vero(len(nomi) >= 13, 'almeno tredici fixture di log')
    codice, testo, err = esegui(log(*nomi))
    p.uguale(codice, 0, 'riepilogo di tutte le fixture')
    p.uguale(err, '', 'nessun messaggio su stderr')
    p.vero('12. Anomalie' in testo, 'sezioni presenti nel riepilogo cumulativo')
    p.vero('13. Avvio/uscita (build M)' in testo, 'sezione 13 nel riepilogo cumulativo')
    j = json.loads(esegui(log(*nomi) + ['--json', '-'])[1])
    p.uguale(len(j['file']), len(nomi), 'un elemento per file nel JSON')
    p.uguale(j['righe']['totali'], sum(f['righe'] for f in j['file']), 'righe totali coerenti')
    p.uguale(j['versione'], 1, 'versione del formato JSON')
    # su tutte le fixture insieme: solo i tre log della build M portano righe `init:`/`deinit:`
    # (i due dell'emulatore piu' l'estratto dell'orologio reale, che ne ha 1 e 2)
    a = j['avvio_uscita']
    p.uguale(a['stat']['init']['tot']['n'], 3, 'tre righe init: in tutta la cartella')
    p.uguale(a['stat']['deinit']['tot']['n'], 3, 'tre righe deinit: in tutta la cartella')
    p.uguale(len(a['migrazioni']), 1, 'una migrazione in tutta la cartella')
    p.uguale(sorted({x['file'] for x in a['avvii']}), sorted([S8_INIT, S8_DEINIT, S8_TELEFONO]),
             'solo le fixture della build M nella sezione 13')
    # e solo l'estratto dell'orologio reale ha righe PKJS col prefisso dell'app Pebble
    p.vero(j['pkjs']['tag'].get('[sync]', 0) >= 17, 'le righe PKJS del log reale sono nel totale')


def main():
    if not os.path.isfile(TOOL):
        sys.stderr.write('test_logstats: %s assente\n' % TOOL)
        return 1
    p = Prova()
    for prova in (prova_uscite, prova_sync, prova_riavvio_e_bt_off, prova_scossa_e_qv,
                  prova_timing, prova_s8_righe_nuove, prova_avvio_uscita,
                  prova_pkjs_orologio_reale, prova_formati_v19, prova_s18, prova_af, prova_af_rev,
                  prova_riavvio_in_mezzo,
                  prova_init_senza_heap_main, prova_argomenti_orari,
                  prova_filtri_e_rese, prova_tutte_le_fixture):
        prova(p)
    for descrizione in p.falliti:
        sys.stderr.write('  FALLITO: %s\n' % descrizione)
    sys.stdout.write('test_logstats: %d ok, %d falliti\n' % (p.ok, len(p.falliti)))
    return 1 if p.falliti else 0


if __name__ == '__main__':
    sys.exit(main())
