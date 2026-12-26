"""Rebuild the public v14 HTML with the original WebP assets provided separately.
Run from this directory: python build.py /path/to/original-assets ./dist
"""
import sys, shutil, json
from pathlib import Path
src=Path(__file__).resolve().parent
assets,out=map(Path,sys.argv[1:])
out.mkdir(parents=True,exist_ok=True)
for name in ['bee.webp','gallery.webp','portrait.webp']:
 shutil.copyfile(assets/name,out/name)
for name in ['contact.js','style.css','sitemap.xml','robots.txt']:
 shutil.copyfile(src/name,out/name)
for lang in ['fr','en','zh']:
 data=json.loads((src/(lang+'.json')).read_text())
 for path,page in data['pages'].items():
  dest=out/path
  dest.parent.mkdir(parents=True,exist_ok=True)
  for key in ["svg","dock","form","address"]:
   page=page.replace("@@"+key+"@@",data.get(key,""))
  dest.write_text(page.replace('@@CONTACT@@',data['contact']).replace('@@FOOTER@@',data['footer']))
