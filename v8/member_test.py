"""Offline Chromium checks. All requests are intercepted, including simulated OTP."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import os,re
root=Path(__file__).resolve().parents[2]/'beta11-site'
origin='https://wrguide-v8-development.vercel.app'
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROME','/usr/bin/chromium'),args=['--no-sandbox'])
 for w in [320,390,430,768,1440]:
  for mock in (False,True):
   t=b.new_page(viewport=dict(width=w,height=844),has_touch=True)
   t.set_default_timeout(3500)
   errors=[];calls=[]
   t.on('pageerror',lambda e:errors.append(str(e)))
   def route(r):
    url=r.request.url
    if url.startswith(origin+'/'):
     f=root/url[len(origin)+1:].split('?')[0]
     if f.name=='app.js':
      return r.fulfill(content_type='text/javascript',body=re.sub(r'const config=.*', 'const config='+('{url:"https://mock.invalid",key:"mock"}' if mock else 'null'),f.read_text()))
     if f.is_file():return r.fulfill(path=f)
    if mock and url.startswith('https://mock.invalid/auth/v1/'):
     headers={'Access-Control-Allow-Origin':origin,'Access-Control-Allow-Headers':'authorization,apikey,content-type','Access-Control-Allow-Methods':'POST'}
     if r.request.method=='OPTIONS':return r.fulfill(headers=headers,status=204)
     data=r.request.post_data_json
     calls.append((url.split('/')[-1],data))
     if '/token?' in url:
      if data['auth_code']=='bad':return r.fulfill(status=400,headers=headers,json={})
      return r.fulfill(headers=headers,json={'user':{'id':'fake','email':'test@example.invalid'},'access_token':'dummy-access','expires_in':120})
     return r.fulfill(headers=headers,json={})
    errors.append(url);r.abort()
   t.route('**/*',route)
   t.goto(origin+'/pages/member.html')
   def tap(name):t.locator('[data-account='+name+']').tap()
   def check():assert t.evaluate('document.documentElement.scrollWidth<=innerWidth')
   t.locator('.account11').wait_for();check()
   if not mock:
    tap('demo');check();tap('out')
    assert not calls and not t.locator('.account11 input').count()
   else:
    for mode in ['signup','login']:
     tap(mode);check()
     t.fill('form input','test@example.invalid')
     t.click('form button[type=submit]')
     t.get_by_text('請查看團隊信箱',exact=False).wait_for()
     assert calls[-1][1]['create_user']==(mode=='signup')
     assert len(calls[-1][1]['code_challenge'])==43
     for code in ['bad','valid']:
      t.goto(origin+'/pages/member.html?code='+code)
      if code=='bad':t.get_by_text('連結無效',exact=False).wait_for()
      assert '?' not in t.url
     t.locator('[data-account=out]').wait_for();check()
     assert 'dummy-access' not in t.evaluate('JSON.stringify(localStorage)+JSON.stringify(sessionStorage)')
     with t.expect_request('**/logout*'):tap('out')
   t.locator('.account11 h3').get_by_text('訪客').wait_for()
   assert not errors,errors
   print(w,mock,'OK',flush=True);t.close()
