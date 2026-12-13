"""Loopback-only UI, session-token protected API, no external dependencies."""
import hmac
import json
import secrets
import threading
import time
import webbrowser
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from .engine import Engine, ResticLockError
from . import profiles, selftest, folders
from .activity import Activity

WEB = Path(__file__).parent / 'web'

class State:
    def __init__(self, scan, profile_path=None):
        self.scan = scan
        self.profile_path = profile_path
        self.lock = threading.RLock()
        self.job = {'status': 'idle'}
        self.activity = Activity((profile_path or profiles.location()).with_name("activity.sqlite3"))
        self.history = self.activity.recent()
        self.next_run = None
        self.picker_lock = threading.Lock()
        self.stop_event = threading.Event()
        self.scheduler = None

    def start(self, action, data):
        allowed = {'init', 'backup', 'snapshots', 'check', 'restore', 'selftest'}
        if action not in allowed:
            raise ValueError('Unbekannte Aktion.')
        with self.lock:
            if self.job['status'] == 'running':
                raise ValueError('Ein Vorgang läuft bereits.')
            self.job = {'status':'running', 'action':action, 'started':time.time()}
            threading.Thread(target=self._work, args=(action, dict(data)), daemon=True).start()

    def progress(self, progress):
        with self.lock:
            self.job.setdefault("progress", {}).update(progress)

    def _work(self, action, data):
        error_code = None
        try:
            if action == 'selftest':
                output = selftest.run(self.scan['restic'])
                if output['status'] != 'PASS':
                    raise RuntimeError(json.dumps(output, ensure_ascii=False))
            else:
                engine = Engine(self.scan['restic'], data['repo'], data['password'])
                if action == 'backup': output = engine.backup_progress(data['source'], self.progress)
                elif action == 'restore': output = engine.restore(data['snapshot'], data['target'], data['source'])
                elif action == 'snapshots':
                    output = json.loads(engine.run('snapshots','--json',redact=False))
                    output = [{'id':x['id'],'time':x.get('time',''),'paths':x.get('paths',[])} for x in output]
                else: output = getattr(engine, action)()
            status = 'success'
        except ResticLockError as exc:
            status = 'error'; output = str(exc); error_code = 'restic_lock'
        except Exception as exc:
            status = 'error'; output = str(exc)
        with self.lock:
            self.job.update(status=status, output=output, finished=time.time())
            if error_code is not None:
                self.job['error_code'] = error_code
            self.history.insert(0, {k:self.job[k] for k in ('action','status','started','finished')})
            self.history = self.history[:100]
            try: self.activity.add(self.job)
            except Exception: self.job["history_warning"] = "Verlauf konnte nicht gespeichert werden."

    def schedule(self, data):
        p = profiles.validate(data)
        password = data['password']
        if not password: raise ValueError('Passwort erforderlich.')
        with self.lock:
            if self.scheduler and self.scheduler.is_alive(): raise ValueError('Zeitplan zuerst stoppen.')
            self.stop_event = threading.Event()
            def loop():
                while True:
                    self.next_run = time.time() + p['interval']*60
                    if self.stop_event.wait(p['interval']*60):
                        self.next_run = None
                        return
                    while not self.stop_event.is_set():
                        with self.lock:
                            if self.job['status'] != 'running':
                                self.start('backup', {**p,'password':password})
                                break
                        if self.stop_event.wait(0.25):
                            self.next_run = None
                            return
            self.scheduler = threading.Thread(target=loop, daemon=True); self.scheduler.start()

    def status(self):
        with self.lock:
            return {'job':dict(self.job),'history':list(self.history),'profiles':profiles.load(self.profile_path), 'system':self.scan,'next_run':self.next_run,'scheduled':bool(self.scheduler and self.scheduler.is_alive() and not self.stop_event.is_set())}

class Server(ThreadingHTTPServer):
    daemon_threads = True
    def __init__(self, state):
        self.state = state; self.token = secrets.token_urlsafe(32)
        super().__init__(('127.0.0.1',0), Handler)
        self.host = f'127.0.0.1:{self.server_port}'

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def send(self, code, body, mime='application/json'):
        if not isinstance(body,bytes): body = json.dumps(body,ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header('Content-Type',mime); self.send_header('Content-Length',str(len(body)))
        self.send_header('Cache-Control','no-store'); self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Content-Security-Policy',"default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        self.send_header('Referrer-Policy','no-referrer'); self.end_headers(); self.wfile.write(body)
    def host_ok(self): return self.headers.get('Host') == self.server.host
    def authorized(self):
        origin = self.headers.get('Origin')
        return self.host_ok() and (not origin or origin == 'http://'+self.server.host) and hmac.compare_digest(self.headers.get('X-Session-Token',''),self.server.token)
    def do_GET(self):
        if not self.host_ok(): return self.send(403,{'error':'Host verweigert'})
        if self.path == '/api/status':
            if not self.authorized(): return self.send(403,{'error':'Sitzung erforderlich'})
            try: return self.send(200,self.server.state.status())
            except Exception: return self.send(500,{'error':'Profildaten konnten nicht gelesen werden.'})
        assets = {'/':('index.html','text/html; charset=utf-8'),'/app.js':('app.js','application/javascript; charset=utf-8'),'/style.css':('style.css','text/css; charset=utf-8'),'/logo.jpg':('logo.jpg','image/jpeg'),'/logo.webp':('logo.webp','image/webp')}
        if self.path not in assets: return self.send(404,{'error':'Nicht gefunden'})
        name,mime=assets[self.path]; self.send(200,(WEB/name).read_bytes(),mime)
    def do_POST(self):
        if not self.authorized(): return self.send(403,{'error':'Sitzung erforderlich'})
        try:
            size=int(self.headers.get('Content-Length','0'))
            if not 0<size<=65536 or self.headers.get('Content-Type')!='application/json': raise ValueError('Ungültige Anfrage.')
            data=json.loads(self.rfile.read(size)); state=self.server.state
            if not isinstance(data,dict): raise ValueError('Ungültige Anfrage.')
            if self.path=='/api/job': state.start(data['action'],data)
            elif self.path=='/api/profile':
                with state.lock: profiles.save(data['name'],data,state.profile_path)
            elif self.path=='/api/schedule': state.schedule(data)
            elif self.path=='/api/stop': state.stop_event.set()
            elif self.path=='/api/folder':
                if not state.picker_lock.acquire(blocking=False): raise ValueError('Ordnerdialog bereits offen.')
                try: return self.send(200,{'path':folders.choose()})
                finally: state.picker_lock.release()
            else: return self.send(404,{'error':'Nicht gefunden'})
            self.send(200,{'ok':True})
        except (ValueError, KeyError, TypeError, OSError) as exc: self.send(400,{'error':str(exc)})

def serve(scan, *, open_browser=True):
    server=Server(State(scan)); url=f'http://{server.host}/#{server.token}'
    print('Lokale Oberfläche: '+url,flush=True)
    print('Terminal offen lassen. Strg+C beendet den Server und den Sitzungszeitplan.',flush=True)
    try:
        if open_browser: webbrowser.open(url)
        server.serve_forever()
    except KeyboardInterrupt: pass
    finally:
        server.state.stop_event.set(); server.server_close()
        while server.state.job['status'] == 'running':
            print('Aktiver Vorgang läuft noch; regulären Abschluss abwarten.',flush=True)
            time.sleep(2)
