"""외부 테스트 라이브러리 없이 실제 HTTP·SQLite·재시작을 검사."""
from contextlib import closing
import http.cookiejar
import os
from pathlib import Path
import re
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.request
import urllib.parse
import urllib.error

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
class HttpTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory();cls.db=Path(cls.tmp.name)/'test.sqlite3'
        with socket.socket() as s:s.bind(('127.0.0.1',0));cls.port=s.getsockname()[1]
        cls.base=f'http://127.0.0.1:{cls.port}';cls.start()
    @classmethod
    def start(cls):
        env={**os.environ,'DATABASE_URL':'sqlite:///'+str(cls.db),'PYTHONIOENCODING':'utf-8'}
        subprocess.run([sys.executable,'seed_demo.py'],env=env,check=True,stdout=subprocess.DEVNULL)
        cls.process=subprocess.Popen([sys.executable,'-m','uvicorn','app.main:app','--host','127.0.0.1','--port',str(cls.port)],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        for _ in range(100):
            try:urllib.request.urlopen(cls.base,timeout=.5).close();return
            except (OSError,urllib.error.URLError):
                if cls.process.poll() is not None:raise RuntimeError('Server did not start')
                time.sleep(.1)
        raise RuntimeError('Server timeout')
    @classmethod
    def stop(cls):cls.process.terminate();cls.process.wait(timeout=10)
    @classmethod
    def tearDownClass(cls):
        cls.stop()
        import gc
        gc.collect()
        for attempt in range(30):
            try:cls.tmp.cleanup();return
            except PermissionError:
                if attempt==29:raise
                time.sleep(.1)

    def setUp(self):self.client=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()),NoRedirect())
    def request(self,path,data=None):
        request=urllib.request.Request(self.base+path,data=urllib.parse.urlencode(data).encode() if data is not None else None)
        try:r=self.client.open(request,timeout=5)
        except urllib.error.HTTPError as error:r=error
        with r:return r.status,r.read().decode(),r.headers
    def token(self,path='/login'):
        status,body,_=self.request(path);self.assertEqual(status,200);return re.search(r'name="csrf" value="([^"]+)"',body).group(1)
    def test_auth_ownership_crud_and_persistence(self):
        status, _, headers = self.request('/projects')
        self.assertEqual(status, 303)
        self.assertEqual(headers['Location'], '/login?required=1')
        self.assertIn('로그인이 필요하거나 세션이 만료되었습니다', self.request(headers['Location'])[1])
        token=self.token();self.assertEqual(self.request('/login',{'username':'jun_demo','password':'wrong','csrf':token})[0],400)
        self.assertEqual(self.request('/login',{'username':'jun_demo','password':'Learn-2026-demo!','csrf':token})[0],303)
        status,body,_=self.request('/projects');self.assertEqual(status,200);token=re.search(r'name="csrf" type="hidden" value="([^"]+)"',body).group(1)
        status,_,headers=self.request('/projects',{'title':'학습 프로젝트','csrf':token});self.assertEqual(status,303);project=headers['Location']
        status,_,headers=self.request(project+'/tasks',{'title':'첫 작업','content':'기록하기','csrf':token});self.assertEqual(status,303);task=headers['Location']
        self.assertEqual(self.request(task+'/complete',{'csrf':token})[0],303);self.assertIn('완료',self.request(task)[1])
        with closing(sqlite3.connect(self.db)) as db:
            self.assertEqual(db.execute('SELECT status FROM tasks').fetchone()[0],'done');self.assertNotIn('Learn-',db.execute('SELECT password_hash FROM users LIMIT 1').fetchone()[0])
        self.stop();self.start();self.assertEqual(self.request(task)[0],200)
        # 실제 시험 DB의 만료시각을 과거로 바꿔 보호 요청 차단을 확인한다.
        with closing(sqlite3.connect(self.db)) as db:
            db.execute('UPDATE login_sessions SET expires_at=0');db.commit()
        self.assertEqual(self.request('/projects')[0],303)
        self.assertEqual(self.request('/login',{'username':'jun_demo','password':'Learn-2026-demo!','csrf':token})[0],303)
        with closing(sqlite3.connect(self.db)) as db:before_count=db.execute('SELECT COUNT(*) FROM projects').fetchone()[0]
        self.assertEqual(self.request('/projects',{'title':'거절할 입력','csrf':'bad'})[0],403)
        with closing(sqlite3.connect(self.db)) as db:self.assertEqual(db.execute('SELECT COUNT(*) FROM projects').fetchone()[0],before_count)
        owner_client=self.client
        self.client=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()),NoRedirect());other_token=self.token()
        self.request('/login',{'username':'other_demo','password':'Learn-2026-demo!','csrf':other_token})
        for path,data in [(project,None),(task,None),(task+'/edit',None),(task+'/complete',{'csrf':other_token}),(task+'/delete',{'csrf':other_token}),(project+'/tasks',{'title':'bad','content':'bad','csrf':other_token})]:self.assertEqual(self.request(path,data)[0],404)
        self.client=owner_client
        self.assertEqual(self.request(task+'/edit',{'title':'수정','content':'변경','csrf':token})[0],303)
        self.assertEqual(self.request(task+'/complete',{'csrf':'bad'})[0],403)
        self.assertEqual(self.request(task+'/delete',{'csrf':token})[0],303);self.assertEqual(self.request(task)[0],404)
        self.assertEqual(self.request('/logout',{'csrf':token})[0],303);self.assertEqual(self.request('/projects')[0],303)
if __name__=='__main__':unittest.main()
