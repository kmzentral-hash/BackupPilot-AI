import json, tempfile, threading, unittest, urllib.request, urllib.error, time
from pathlib import Path
from unittest.mock import patch
from backuppilot.webapp import Server, State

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
 def test_assets(self):
  for p in ['/','/app.js','/style.css','/logo.jpg']:self.assertEqual(self.req(p,token=False)[0],200)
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
 def test_unknown(self):self.assertEqual(self.req('/api/job',{'action':'delete'})[0],400)
 def test_schedule(self):
  source=self.path/'source';source.mkdir()
  self.assertEqual(self.req('/api/schedule',{'source':str(source),'repo':str(self.path/'repo'),'interval':60,'password':'secret'})[0],200)
  self.assertTrue(json.loads(self.req('/api/status')[1])['scheduled']);self.req('/api/stop',{});self.assertFalse(json.loads(self.req('/api/status')[1])['scheduled'])
