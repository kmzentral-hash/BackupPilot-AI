"""Conservative local release archive. No deletion, no Git writes."""
import argparse, hashlib, json, os, re, stat, uuid, zipfile
from pathlib import Path
from datetime import datetime, timezone

PATTERN = re.compile(r'BackupPilot-Repo-(0\.1\.[1-9]|0\.2\.[012])(?:\.zip)?\Z')
def safe(p):
    s = p.lstat()
    if stat.S_ISLNK(s.st_mode) or getattr(s, 'st_file_attributes', 0) & 1024:
        raise ValueError(f'Link/Reparse point: {p}')
    return s

def digest(p):
    with p.open('rb') as f:
        h=hashlib.sha256()
        for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
        return h.hexdigest()

def inventory(p):
    s = safe(p)
    if stat.S_ISREG(s.st_mode): return {'.': digest(p)}
    if not stat.S_ISDIR(s.st_mode): raise ValueError('Unsupported file type')
    result = {'./': 'directory'}
    for child in sorted(p.iterdir()):
        if child.name.lower() == '.git': raise ValueError('Git repository protected')
        for k,v in inventory(child).items():
            result[child.name + ('/' if k=='./' else '' if k=='.' else '/'+k)] = v
    return result

def check_zip(p):
    with zipfile.ZipFile(p) as z:
        if z.testzip() is not None: raise ValueError('ZIP CRC failed')

def candidates(root):
    return sorted(p for p in root.iterdir() if PATTERN.fullmatch(p.name) or p.name in ('TEST_REPORT.txt','TEST_REPORT (1).txt'))

def ensure_dir(root, *parts):
    p=root
    for part in parts:
        p=p/part
        p.mkdir(exist_ok=True)
        if not stat.S_ISDIR(safe(p).st_mode): raise ValueError('Not a directory')
    return p

def archive(root, apply=False, installer=None):
    root=Path(root).resolve()
    for p in (root/'BackupPilot-AI',root/'AI-Factory'):
        if not stat.S_ISDIR(safe(p).st_mode): raise ValueError('Project structure missing')
    report={'version':'0.3.4','time':datetime.now(timezone.utc).isoformat(),'results':[]}
    for src in candidates(root):
        item={'source':src.name}; report['results'].append(item)
        try:
            if installer and (src == installer or src in installer.parents):
                item["status"]="SKIPPED_RUNNING"; continue
            before=inventory(src)
            if src.suffix=='.zip': check_zip(src)
            if not apply: item['status']='PLANNED'; continue
            match=PATTERN.fullmatch(src.name)
            folder=ensure_dir(root,'Backup Archiv','BackupPilot-AI', 'v'+match[1] if match else 'Testberichte_unzugeordnet')
            # Never overwrite: unique transaction directory, preserving full original.
            dst=ensure_dir(folder,uuid.uuid4().hex)/src.name
            if inventory(src)!=before: raise ValueError('Source changed')
            os.rename(src,dst)
            try:
                if inventory(dst)!=before: raise ValueError('Verification mismatch')
            except Exception:
                if not src.exists(): os.rename(dst,src)
                else: item['recovery_path']=str(dst)
                raise
            item.update(status='ARCHIVED',destination=str(dst.relative_to(root)))
        except (OSError,ValueError,zipfile.BadZipFile,RuntimeError) as e:
            item.update(status='BLOCKED',error=str(e))
    report['status']='PARTIAL' if any(x['status']=='BLOCKED' for x in report['results']) else ('ARCHIVED' if apply else 'PREVIEW')
    if apply:
        out=ensure_dir(root,'AI-Factory','reports')/('archive-'+uuid.uuid4().hex+'.json')
        out.write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8'); print('Bericht:',out)
    return report

def main():
    p=argparse.ArgumentParser(); p.add_argument('--root',default=str(Path.home()/'Documents'/'Projektordner')); a=p.parse_args()
    print(json.dumps(archive(a.root),indent=2,ensure_ascii=False))
    if input('Archivierung bestaetigen (JA): ').strip().casefold()!='ja': return 0
    r=archive(a.root,True); print(json.dumps(r,indent=2,ensure_ascii=False)); return int(r['status']=='PARTIAL')
if __name__=='__main__': raise SystemExit(main())
