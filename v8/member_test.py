"""Offline Chromium checks. All requests are intercepted, including simulated email links and PostgREST."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import os,re
root=Path(__file__).resolve().parents[2]/'beta13-site'
origin='https://wrguide-v8-development.vercel.app'
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROME','/usr/bin/chromium'),args=['--no-sandbox'])
 for w in [320,390,430,768,1440]:
  for mock in (False,True):
   t=b.new_page(viewport=dict(width=w,height=844),has_touch=True)
   t.set_default_timeout(3500)
   errors=[];calls=[];state={'name':'測試者','stars':{'bard'},'recent':[],'limited':True}
   t.on('pageerror',lambda e:errors.append(str(e)))
   def route(r):
    url=r.request.url
    if url.startswith(origin+'/'):
     f=root/url[len(origin)+1:].split('?')[0]
     if f.name=='app.js':
      return r.fulfill(content_type='text/javascript',body=re.sub(r'const config=.*', 'const config='+('{url:"https://mock.invalid",key:"mock"}' if mock else 'null'),f.read_text()))
     if f.is_file():return r.fulfill(path=f)
    if mock and url.startswith('https://mock.invalid/'):
     headers={'Access-Control-Allow-Origin':origin,'Access-Control-Allow-Headers':'authorization,apikey,content-type,prefer','Access-Control-Allow-Methods':'GET,POST,DELETE,PATCH'}
     if r.request.method=='OPTIONS':return r.fulfill(headers=headers,status=204)
     data=r.request.post_data_json if r.request.post_data else None
     if '/rest/v1/' in url:
      if 'my_premium?' in url:return r.fulfill(headers=headers,json=state.get('plan',[]))
      if 'profiles?' in url:
       if data:state['name']=data['display_name']
       out=[{'display_name':state['name']}]
      elif 'favorite_heroes?' in url:
       if data:state['stars'].update(x['hero_id'] for x in data)
       if r.request.method=='DELETE':state['stars'].discard(url.split('hero_id=eq.')[1])
       out=[{'hero_id':x} for x in state['stars']]
      else:
       if isinstance(data,list):state['recent']=data
       if r.request.method=='DELETE':state['recent']=[]
       out=state['recent']
      return r.fulfill(headers=headers,json=out)
     if url.endswith('/settings'):return r.fulfill(headers=headers,json={'external':{'google':w==390}})
     if '/authorize?' in url:
      assert 'provider=google' in url and 'code_challenge_method=s256' in url
      return r.fulfill(content_type='text/html',body='<script>location.replace("'+origin+'/pages/member.html?code=oauth")</script>')
     if url.endswith('/otp') and state['limited']:
      return r.fulfill(status=429,headers=headers,json={'error_code':'over_email_send_rate_limit'})
     calls.append((url.split('/')[-1],data))
     if '/token?' in url:
      if data.get('auth_code')=='bad':return r.fulfill(status=400,headers=headers,json={})
      return r.fulfill(headers=headers,json={'user':{'id':'fake','email':'test@example.invalid'},'refresh_token':'dummy-refresh','access_token':'dummy-access','expires_in':120})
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
    t.evaluate("localStorage['wr11.pkce']='prior'")
    tap('login')
    t.fill('form input','test@example.invalid')
    t.click('form button[type=submit]')
    t.get_by_text('測試站已達寄信上限',exact=False).wait_for()
    assert t.evaluate("localStorage['wr11.pkce']==='prior'")
    assert t.locator('form button[type=submit]').is_disabled()
    check()
    t.reload();tap('login')
    assert t.locator('form button[type=submit]').is_disabled()
    if w==390:
     tap('google');t.wait_for_url(origin+'/pages/member.html*');t.locator('[data-account=out]').wait_for()
     assert t.evaluate("localStorage['wr11.pkce']==='prior'")
     with t.expect_request('**/logout*'):tap('out')
    else:assert not t.locator('[data-account=google]').count()
    state['limited']=False
    for mode in ['signup','login']:
     t.evaluate("localStorage.removeItem('wr12.retry')")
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
     if w==390 and mode=='login':
      state['plan']=[dict(checked_at='2026-12-18T00:00:00Z',expires_at='2026-12-18T00:00:02Z')]
      tap('reload')
      t.get_by_text('Premium 會員 · 全站免廣告',exact=False).first.wait_for()
      t.evaluate("history.replaceState(null,'','?ads=preview')")
      assert not t.evaluate("previewAd('guide-end')")
      state['plan']=[]
      t.wait_for_function("!!previewAd('list-end')")
      t.locator('.plan13').get_by_text('免費會員',exact=True).count()
      assert t.locator('.plan13').inner_text()=='免費會員'
      print('premium expiry passed')
     t.evaluate("localStorage.wrStars=JSON.stringify(['jinx'])")
     t.reload();t.locator('[data-account=out]').wait_for()
     assert 'jinx' not in state['stars']
     t.once('dialog',lambda d:d.dismiss());tap('merge')
     assert 'jinx' not in state['stars']
     t.once('dialog',lambda d:d.accept());tap('merge')
     t.locator('[data-account=merge]').wait_for(state='detached')
     assert state['stars']=={'bard','jinx'}
     tap('edit');t.fill('.authStage input','新暱稱');t.get_by_text('儲存暱稱').click()
     t.get_by_text('暱稱已更新').wait_for()
     t.evaluate("let s=JSON.parse(localStorage['wr12.session']);s.until=0;localStorage['wr12.session']=JSON.stringify(s)")
     t.reload();t.get_by_text('新暱稱',exact=True).wait_for()
     assert any('refresh_token' in a for a,_ in calls)
     state['stars'].remove('jinx')
     tap('reload');t.locator('[data-account=merge]').wait_for()
     if mode=='signup':
      t.locator('[data-tracking]').click()
      t.goto(origin+'/pages/heroes.html?hero=jinx')
      t.locator('[data-star]').wait_for()
      with t.expect_request('**/favorite_heroes?on_conflict=*'):t.locator('[data-star]').click()
      t.get_by_text('已收藏',exact=True).wait_for()
      assert state['recent'][0]['hero_id'].startswith('jinx:rift:')
      t.locator('[data-star]').click()
      t.get_by_text('＋ 收藏',exact=True).wait_for()
      t.goto(origin+'/pages/member.html')
      t.locator('.recentLink').wait_for()
      t.once('dialog',lambda d:d.accept());t.locator('[data-clearrecent]').click()
      t.locator('.recentLink').wait_for(state='detached')
      assert not state['recent']
     check()
     with t.expect_request('**/logout*'):tap('out')
     assert t.evaluate("!localStorage['wr12.session']&&JSON.parse(localStorage.wrStars)[0]==='jinx'")
   t.locator('.account11 h3').get_by_text('訪客').wait_for()
   assert not errors,errors
   print(w,mock,'OK',flush=True);t.close()
