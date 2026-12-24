#!/usr/bin/env python3
"""sigdfl.py CMD [ARG...] — rimette SIGINT al default ed esegue CMD (exec).
Serve ai processi in background di uno script bash (senza job control bash li fa partire con SIGINT
ignorato e Python non installa il suo gestore): cosi' `kill -INT` equivale a un Ctrl-C."""
import os
import signal
import sys

signal.signal(signal.SIGINT, signal.SIG_DFL)
os.execvp(sys.argv[1], sys.argv[1:])
