"""Read-only, bounded local publication gate. No secret values in output."""
import hashlib
import json
import re
import subprocess
from pathlib import Path, PurePosixPath

MAX_BYTES = 2 * 1024 * 1024
MAX_COMMITS = 10000
RULES = {
    'private-key': rb'-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----',
    'github-token': rb'(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})',
    'aws-access-key': rb'(?:AKIA|ASIA)[A-Z0-9]{16}',
    'api-token': rb'sk-(?:proj-)?[A-Za-z0-9_-]{24,}',
    'credential-url': rb'https?://[^\s/:@]+:[^\s/@]+@',
    'literal-secret': rb'(?i)\b(?:api[_-]?key|access[_-]?token|client[_-]?secret|password)\s*[:=]\s*[\"\'][A-Za-z0-9!@#$%^&*_.-]{16,}[\"\']',
    'personal-windows-path': rb'(?i)[a-z]:\\+Users\\+[^\\\s"\']+\\+',
}
DENIED = {'.env','profiles.json','autostart.json','config.json','credentials.json','id_rsa','id_ed25519','password.txt'}
SUFFIXES = {'.db','.sqlite','.sqlite3','.log','.zip','.pem','.key','.pfx','.p12','.exe','.dll','.pyc','.bak','.pdf','.docx','.xlsx'}
ROOT_FILES = {'README.md','LICENSE','LICENSE.md','LICENSE.txt','.gitignore','SECURITY.md','CHANGELOG.md','RELEASE_NOTES.md','PUBLISHING.md','DISCLAIMER.md','PRIVACY.md','CONTRIBUTING.md','FAQ.md','SUPPORT.md','start.bat'}

def git(root,*args):
    return subprocess.run(['git','-C',str(root),*args],check=True,capture_output=True,timeout=60).stdout

def allowed(path):
    p=PurePosixPath(path)
    if p.name.lower() in DENIED or p.name.lower().startswith(('.env.','test_report')) or p.suffix.lower() in SUFFIXES or any(x.lower() in {'.git','__pycache__','.venv','backups','backup archiv','tools','node_modules'} for x in p.parts): return False
    if path in ROOT_FILES: return True
    if path in {'.github/workflows/backup-pilot.yml','.github/dependabot.yml'}: return True
    if not path.startswith('backuppilot-app/'): return False
    return p.suffix.lower() in {'.py','.md','.html','.css','.js','.bat','.jpg','.png','.json','.txt'} or p.name in {'.gitignore','LICENSE'}

def scan_bytes(path,data):
    if len(data)>MAX_BYTES: return ['oversize-review']
    if not allowed(path): return ['path-review']
    if b'\x00' in data or PurePosixPath(path).suffix.lower() in {'.jpg','.png'}:
        return [] if hashlib.sha256(data).hexdigest() in LOGO_HASHES else ['binary-review']
    try: data.decode('utf-8-sig')
    except UnicodeError: return ['encoding-review']
    return [name for name,pattern in RULES.items() if re.search(pattern,data)]

LOGO_HASHES = {'11b1070cec8f22be2d683b634f9be16c255040bdbdb1fab645049ff20a47eee3', '72083adf6e972eb5794a527e624414ba24e64df608a54b1f958c0b6f12429d5b', '19bab2d1ee0dec7ad07c1d905b00146a4f3d31ca14a60c852bbe37954c9ac1f5', '8904c64ef1d0579a5110cc121a992c36cbdca40d9903cf37488e948d966aee6b', '12fb820e25f58a8a95bfea9daa32ced5992e1e4bceb2a92015f3ae8542e1bd92'}  # populated from the reviewed release logo assets

def audit(root,working=True):
    root=Path(root).resolve(); findings=[]; count=0; seen=set(); cache={}
    def flag(scope,path,rules):
        for rule in rules: findings.append({'scope':scope,'path':path,'rule':rule})
    def blob(scope,path,oid,mode):
        nonlocal count
        k=(path,oid,mode)
        if k in seen:return
        seen.add(k);count+=1
        if mode not in {'100644','100755'}: flag(scope,path,['link-or-submodule']);return
        if not allowed(path):flag(scope,path,['path-review']);return
        if oid not in cache:
            size=int(git(root,'cat-file','-s',oid))
            cache[oid]=git(root,'cat-file','blob',oid) if size<=MAX_BYTES else None
        data=cache[oid];flag(scope,path,['oversize-review'] if data is None else scan_bytes(path,data))
    try:
        if Path(git(root,'rev-parse','--show-toplevel').decode().strip()).resolve()!=root: raise ValueError('repository root required')
        if git(root,'rev-parse','--is-shallow-repository').strip()==b'true': raise ValueError('shallow history')
        commits=git(root,'rev-list','--all','--max-count='+str(MAX_COMMITS+1)).splitlines()
        if len(commits)>MAX_COMMITS: raise ValueError('history limit')
        # HEAD may be detached and not referenced by a named ref.
        try: head=git(root,'rev-parse','--verify','HEAD').strip()
        except subprocess.CalledProcessError: head=None
        if head and head not in commits: commits+=git(root,'rev-list','HEAD','--max-count='+str(MAX_COMMITS+1)).splitlines()
        commits=list(dict.fromkeys(commits))
        if len(commits)>MAX_COMMITS: raise ValueError('history limit')
        for commit in commits:
            for entry in git(root,'ls-tree','-r','-z',commit.decode()).split(b'\0'):
                if not entry:continue
                meta,path=entry.split(b'\t',1);mode,kind,oid=meta.decode().split();blob('history',path.decode('utf-8'),oid,mode)
        for entry in git(root,'ls-files','--stage','-z').split(b'\0'):
            if not entry:continue
            meta,path=entry.split(b'\t',1);mode,oid,stage=meta.decode().split()
            if stage!='0':raise ValueError('unmerged index')
            blob('index',path.decode('utf-8'),oid,mode)
        if working:
            paths=set(git(root,'ls-files','-z','--cached','--others','--exclude-standard').split(b'\0'))-{b''}
            for raw in sorted(paths):
                path=raw.decode('utf-8');p=root/path;count+=1
                if p.resolve()!=p or p.is_symlink():flag('working',path,['linked-path']);continue
                if not p.exists():continue
                if not p.is_file() or p.stat().st_size>MAX_BYTES:flag('working',path,['size-or-type-review']);continue
                flag('working',path,scan_bytes(path,p.read_bytes()))
    except (OSError,ValueError,UnicodeError,subprocess.SubprocessError):
        findings.append({'scope':'audit','path':'','rule':'incomplete-scan'})
    return {'status':'BLOCKED' if findings else 'PASS','files_checked':count,'findings':findings,'manual_review_required':True}

def main():
    import argparse
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('--committed-only',action='store_true');a=p.parse_args()
    result=audit(a.root,not a.committed_only);print(json.dumps(result,ensure_ascii=True,indent=2));return 0 if result['status']=='PASS' else 1

if __name__=='__main__':raise SystemExit(main())
