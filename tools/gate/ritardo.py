#!/usr/bin/env python3
"""ritardo.py <ascolto> <console> [ms]  -  proxy della console di QEMU che ritarda le trame dell'orologio.

PERCHE' SERVE. Con PebbleOS >= 4.48 il protocollo Pebble passa in trame sulla console (ESC _ <canale> ... ESC \\) e la sync
delle foto di Galleria in emulatore si ferma al primo blocco: 0 giri su 15 con pypkjs 3.1.0 di serie (D195). E' una
corsa in pypkjs, non un difetto dell'app ne' del firmware:
  - pypkjs/javascript/pebble.py, sendAppMessage, righe 184-185 della 3.1.0: `pending_acks[tid]` si registra solo DOPO il
    ritorno di `send_message()`;
  - pypkjs/runner/emulator_transport.py, _send_frame: `send_message()` ritorna solo quando l'orologio ha confermato l'ultima
    trama. Con un messaggio di piu' trame l'ACK AppMessage arriva prima di quella conferma, non trova il suo
    `pending_acks` e viene scartato in silenzio: il JavaScript aspetta un successo che non arriva.
Qui le trame di dati dell'orologio (canale P) aspettano <ms> millisecondi e le conferme (canale A) passano subito: cosi'
l'ACK arriva a registrazione fatta. Riguarda solo l'emulatore: non dice nulla sul telefono vero.

DA TOGLIERE (con l'opzione --ritardo di fw_release.sh) quando pypkjs registra `pending_acks` prima di spedire.

Un client per volta; quando si stacca, il proxy torna in ascolto. Il testo della console fuori dalle trame non passa
(pypkjs lo butta comunque). Del contenuto delle trame non si stampa niente. Si chiude con SIGTERM o SIGINT, uscita 0.
"""
import argparse
import queue
import signal
import socket
import sys
import threading
import time

START, END = b'\x1b_', b'\x1b\\'
MAX_FRAME = 4096        # le trame vere stanno sotto i 700 byte: oltre, l'inizio era un falso


def split_frames(raw):
    """(trame intere, resto da tenere) di cio' che e' arrivato finora dalla console."""
    frames = []
    while True:
        i = raw.find(START)
        if i < 0:
            return frames, raw[-1:] if raw.endswith(b'\x1b') else b''
        j = raw.find(END, i)
        if j < 0:
            return frames, raw[i:] if len(raw) - i <= MAX_FRAME else raw[i + len(START):]
        frames.append(raw[i:j + len(END)])
        raw = raw[j + len(END):]


def close(sock):
    try:
        sock.shutdown(socket.SHUT_RDWR)     # sblocca il thread fermo in recv
    except OSError:
        pass
    sock.close()


def serve(client, watch, delay):
    """Una sessione: finisce quando si stacca pypkjs o QEMU."""
    write_lock = threading.Lock()
    late = queue.Queue()

    def to_client(data):
        with write_lock:
            client.sendall(data)

    def upstream():                         # pypkjs -> orologio, senza ritardo
        try:
            while data := client.recv(65536):
                watch.sendall(data)
        except OSError:
            pass
        close(watch)

    def delayed():                          # trame P, nell'ordine d'arrivo
        while (item := late.get()) is not None:
            due, frame = item
            time.sleep(max(0.0, due - time.monotonic()))
            try:
                to_client(frame)
            except OSError:
                return

    threads = [threading.Thread(target=t, daemon=True) for t in (upstream, delayed)]
    for t in threads:
        t.start()
    raw = b''
    try:
        while data := watch.recv(65536):
            frames, raw = split_frames(raw + data)
            for frame in frames:
                if frame[2:3] == b'P':
                    late.put((time.monotonic() + delay, frame))
                else:
                    to_client(frame)
    except OSError:
        pass
    late.put(None)
    close(watch)
    close(client)
    for t in threads:
        t.join(2)


def stop(_signum, _frame):
    raise SystemExit(0)


def main():
    ap = argparse.ArgumentParser(description='Proxy della console di QEMU che ritarda le trame dell\'orologio '
                                             '(aggira la corsa di pypkjs 3.1.0, D195).')
    ap.add_argument('ascolto', type=int, help='porta su cui ascoltare (quella da dare a --qemu-console)')
    ap.add_argument('console', type=int, help='porta della console di QEMU')
    ap.add_argument('ms', type=int, nargs='?', default=40, help='ritardo in millisecondi (di serie 40)')
    a = ap.parse_args()
    if a.ms < 0:
        ap.error('ms non puo\' essere negativo')
    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    with socket.socket() as srv:
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            srv.bind(('127.0.0.1', a.ascolto))
        except OSError as e:
            sys.exit('porta %d non utilizzabile: %s' % (a.ascolto, e))
        srv.listen(1)
        print('ritardo: %d -> %d, %d ms' % (a.ascolto, a.console, a.ms), flush=True)
        while True:
            client, _ = srv.accept()
            try:
                watch = socket.create_connection(('localhost', a.console), timeout=5)
            except OSError as e:
                print('console %d non raggiungibile: %s' % (a.console, e), flush=True)
                client.close()
                continue
            watch.settimeout(None)
            for s in (client, watch):
                s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            print('ritardo: collegato', flush=True)
            serve(client, watch, a.ms / 1000)
            print('ritardo: scollegato', flush=True)


if __name__ == '__main__':
    main()
