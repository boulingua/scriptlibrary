#!/usr/bin/env python3
"""Check every local HTML link, fragment, script, font CSS URL and download."""
from pathlib import Path
from bs4 import BeautifulSoup
from urllib.parse import urlparse,unquote
import sys,re,tomllib
root=Path(sys.argv[1] if len(sys.argv)>1 else 'public').resolve();bad=[];checked=0
base='/scriptlibrary/'
def target(url,current):
    global checked
    u=urlparse(url)
    if u.scheme or u.netloc:return
    if not u.path:return
    path=unquote(u.path)
    if path.startswith(base):dest=root/path[len(base):]
    elif path.startswith('/'):bad.append((current,url,'outside project base'));return
    else:dest=current.parent/path
    if dest.is_dir():dest=dest/'index.html'
    checked+=1
    if not dest.exists():bad.append((current,url,'missing'))
    elif u.fragment and dest.suffix=='.html':
        page=BeautifulSoup(dest.read_text(),'html.parser')
        if not page.find(id=unquote(u.fragment)):bad.append((current,url,'missing anchor'))
# This standalone workflow does not run the suite-wide analytics gate.
# Match the built tracker to the Hugo settings and the public disclosure.
config = tomllib.loads((Path(__file__).resolve().parents[1] / 'hugo.toml').read_text())
domain = urlparse(config['baseURL']).netloc + urlparse(config['baseURL']).path.rstrip('/')
src = config['params']['plausible']['src']
if config['params']['plausible']['domain'] != domain or urlparse(src).netloc != 'analytics.hellebo.de':
    raise SystemExit('Unexpected analytics host or site identifier')
privacy = root / 'privacy/index.html'
if not privacy.is_file():
    raise SystemExit('Missing privacy notice')
for p in root.rglob('*.html'):
    s=BeautifulSoup(p.read_text(),'html.parser')
    if not s.select_one('meta[http-equiv="refresh" i]'):
        trackers = s.select('script[data-domain],script[src*="analytics.hellebo.de"],script[src*="plausible.io"]')
        if len(trackers) != 1 or trackers[0].get('src') != src or trackers[0].get('data-domain') != domain or not trackers[0].has_attr('defer'):
            bad.append((p, domain, 'expected exactly one matching deferred analytics script'))
    if p == privacy:
        notice = ' '.join(s.stripped_strings)
        if not all(token in notice for token in ('Plausible Analytics is enabled on this website.', src, domain)) or 'Plausible Analytics is disabled' in notice:
            bad.append((p, domain, 'privacy notice must describe the deployed tracker'))
    if s.select_one('img[src*=".met.vgwort.de"],link[href*=".met.vgwort.de"]'):
        bad.append((p, 'VG WORT', 'unexpected counting pixel'))
    for el in s.select('[href],[src]'):
        value=el.get('href',el.get('src',''))
        if value.startswith('#'):
            if len(value)>1 and not s.find(id=unquote(value[1:])):bad.append((p,value,'missing anchor'))
        else:target(value,p)
for p in root.rglob('*.css'):
    for value in re.findall(r'url\([\'"]?([^\)\'\"]+)',p.read_text()):target(value,p)
for p,url,reason in bad:print(p.relative_to(root),url,reason)
print(checked,'local references;',len(bad),'failures')
raise SystemExit(bool(bad))
