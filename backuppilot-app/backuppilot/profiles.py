"""Local profiles, deliberately without credentials."""
import json, os, tempfile, re
from pathlib import Path
from .engine import local_path, disjoint

def location():
    return Path(os.environ.get('LOCALAPPDATA', str(Path.home()/'.local/share')))/'STUDIO-M360'/'BackupPilot'/'profiles.json'

def validate(data):
    source=local_path(data['source']); repo=local_path(data['repo']); disjoint(source,repo)
    if not source.is_dir(): raise ValueError('Quellordner fehlt.')
    interval=int(data['interval'])
    if not 1<=interval<=10080: raise ValueError('Intervall: 1 bis 10080 Minuten.')
    return {'source':str(source),'repo':str(repo),'interval':interval}

def load(path=None):
    path=path or location()
    return json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}

def save(name,data,path=None):
    if not re.fullmatch(r'[\w .-]{1,60}',name): raise ValueError('Ungültiger Profilname.')
    data=validate(data); path=path or location(); profiles=load(path); profiles[name]=data
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False,mode='w',encoding='utf-8') as f:
        tmp=Path(f.name); json.dump(profiles,f,ensure_ascii=False,indent=2)
    try: os.replace(tmp,path)
    finally: tmp.unlink(missing_ok=True)
    return data
