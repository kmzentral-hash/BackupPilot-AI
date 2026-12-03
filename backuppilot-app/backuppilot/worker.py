"""Explicit session worker; password held only in memory."""
import getpass,time
from .profiles import load,validate
from .engine import Engine

def run(exe,name,once=False):
    p=validate(load()[name]); password=getpass.getpass('Repository-Passwort: ')
    e=Engine(exe,p['repo'],password)
    while True:
        print('Backup startet …',flush=True)
        e.backup(p['source']); print('Backup erfolgreich.',flush=True)
        if once:return
        time.sleep(p['interval']*60)
