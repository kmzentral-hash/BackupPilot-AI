"""Local document preparation; no Git history or remote changes."""
import difflib, hashlib, os, tempfile, uuid
from pathlib import Path
from .publication import git


def plan(root):
    root = Path(root).resolve()
    if Path(git(root,'rev-parse','--show-toplevel').decode().strip()).resolve()!=root:
        raise ValueError('Repository root required')
    app=root/'backuppilot-app'
    result={}
    for name in ('README.md','.gitignore','LICENSE'):
        dst=root/name
        src=app/('PORTFOLIO_README.md' if name=='README.md' else name)
        for p in (src,dst):
            if p.resolve()!=p or not p.is_file(): raise ValueError('Missing or linked document: '+name)
        before=dst.read_bytes(); proposed=src.read_bytes()
        if name=='.gitignore':
            # Keep original rules and order; append the release rules as a block.
            if not before.rstrip().endswith(proposed.strip()):
                proposed=before.rstrip()+b'\n\n# BackupPilot release exclusions\n'+proposed.strip()+b'\n'
            else: proposed=before
        result[name]=(before,proposed)
    return result


def prepare(root, apply=False, license_approved=False):
    root=Path(root).resolve(); changes=plan(root)
    output={name:{'status':'IDENTICAL' if a==b else 'REVIEW_REQUIRED', 'diff': ''.join(difflib.unified_diff(a.decode('utf-8-sig').splitlines(True),b.decode('utf-8-sig').splitlines(True),fromfile='existing/'+name,tofile='proposed/'+name))} for name,(a,b) in changes.items()}
    if not apply: return {'status':'PREVIEW','documents':output}
    if not license_approved:
        changes.pop('LICENSE')
    backup=root.parent/'Backup Archiv'/'BackupPilot-Documents'/uuid.uuid4().hex
    if backup.resolve()!=backup: raise ValueError('Linked backup path')
    backup.mkdir(parents=True)
    written=[]
    def replace(dst,data):
        with tempfile.NamedTemporaryFile(dir=dst.parent,delete=False) as f:
            tmp=Path(f.name); f.write(data)
        try: os.replace(tmp,dst)
        finally: tmp.unlink(missing_ok=True)
    try:
        for name,(before,after) in changes.items():
            if before==after: continue
            dst=root/name
            if dst.resolve()!=dst or dst.read_bytes()!=before: raise ValueError('Document changed: '+name)
            (backup/name).write_bytes(before)
            replace(dst,after); written.append(name)
    except Exception:
        for name in reversed(written): replace(root/name,changes[name][0])
        raise
    return {'status':'APPLIED','backup':str(backup),'changed':written,'published':False}
