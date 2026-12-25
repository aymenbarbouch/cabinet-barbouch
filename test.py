from pathlib import Path
from playwright.sync_api import sync_playwright
import re
from xml.etree import ElementTree as ET
from urllib.parse import unquote
pages=list(Path('dist').rglob('*.html'))
assert len(pages)>=45
assert len(ET.parse('release/sitemap.xml').getroot())==len(list(Path("release").rglob("*.html")))
for f in pages:
    for u in re.findall(r'(?:href|src)="([^"]+)"',f.read_text()):
        if ":" not in u:assert (f.parent/unquote(u)).exists(),u
    if any(x in f.read_text() for x in ['<h1>Brouillon ·','<h1>Draft ·','<h1>草稿 ·']):
        assert not Path("release",f.relative_to("dist")).exists() and "noindex" in f.read_text()
        continue
    q=Path("release",f.relative_to("dist")).read_text()
    assert q.count("hreflang=")==4 and "canonical" in q
with sync_playwright() as p:
    import os
    b=p.chromium.launch(executable_path=os.getenv('CHROME'),args=['--no-sandbox'])
    page=b.new_page()
    for w in [1440,375]:
        page.set_viewport_size(dict(width=w,height=950))
        for f in pages:
            page.goto(f.resolve().as_uri())
            assert page.locator('h1').count()==1
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth && [...document.images].every(x=>x.naturalWidth)'),(w,f)
            if f==Path('dist/index.html'):page.screenshot(path=f'../home{w}.png')
    page.goto(Path('dist/index.html').resolve().as_uri())
    for el in ['header .langs a:last-child','nav a:nth-child(2)','.row:nth-child(3)','header .langs a:nth-child(2)','.btn']:
        page.locator(el).click()
        print(page.title())
