"""Explicit session worker; password held only in memory."""
import getpass,time
from .profiles import load,validate
from .engine import Engine

def run(exe,name,once=False):
    p=validate(load()[name]); password=getpass.getpass('Repository-Passwort: ')
    e=Engine(exe,p['repo'],password)
    while True:
        print('Backup startet …',flush=True)
        def report(progress):
            percent=progress.get('percent_done')
            if isinstance(percent,(int,float)):
                files=f"{progress.get('files_done','–')}/{progress.get('total_files','–')} Dateien"
                mib=round(progress.get('bytes_done',0)/1048576)
                print(f"\rBackup: {round(max(0,min(1,percent))*100)} % · {files} · {mib} MiB",end='',flush=True)
        try:
            e.backup_progress(p['source'],report)
        finally:
            print(flush=True)
        print('Backup erfolgreich.',flush=True)
        if once:return
        time.sleep(p['interval']*60)
