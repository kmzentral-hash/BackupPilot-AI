"""Native folder picker in a separate process (Tk main thread)."""
import subprocess, sys, json

def choose():
    script = 'import tkinter as t,json; from tkinter import filedialog; r=t.Tk(); r.withdraw(); r.attributes("-topmost",True); print(json.dumps(filedialog.askdirectory(parent=r))); r.destroy()'
    try: result = subprocess.run([sys.executable,'-c',script],capture_output=True,text=True,timeout=120)
    except (OSError, subprocess.TimeoutExpired) as exc: raise ValueError("Ordnerdialog nicht verfügbar oder Zeitlimit erreicht.") from exc
    if result.returncode: raise ValueError('Ordnerdialog nicht verfügbar. Pfad manuell eingeben.')
    return json.loads(result.stdout)
