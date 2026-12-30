"""Static site integrity. Run from repository directory. No external actions."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlparse
import subprocess
import hashlib
import re
root=Path(__file__).resolve().parents[1]
class Page(HTMLParser):
    def __init__(self):
        super().__init__(); self.nodes=[]; self.ids={}
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs);self.nodes.append((tag,attrs))
        if 'id' in attrs:
            assert attrs['id'] not in self.ids, f"duplicate ID {attrs['id']}"
            self.ids[attrs['id']]=attrs
pages={}
for name in ['index.html','feedback.html']:
    page=Page();page.feed((root/name).read_text());pages[name]=page
refs=0
for name,page in pages.items():
    for tag,a in page.nodes:
        if tag=='img':assert a.get('alt'),a
        if tag=='label' and a.get('for'): assert a['for'] in page.ids, a
        if a.get('aria-labelledby'):assert a['aria-labelledby'] in page.ids,a
        for key in ['src','href','poster']:
            link=a.get(key)
            if not link:continue
            parsed=urlparse(link)
            if not parsed.scheme:
                destination=parsed.path or name
                assert (root/destination).is_file(), f'missing {destination}'
                if parsed.fragment:
                    assert destination in pages and parsed.fragment in pages[destination].ids, f'broken anchor {link}'
            refs+=1
index=(root/'index.html').read_text();p=pages['index.html'];feedback=(root/'feedback.html').read_text()
web='https://mariuseduardq132.github.io/Crown-of-the-Wilds/'
assert 'Jocul de bază este gratuit: instalatorul Windows 0.33.35 este disponibil pe GitHub' in index
assert 'Doar extensia digitală opțională pentru ambele platforme costă 2,00 €' in index
assert 'Windows · 2 €' not in index and 'Windows · 2 €' not in feedback
assert 'Instalatorul Windows costă' not in index and 'Oferta plătită de pe itch.io' not in index
assert 'Cumpără pentru Windows' not in index and 'Cumpără jocul pentru Windows' not in index
assert index.count(web)==3
for id in ['hero-mobile-play','mobile-play','dialog-mobile-play']:assert p.ids[id]['href']==web
assert 'Android · Chrome' in index and 'iPhone · Safari' in index
release='https://github.com/mariuseduardq132/Crown-of-the-Wilds/releases/download/v0.33.35/Crown-Setup-0.33.35-x64.exe'
assert index.count(release)==5
assert all(a.get('href')==release for _,a in p.nodes if '/releases/' in a.get('href',''))
assert 'downloads.js' not in index and not (root/'downloads.js').exists()
assert p.ids['itch-download']['href']=='https://cutufloc.itch.io/crown-of-the-wilds' and 'itch.io · Windows 0.33.34 · Gratuit' in index
assert index.count('https://buy.stripe.com/7sYcN57U6aiB0FzfKubfO00')==1
assert index.count('2,00 €')>=2 and 'Nu include' in feedback and 'Raport public' in feedback
assert 'pagina de confirmare' in index and 'coduri de licență' in feedback
assert 'DLC The Far Shores este opțional și costă 2 €' in index
assert 'Doar licența DLC este cu plată' in index
assert 'GitHub Notifications' in feedback and 'nu are o căsuță privată proprie' in feedback
videos=[a for tag,a in p.nodes if tag=='video']
assert {v['id'] for v in videos}=={'base','extra'}
assert all('controls' in v and 'autoplay' not in v and 'aria-label' in v and 'playsinline' in v for v in videos)
assert {v['src'] for v in videos}=={'media/wilds.mp4','media/shores.mp4'}
assert {v['poster'] for v in videos}=={'media/wilds-trailer.webp','media/shores-trailer.webp'}
# Verified pricing-correct 1080p web variants; source masters remain separate.
for filename,sha in {'media/wilds.mp4':'a0105449e2b32b464454a19554dee5f6ba67f0eda00fef71ee8862f499d89f80','media/shores.mp4':'4cd0cdf59ba51934c6fd6d803b17fe8a2e4c3cef47af37a04020297ab03b5126'}.items():
    asset=root/filename
    assert 0<asset.stat().st_size<=11_000_000,filename
    assert hashlib.sha256(asset.read_bytes()).hexdigest()==sha,filename
assert {'base','extra'}=={a['data-play'] for _,a in p.nodes if 'data-play' in a}
assert p.ids['windows-download']['href']==release
assert p.ids['noutati']['data-release-version']=='0.33.35'
assert 'hidden' not in p.ids['galerie'], 'Gallery must contain real captures before delivery'
assert 'noutati' in p.ids and p.ids['noutati'].get('data-release-version')
assert p.ids['noutati']['data-release-version'] in index
release_images=[a for t,a in p.nodes if t=='img' and a.get('src','').startswith('media/gallery/'+p.ids['noutati']['data-release-version']+'/')]
assert len(release_images)>=3 and all((root/a['src']).stat().st_size<600_000 for a in release_images)
assert 'sesiuni de joc de test' in index
assert len([a for t,a in p.nodes if t=='img' and a.get('src','').startswith('media/gallery/')])>=6
assert hashlib.sha256((root/'media/wilds.webp').read_bytes()).hexdigest()=='6e785f55eafefe46334260d4967217302189875b17b4e5fcf664edd7d3048d6a', 'Old atlas art'
assert 'Progresul hărții în timp real' in index and 'Progresul se salvează local' in index
assert 'progres' in p.ids and 'progress-before' in p.ids and 'progress-after' in p.ids
assert {a['src'] for t,a in p.nodes if t=='img' and a.get('src','').startswith('media/wilds-progress-')}=={'media/wilds-progress-before.webp','media/wilds-progress-after.webp'}
for src in re.findall(r'url\(([^)]+)\)',(root/'site.css').read_text()):
    assert (root/src.strip("'\"")).is_file(),src
for script in ['site.js','feedback.js']:subprocess.run(['node','--check',str(root/script)],check=True)
print(f'PASS {refs} links/assets, both videos, authentic gallery files, free Windows and mobile links, paid DLC checkout, feedback labels, JS syntax')
