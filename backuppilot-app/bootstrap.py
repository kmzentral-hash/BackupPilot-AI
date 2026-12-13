import argparse, ctypes, json, os, platform, shutil, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def probe(exe):
    try:
        p=subprocess.run([str(exe),'version'],capture_output=True,text=True,timeout=10)
        return p.returncode==0 and p.stdout.startswith('restic ')
    except (OSError,subprocess.TimeoutExpired):return False

def find_restic():
    candidates=[shutil.which('restic'), ROOT/'tools'/'restic.exe']
    if os.name=='nt':
        base=Path(os.environ.get('LOCALAPPDATA',str(Path.home()/'AppData/Local')))/'Microsoft'/'WinGet'
        candidates += [Path(os.environ.get('LOCALAPPDATA',str(Path.home()/'AppData/Local')))/'STUDIO-M360'/'bin'/'restic.exe', base/'Links'/'restic.exe',*sorted((base/'Packages').glob('restic.restic_*/*restic*.exe'))]
        candidates += [Path(os.environ.get('ProgramFiles','C:/Program Files'))/'restic'/'restic.exe']
    for p in candidates:
        if p and Path(p).is_file() and probe(p):return str(Path(p).resolve())
    return None

def scan():
    ram=None
    if os.name=='nt':
        class Mem(ctypes.Structure):
            _fields_=[('length',ctypes.c_ulong),('load',ctypes.c_ulong)]+[(k,ctypes.c_ulonglong) for k in ('total','avail','page','availpage','virtual','availvirtual','extended')]
        m=Mem(); m.length=ctypes.sizeof(m)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)):ram=m.total
    elif hasattr(os,'sysconf'):
        try:ram=os.sysconf('SC_PAGE_SIZE')*os.sysconf('SC_PHYS_PAGES')
        except (ValueError,OSError):pass
    try:import tkinter; tk=True
    except ImportError:tk=False
    return {'os':platform.platform(),'cpu_threads':os.cpu_count(),'architecture':platform.machine(),'ram_bytes':ram,'disk_free':shutil.disk_usage(ROOT).free,'python':sys.version.split()[0],'tkinter':tk,'git':bool(shutil.which('git')),'winget':bool(shutil.which('winget')),'restic':find_restic()}

def system_scan():
    if sys.version_info < (3,10): raise SystemExit('Python 3.10+ erforderlich.')
    result=scan()
    print(json.dumps(result,indent=2),flush=True)
    if result['disk_free'] < 100*1024*1024: raise SystemExit('Weniger als 100 MiB freier Speicher am Programmort.')
    return result

def main():
    p=argparse.ArgumentParser(description='BackupPilot AI: lokale Windows-Datensicherung.',allow_abbrev=False)
    p.add_argument('--check','--check-only',action='store_true',help='Abhaengigkeiten nur pruefen (kein Server, keine Installation).')
    p.add_argument('--no-browser',action='store_true',help='Dashboard-Server ohne automatisches Browserfenster starten.')
    p.add_argument('--self-test',action='store_true')
    p.add_argument('--worker',metavar='PROFIL')
    p.add_argument('--once',action='store_true')
    p.add_argument('--git-sync',action='store_true')
    p.add_argument('--git-push',action='store_true')
    p.add_argument('--download-release',nargs=2,metavar=('TAG','SHA256'))
    p.add_argument('--enable-autostart',metavar='PROFIL')
    p.add_argument('--disable-autostart',action='store_true')
    p.add_argument('--autostart-worker',action='store_true')
    p.add_argument('--archive',action='store_true')
    p.add_argument('--publication-check',action='store_true')
    p.add_argument('--release-check',action='store_true')
    p.add_argument('--manual-review',action='store_true')
    p.add_argument('--prepare-documents',action='store_true')
    p.add_argument('--final-review',action='store_true')
    a=p.parse_args()
    if a.check:
        if any((a.self_test,a.worker,a.once,a.git_sync,a.git_push,a.download_release,
                a.enable_autostart,a.disable_autostart,a.autostart_worker,a.archive,
                a.publication_check,a.release_check,a.manual_review,a.prepare_documents,a.final_review)):
            p.error('--check-only/--check kann nicht mit anderen Aktionen kombiniert werden.')
        raise SystemExit(0 if system_scan()['restic'] else 1)
    if a.final_review:
        from backuppilot.final_review import final_review
        result=final_review(ROOT.parent); print(json.dumps(result,indent=2,ensure_ascii=True)); raise SystemExit(0 if result['status']=='MANUAL_APPROVAL_PENDING' else 1)
    if a.prepare_documents:
        from backuppilot.prepare import prepare
        print(json.dumps(prepare(ROOT.parent),indent=2,ensure_ascii=True))
        if input('Dokumente nach Pruefung der Vorschau aktualisieren (JA): ').strip().casefold()=='ja':
            print(json.dumps(prepare(ROOT.parent,True,False),indent=2,ensure_ascii=True))
        return
    if a.manual_review:
        from backuppilot.manual_review import review
        result=review(ROOT.parent); print(json.dumps(result,indent=2,ensure_ascii=True)); raise SystemExit(0 if result['status']=='READY_FOR_MANUAL_REVIEW' else 1)
    if a.release_check:
        from backuppilot.release_gate import readiness
        result=readiness(ROOT.parent); print(json.dumps(result,indent=2,ensure_ascii=True)); raise SystemExit(0 if result['status']=='READY_FOR_MANUAL_REVIEW' else 1)
    if a.publication_check:
        from backuppilot.publication import audit
        result=audit(ROOT.parent); print(json.dumps(result,indent=2,ensure_ascii=True)); raise SystemExit(0 if result['status']=='PASS' else 1)
    if a.git_sync or a.git_push:
        from backuppilot.release import sync
        print(sync(ROOT.parent,a.git_push)); return
    if a.download_release:
        from backuppilot.release import download
        print(download(*a.download_release,Path.home()/'Downloads'/'BackupPilot-Releases')); return
    if a.enable_autostart or a.disable_autostart:
        from backuppilot.autostart import configure,disable
        if a.enable_autostart: configure(a.enable_autostart)
        else: disable()
        return
    if a.archive:
        from backuppilot.archive_manager import archive
        print(json.dumps(archive(ROOT.parent.parent),indent=2,ensure_ascii=False))
        if input('Archivieren (JA): ').strip().casefold()=='ja': print(json.dumps(archive(ROOT.parent.parent,True),indent=2,ensure_ascii=False))
        return
    if a.autostart_worker:
        from backuppilot.autostart import profile
        a.worker=profile()
    s=system_scan()
    if not s['restic'] and os.name=='nt' and s['winget']:
        if input('Restic aus offizieller WinGet-Quelle installieren? (JA): ').strip().casefold()=='ja':
            r=subprocess.run(['winget','install','--exact','--id','restic.restic','--source','winget','--scope','user'])
            if r.returncode:print('WinGet meldet Fehler; keine Rechteerhoehung oder Zwangsinstallation.')
            s['restic']=find_restic()
    if not s['restic']:raise SystemExit('Restic fehlt. https://restic.readthedocs.io/en/stable/020_installation.html')
    if s['restic']: os.environ['BACKUPPILOT_RESTIC']=s['restic']
    if a.worker:
        from backuppilot.worker import run
        run(s['restic'],a.worker,a.once); return
    if a.self_test:
        from backuppilot.selftest import run
        result=run(s['restic']); print(json.dumps(result,indent=2)); raise SystemExit(0 if result['status']=='PASS' else 1)
    from backuppilot.webapp import serve
    serve(s,open_browser=not a.no_browser)
if __name__=='__main__':main()
