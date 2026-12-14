from playwright.sync_api import sync_playwright
from pathlib import Path
import zipfile
import io
buffer=io.BytesIO()
with zipfile.ZipFile(buffer,"w",zipfile.ZIP_DEFLATED) as z:
 z.writestr('ppt/slides/slide1.xml','<a:root xmlns:a="test"><a:p>CPU: Procesor</a:p><a:p>RAM: Memorija</a:p></a:root>')
with sync_playwright() as pw:
 b=pw.chromium.launch()
 for width in [360,1280]:
  p=b.new_page(viewport={'width':width,'height':860})
  p.set_default_timeout(5000)
  p.on('pageerror',lambda e: print(e))
  p.goto(Path('index.html').resolve().as_uri())
  def click(x):
   assert p.evaluate('document.documentElement.scrollWidth <= innerWidth')
   p.get_by_text(x,exact=False).first.click()
  click('Grafička škola');click('Grafički dizajn');click('Boje u štampi');click('Kartice')
  for i in range(3):click('Dodirni');click('Znam')
  click('Nazad na temu');click('Probni test')
  for i in range(3):
   assert p.locator('.choice').count()==3
   p.locator('.choice').first.click()
   assert p.locator('.choice.good').count()==1
   p.locator('.advance').click()
  click('Dodaj temu');p.select_option('select','1');p.fill('[name=subject]','Računari');p.fill('[name=titleText]','Hardver')
  p.set_input_files('[type=file]',dict(name="test.pptx",mimeType="application/octet-stream",buffer=buffer.getvalue()));p.wait_for_function("document.querySelector('textarea').value.includes('CPU')")
  click('Predloži');click('Sačuvaj');p.reload();click('Hardver');click('Simulacija')
  for i in range(2):
   assert p.locator('.cue svg').count()==1
   expected='Procesor' if 'CPU' in p.locator('.question').inner_text() else 'Memorija'
   click('Procesor')
   assert expected in p.locator('.choice.good').inner_text()
   assert p.locator('.choice.bad').count()==int(expected!='Procesor')
   assert p.locator('.choice:disabled').count()==2
   p.locator('.advance').click()
  click('Ponovi greške');click('Memorija');p.locator('.advance').click();click('Bravo')
  print(width,'OK')
