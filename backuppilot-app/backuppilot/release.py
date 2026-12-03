"""Explicit, digest-pinned GitHub release download. No automatic execution."""
import hashlib, re, shutil, subprocess, tempfile, zipfile
from pathlib import Path
REPO='kmzentral-hash/BackupPilot-AI'

def git(project,*args):
    return subprocess.run(['git','-C',str(project),*args],check=True,capture_output=True,text=True,timeout=120).stdout.strip()

def verify_origin(project):
    url=git(project,'remote','get-url','origin')
    allowed={f'https://github.com/{REPO}',f'https://github.com/{REPO}.git',f'git@github.com:{REPO}.git'}
    if url not in allowed: raise ValueError('Unerwartetes origin; keine Synchronisierung.')
    if git(project,'remote','get-url','--push','origin') not in allowed: raise ValueError('Unerwartetes Push-Ziel.')

def sync(project,push=False):
    verify_origin(project)
    git(project,'fetch','origin')
    branch=git(project,'symbolic-ref','--short','HEAD')
    if push:
        if git(project,'status','--porcelain'): raise ValueError('Arbeitsbaum nicht sauber. Änderungen zuerst prüfen und bewusst committen.')
        from .release_gate import readiness
        if readiness(project)['status'] != 'READY_FOR_MANUAL_REVIEW': raise ValueError('Veröffentlichungsprüfung blockiert. --publication-check ausführen.')
        print(git(project,'log','-5','--oneline'),flush=True)
        if input('Geprüfte Commits an origin veröffentlichen (JA): ').strip().casefold()!='ja': return 'CANCELLED'
        git(project,'push','origin',f'HEAD:refs/heads/{branch}')
    return git(project,'status','--short','--branch')

def digest(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
    return h.hexdigest()

def verify_zip(path,expected):
    if not re.fullmatch(r'[0-9a-fA-F]{64}',expected) or digest(path)!=expected.lower(): raise ValueError('SHA256 stimmt nicht überein.')
    with zipfile.ZipFile(path) as z:
        if z.testzip() is not None: raise ValueError('ZIP-Integrität fehlgeschlagen.')

def download(tag,expected,destination):
    if not re.fullmatch(r'v0\.\d+\.\d+',tag): raise ValueError('Expliziter Release-Tag erforderlich.')
    if not re.fullmatch(r'[0-9a-fA-F]{64}',expected): raise ValueError('Vertrauenswürdige SHA256 erforderlich.')
    name=f'BackupPilot-Repo-{tag[1:]}.zip'
    destination=Path(destination); destination.mkdir(parents=True,exist_ok=True)
    target=destination/name
    if target.exists(): verify_zip(target,expected); return target
    with tempfile.TemporaryDirectory(dir=destination) as tmp:
        subprocess.run(['gh','release','download',tag,'--repo',REPO,'--pattern',name,'--dir',tmp],check=True,timeout=300)
        src=Path(tmp)/name; verify_zip(src,expected)
        with target.open('xb') as f,src.open('rb') as s: shutil.copyfileobj(s,f)
    verify_zip(target,expected); return target
