"""Responsive browser tests. Local HTTP; no external purchase or report submission.
Optional CHROMIUM_PATH and SCREENSHOTS env vars.
"""
import os, threading, functools, re
from pathlib import Path
import time
def wait_condition(page,expression,arg=None):
    deadline=time.monotonic()+25
    while time.monotonic()<deadline:
        if page.evaluate(expression,arg):return
        page.wait_for_timeout(100)
    raise AssertionError(expression)
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from urllib.parse import urlparse,parse_qs
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
    def end_headers(self):
        for line in (root/"_headers").read_text().splitlines()[1:]:
            key,value=line.strip().split(":",1)
            self.send_header(key,value.strip())
        super().end_headers()
    """Serve ordinary files and byte ranges, like both static production hosts."""
    def log_message(self,*args):pass
    def send_head(self):
        self.range_length=None
        value=self.headers.get('Range','')
        match=re.fullmatch(r'bytes=(\d+)-(\d*)',value)
        path=Path(self.translate_path(self.path))
        if not match or not path.is_file():return super().send_head()
        size=path.stat().st_size
        start=int(match.group(1));end=min(int(match.group(2)) if match.group(2) else size-1,size-1)
        if start>=size or start>end:
            self.send_response(416);self.send_header('Content-Range',f'bytes */{size}');self.end_headers();return None
        self.range_length=end-start+1
        self.send_response(206);self.send_header('Content-Type',self.guess_type(str(path)))
        self.send_header('Content-Length',str(self.range_length));self.send_header('Accept-Ranges','bytes')
        self.send_header('Content-Range',f'bytes {start}-{end}/{size}');self.end_headers()
        stream=path.open('rb');stream.seek(start);return stream
    def copyfile(self,source,output):
        try:
            if self.range_length is None:return super().copyfile(source,output)
            remaining=self.range_length
            while remaining:
                chunk=source.read(min(remaining,64*1024))
                if not chunk:break
                output.write(chunk);remaining-=len(chunk)
        except (BrokenPipeError,ConnectionResetError):pass # closing a tab cancels its media fetch
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}/'
out=Path(os.environ.get('SCREENSHOTS','/tmp/crown-site-paid-qa'));out.mkdir(exist_ok=True,parents=True)
itch='https://cutufloc.itch.io/crown-of-the-wilds'
web='https://mariuseduardq132.github.io/Crown-of-the-Wilds/'
release='https://github.com/mariuseduardq132/Crown-of-the-Wilds/releases/download/v0.33.36/Crown-Setup-0.33.36-x64.exe'
stripe='https://buy.stripe.com/7sYcN57U6aiB0FzfKubfO00'
with sync_playwright() as pw:
    launch={'headless':True,'args':['--no-sandbox','--disable-dev-shm-usage']}
    if os.environ.get('CHROMIUM_PATH'):launch['executable_path']=os.environ['CHROMIUM_PATH']
    browser=pw.chromium.launch(**launch)
    for label,w,h in [('desktop',1440,900),('tablet',800,900),('mobile',390,844),('narrow',320,720)]:
        context=browser.new_context(viewport={'width':w,'height':h},device_scale_factor=1,reduced_motion='reduce',is_mobile=label in ['mobile','narrow'],has_touch=label in ['mobile','narrow'])
        external=[]
        def restrict(route):
            if route.request.url.startswith(base):route.continue_()
            else:external.append(route.request.url);route.abort()
        context.route('**/*',restrict)
        page=context.new_page();errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
        response=page.goto(base,wait_until='domcontentloaded');assert response and response.ok
        assert page.locator('#windows-download').get_attribute('href')==release
        assert page.locator('#itch-download').get_attribute('href')==itch
        assert '0.33.34' in page.locator('#itch-download').inner_text()
        assert 'Windows 0.33.36 · Gratuit' in page.locator('#windows-download').inner_text()
        assert 'Windows · 2 €' not in page.locator('body').inner_text()
        assert 'Doar extensia opțională The Far Shores costă 2 €' in page.locator('#descarca').inner_text()
        assert page.locator('#hero-mobile-play').get_attribute('href')==web
        assert page.locator('#mobile-play').get_attribute('href')==web
        assert 'Gratuit' in page.locator('#mobile-play').inner_text()
        assert page.locator(f'a[href="{web}"]').count()==3
        assert page.locator(f'a[href="{stripe}"]').count()==1
        assert page.locator(f'a[href="{itch}"]').count()==1
        assert page.locator(f'a[href="{release}"]').count()==5
        assert page.locator('a[href*="/releases/"]').count()==5
        assert all('0.33.36' in a.inner_text() for a in page.locator(f'a[href="{release}"]').all())
        assert page.locator('main video').count()==2
        for selector in ['#info','#trailer','#dlc','#descarca','#install','#galerie','#feedback-title']:assert page.locator(selector).count()==1
        assert page.locator('#motion').get_attribute('aria-pressed')=='true'
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1'),page.evaluate('({scroll:document.documentElement.scrollWidth,width:innerWidth})')
        assert page.locator('.gallery-card').count()==10
        assert page.locator('#noutati').get_attribute('data-release-version')=='0.33.36'
        assert page.locator('#noutati .release-card').count()>=3
        assert page.locator('.release-link').get_attribute('href')=='#noutati'
        for img in page.locator('#noutati img').all():
            img.scroll_into_view_if_needed();img.evaluate('(i)=>i.decode()')
            assert img.evaluate('(i)=>i.naturalWidth>0 && i.closest("a").getAttribute("href")===i.getAttribute("src")')
        assert page.locator('.progression-card').count()==2
        assert 'progresul hărții în timp real' in page.locator('#progres').inner_text().casefold()
        assert '0 misiuni finalizate' in page.locator('#progress-before').inner_text() and 'După 4 victorii' in page.locator('#progress-after').inner_text()
        for img in page.locator('.progression-card img').all():
            w_img,h_img=img.evaluate('(i)=>{const r=i.getBoundingClientRect();return [r.width,r.height]}')
            assert abs(h_img/w_img-9/16)<.02,(label,w_img,h_img)
        for img in page.locator('.gallery-card img').all():
            width,height=img.evaluate('(i)=>{const r=i.getBoundingClientRect();return [r.width,r.height]}')
            assert abs(height/width-9/16)<.02,(label,width,height)
        # Progressive fast-start metadata must report the complete run, not the first fragment.
        for id,expected in [('base',50.642400),('extra',51.531767)]:
            wait_condition(page,'(args)=>Math.abs(document.getElementById(args[0]).duration-args[1]) < .2',arg=[id,expected])
            assert page.locator(f'[data-duration="{id}"]').first.inner_text()==f'00:{int(expected+.5):02d}'
            assert page.locator('#'+id).evaluate('(v)=>v.videoWidth===1920&&v.videoHeight===1080&&!v.error')
        for img in page.locator('img').all():
            img.scroll_into_view_if_needed();img.evaluate('(i)=>i.decode()')
        assert page.evaluate("Array.from(document.querySelectorAll('img')).every(i=>i.complete&&i.naturalWidth>0)")
        page.evaluate('window.scrollTo(0,0)')
        page.screenshot(path=str(out/f'{label}.png'),full_page=True,animations='disabled')
        page.locator('#install').click();assert page.locator('#mobile').evaluate('(d)=>d.open')
        assert 'Android · Chrome' in page.locator('#mobile').inner_text() and 'iPhone · Safari' in page.locator('#mobile').inner_text()
        assert 'DLC The Far Shores este opțional și costă 2 €' in page.locator('#mobile').inner_text()
        assert page.locator('#mobile a').get_attribute('href')==web
        page.locator('#mobile button[aria-label="Închide"]').click();assert not page.locator('#mobile').evaluate('(d)=>d.open')
        page.locator('nav a[href="#dlc"]').click();assert page.evaluate('location.hash')=='#dlc'
        page.locator('#dlc details summary').click();assert page.locator('#dlc details').evaluate('(d)=>d.open')
        assert page.locator('#base').get_attribute('src')=='media/wilds.mp4'
        assert page.locator('#extra').get_attribute('src')=='media/shores.mp4'
        if label=='desktop':
            for id in ['base','extra']:page.locator('#'+id).evaluate('(v)=>v.muted=true')
            page.locator('[data-play="base"]').click();wait_condition(page,"document.getElementById('base').currentTime > .1")
            page.locator('[data-play="extra"]').click();wait_condition(page,"document.getElementById('extra').currentTime > .1")
            assert page.locator('#base').evaluate('(v)=>v.paused') and not page.locator('#extra').evaluate('(v)=>v.paused')
            page.locator('#extra').evaluate('(v)=>{v.currentTime=v.duration-3}')
            wait_condition(page,"(()=>{const v=document.getElementById('extra');return !v.seeking&&v.readyState>=2&&v.currentTime>v.duration-4})()")
            page.locator('#extra').evaluate('(v)=>v.pause()')
        page.locator('nav a[href="feedback.html"]').click();assert page.url.endswith('/feedback.html')
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1'),page.evaluate('({scroll:document.documentElement.scrollWidth,width:innerWidth})')
        assert 'Raport public' in page.locator('.notice').inner_text()
        assert page.locator('#report-preview').is_hidden()
        page.screenshot(path=str(out/f'feedback-{label}.png'),full_page=True,animations='disabled')
        page.locator('#prepare-report').click();assert page.locator('#report-preview').is_hidden()
        # A local test draft, not an actual submitted issue.
        title='Test local: teritoriul & animația'
        body='Exemplu local, fără date reale. <script>alert(1)</script>'
        page.locator('#report-summary').fill(title);page.locator('#report-details').fill(body)
        page.locator('#report-version').fill('0.33.29');page.locator('#report-steps').fill('1. Test local\n2. Verifică')
        page.locator('#prepare-report').click();assert page.locator('#report-preview').is_hidden()
        page.locator('#report-public').check();page.locator('#prepare-report').click();assert page.locator('#report-preview').is_visible()
        assert 'Nu a fost trimis niciun raport' in page.locator('#report-status').inner_text()
        assert page.locator('#preview-body script').count()==0 and body in page.locator('#preview-body').inner_text()
        parsed=urlparse(page.locator('#open-report').get_attribute('href'));params=parse_qs(parsed.query)
        assert parsed.netloc=='github.com' and parsed.path=='/mariuseduardq132/Crown-of-the-Wilds/issues/new'
        assert params['title']==['[Bug] '+title] and body in params['body'][0] and '0.33.29' in params['body'][0]
        if label=='desktop':page.screenshot(path=str(out/'feedback-preview.png'),full_page=True,animations='disabled')
        assert page.locator('#open-report').get_attribute('rel')=='noopener noreferrer'
        page.locator('#report-summary').fill('Text modificat');assert page.locator('#report-preview').is_hidden() and page.locator('#open-report').get_attribute('href') is None
        assert not errors,errors
        assert not external,external
        print('PASS',label,'responsive, gallery decoded, free Windows/mobile and paid DLC CTAs, installation dialog, trailer interaction, feedback validation and draft, no external traffic/submit')
        context.close()
    browser.close()
server.shutdown()
