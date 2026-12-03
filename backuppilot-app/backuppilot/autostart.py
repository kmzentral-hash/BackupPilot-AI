"""Visible per-user Windows logon launcher, opt-in and reversible."""
import json, os, sys
from pathlib import Path
from . import profiles

def location():
    if os.name!='nt': raise ValueError('Autostart nur unter Windows.')
    return Path(os.environ['APPDATA'])/'Microsoft'/'Windows'/'Start Menu'/'Programs'/'Startup'/'STUDIO-M360-BackupPilot.bat'

def configure(name,launcher=None):
    profiles.validate(profiles.load()[name]); dest=location(); app=Path(launcher or Path(__file__).resolve().parents[1]/'start.bat').resolve()
    if not app.is_file() or any(c in str(app) for c in '%!\r\n"'): raise ValueError('Ungültiger Starterpfad.')
    cfg=profiles.location().with_name('autostart.json'); cfg.parent.mkdir(parents=True,exist_ok=True)
    content=f'@echo off\nrem STUDIO-M360 BackupPilot managed launcher\ncall "{app}" --autostart-worker\n'
    if dest.exists() and dest.read_text()!=content: raise ValueError('Fremder Autostart-Eintrag vorhanden.')
    cfg.write_text(json.dumps({'profile':name}),encoding='utf-8'); dest.parent.mkdir(parents=True,exist_ok=True); dest.write_text(content)

def disable():
    dest=location()
    if dest.exists():
        if 'rem STUDIO-M360 BackupPilot managed launcher' not in dest.read_text(): raise ValueError('Fremder Autostart-Eintrag.')
        dest.unlink()

def profile(): return json.loads(profiles.location().with_name('autostart.json').read_text(encoding='utf-8'))['profile']
