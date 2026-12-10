import json, socket, tempfile, threading, unittest, urllib.request, urllib.error, time
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch
from backuppilot.webapp import ResticLockError, Server, State, serve

class WebTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
  self.path=Path(self.tmp.name); self.state=State({'restic':'test'},self.path/'profiles.json'); self.server=Server(self.state)
  self.thread=threading.Thread(target=self.server.serve_forever,daemon=True); self.thread.start()
  self.addCleanup(self.server.server_close); self.addCleanup(self.server.shutdown)
 def req(self,path,data=None,token=True,headers=None):
  h={'X-Session-Token':self.server.token} if token else {}; h.update(headers or {})
  if data is not None:h['Content-Type']='application/json'
  req=urllib.request.Request('http://'+self.server.host+path,data=None if data is None else json.dumps(data).encode(),headers=h)
  try:
   with urllib.request.urlopen(req,timeout=3) as r:return r.status,r.read()
  except urllib.error.HTTPError as e:
   with e:return e.code,e.read()
 def test_operating_system_assigns_unused_loopback_port(self):
  with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as occupied:
   occupied.bind(('127.0.0.1',0)); occupied.listen(1); occupied.settimeout(3)
   occupied_address=occupied.getsockname()
   with Server(self.state) as second:
    self.assertEqual(second.server_address[0],'127.0.0.1')
    self.assertGreater(second.server_port,0)
    self.assertNotEqual(second.server_address,occupied_address)
    self.assertNotEqual(second.server_address,self.server.server_address)
    self.assertEqual(self.req('/',token=False)[0],200)
    with socket.create_connection(occupied_address,timeout=3) as client:
     peer,_=occupied.accept()
     with peer:
      peer.sendall(b'x')
      self.assertEqual(client.recv(1),b'x')
 def test_serve_prints_and_opens_actual_loopback_address(self):
  output=StringIO()
  with (patch('backuppilot.webapp.State',return_value=self.state),
        patch('backuppilot.webapp.webbrowser.open') as browser,
        patch.object(Server,'serve_forever',autospec=True,side_effect=KeyboardInterrupt) as loop,
        redirect_stdout(output)):
   serve({'restic':'test'})
  bound=loop.call_args.args[0]
  self.assertEqual(bound.server_address[0],'127.0.0.1')
  self.assertGreater(bound.server_port,0)
  url=f'http://127.0.0.1:{bound.server_port}/#{bound.token}'
  browser.assert_called_once_with(url)
  self.assertIn(url,output.getvalue())
 def test_serve_without_browser_still_reports_bound_address(self):
  output=StringIO()
  with (patch('backuppilot.webapp.State',return_value=self.state),
        patch('backuppilot.webapp.webbrowser.open') as browser,
        patch.object(Server,'serve_forever',autospec=True,side_effect=KeyboardInterrupt) as loop,
        redirect_stdout(output)):
   serve({'restic':'test'},open_browser=False)
  bound=loop.call_args.args[0]
  loop.assert_called_once()
  self.assertIn(f'http://127.0.0.1:{bound.server_port}/',output.getvalue())
  browser.assert_not_called()
 def test_assets(self):
  for p in ['/','/app.js','/style.css']:self.assertEqual(self.req(p,token=False)[0],200)
  self.assertIn(b'class="brand-mark"',self.req('/',token=False)[1])
  self.assertEqual(self.req('/logo.jpg',token=False)[0],404)
  self.assertEqual(self.req('/../../bootstrap.py')[0],404)
 def test_auth(self):
  self.assertEqual(self.req('/api/status',token=False)[0],403)
  self.assertEqual(self.req('/api/job',{'action':'selftest'},token=False)[0],403)
  self.assertEqual(self.req('/api/status',headers={'Origin':'https://example.com'})[0],403)
  self.assertEqual(self.req('/api/status',headers={'Host':'example.com'})[0],403)
  self.assertEqual(self.req('/api/status')[0],200)
 def test_profiles(self):
  source=self.path/'source';source.mkdir()
  code,_=self.req('/api/profile',{'name':'Test','source':str(source),'repo':str(self.path/'repo'),'interval':60,'password':'secret'})
  self.assertEqual(code,200);self.assertNotIn('secret',(self.path/'profiles.json').read_text())
  self.assertIn('Test',json.loads(self.req('/api/status')[1])['profiles'])
 def test_job(self):
  with patch('backuppilot.webapp.selftest.run',return_value={'status':'PASS'}):
   self.assertEqual(self.req('/api/job',{'action':'selftest'})[0],200)
   for _ in range(100):
    s=json.loads(self.req('/api/status')[1]);
    if s['job']['status']!='running':break
    time.sleep(.01)
   self.assertEqual(s['job']['status'],'success');self.assertEqual(len(s['history']),1)
 def test_lock_error_guidance_and_next_job(self):
  self.assertIn(b'id="lock-guidance" role="status" hidden',self.req('/',token=False)[1])
  def finished():
   for _ in range(120):
    result=json.loads(self.req('/api/status')[1])
    if result['job']['status']!='running':return result
    time.sleep(.015)
   self.fail('API job did not finish')
  data={'action':'check','repo':'fixture-repository','password':'private-test-password'}
  with patch('backuppilot.webapp.Engine') as engine:
   engine.return_value.check.side_effect=ResticLockError()
   self.assertEqual(self.req('/api/job',data)[0],200)
   result=finished()
   self.assertEqual(result['job']['error_code'],'restic_lock')
   self.assertEqual(result['job']['status'],'error')
   self.assertIn('Warte, bis alle Restic-',result['job']['output'])
   self.assertNotIn(data['password'],json.dumps(result))
   self.assertEqual(result['history'][0]['status'],'error')
   engine.return_value.check.side_effect=RuntimeError('generic lock word; not a lock exit status')
   self.assertEqual(self.req('/api/job',data)[0],200)
   result=finished()
   self.assertEqual(result['job']['status'],'error')
   self.assertNotIn('error_code',result['job'])
   engine.return_value.check.side_effect=None
   engine.return_value.check.return_value='integrity ok'
   self.assertEqual(self.req('/api/job',data)[0],200)
   result=finished()
   self.assertEqual(result['job']['status'],'success')
   self.assertNotIn('error_code',result['job'])
 def test_unknown(self):self.assertEqual(self.req('/api/job',{'action':'delete'})[0],400)
 def test_schedule(self):
  source=self.path/'source';source.mkdir()
  self.assertEqual(self.req('/api/schedule',{'source':str(source),'repo':str(self.path/'repo'),'interval':60,'password':'secret'})[0],200)
  self.assertTrue(json.loads(self.req('/api/status')[1])['scheduled']);self.req('/api/stop',{});self.assertFalse(json.loads(self.req('/api/status')[1])['scheduled'])
 def test_schedule_waits_for_busy_job_instead_of_skipping_it(self):
  source=self.path/'source';source.mkdir();self.state.job={'status':'running'}
  started=threading.Event()
  def backup(source,callback):
   started.set();return {'snapshot_id':'scheduled'}
  with patch('backuppilot.webapp.profiles.validate',return_value={'source':str(source),'repo':str(self.path/'repo'),'interval':0.001}),patch('backuppilot.webapp.Engine') as engine:
   engine.return_value.backup_progress.side_effect=backup
   self.state.schedule({'password':'secret'})
   time.sleep(0.09)
   self.assertFalse(started.is_set())
   with self.state.lock:self.state.job['status']='success'
   self.assertTrue(started.wait(1))
   self.state.stop_event.set()
   self.state.scheduler.join(1)
