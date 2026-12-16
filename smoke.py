from playwright.sync_api import sync_playwright
from pathlib import Path
import zipfile
import io
buffer=io.BytesIO()
with zipfile.ZipFile(buffer,"w",zipfile.ZIP_DEFLATED) as z:
 z.writestr('ppt/slides/slide1.xml','<a:root xmlns:a="test"><a:p>CPU: Procesor</a:p><a:p>RAM: Memorija</a:p></a:root>')
with sync_playwright() as pw:
 import os
 b=pw.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH'))
 for width in [360,1280]:
  p=b.new_page(viewport={'width':width,'height':860})
  p.set_default_timeout(5000)
  p.on('pageerror',lambda e: print(e))
  p.goto(Path('index.html').resolve().as_uri())
  def click(x):
   assert p.evaluate('document.documentElement.scrollWidth <= innerWidth')
   p.get_by_text(x,exact=False).first.click()
  click('Grafička škola');click('Grafički dizajn');click('Boje u štampi');click('Kartice')
  for i in range(3):click('Dodirni');p.get_by_role('button',name='Znam ✓').click()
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
  # Grade III shares subject names with the university but owns its own progress.
  assert p.evaluate("""() => {
    const ids=[...studioRows.keys()]
    return ids.length>=25 && ids.every(i=>{
      topic(i)
      return app.querySelector('.trail') && topics[i][3].length===4 &&
             app.scrollWidth<=innerWidth
    }) && [9,10,11].every(n=>schoolBlocks(ids.slice(0,n)).length===Math.ceil(n/10))
  }""")
  assert p.evaluate("""() => readings.every((r,i)=>meaning(i,r[4]).likely)
   && meaning(1,'Cycling cuts traffic near school.').likely
   && !meaning(1,'Cycling will not cut traffic.').likely
   && !meaning(1,'I like cycling.').likely""")
  p.evaluate('reading(1)')
  p.select_option('.translateCard','ru')
  p.fill('textarea','ride')
  p.click('#check')
  p.click('#write')
  assert p.locator('.translateCard').input_value()=='sr'
  p.fill('textarea','Fewer cars will be near school if pupils ride bikes.')
  p.click('#check')
  assert p.locator('#response .good').count()==1
  p.click('#accept')
  p.reload()
  assert p.evaluate('state.reading[1] && state.topics.at(-1)[2]==="Hardver"')
  p.evaluate('rally(studioBase)')
  for step in range(13):
   assert p.locator('.translateCard').input_value()=='sr'
   if not step:
    for language in ['ru','en','sr']:p.select_option('.translateCard',language)
   p.evaluate("""right=>{
     const prompt=app.querySelectorAll('.play h2')[1].textContent
     const row=studioRows.get(studioBase).find(r=>r.includes(prompt))
     const options=[...app.querySelectorAll('#picks button')]
     options.find(x=>row.includes(x.textContent)===right).click()
   }""",step>0)
   assert p.locator('#picks .good').count()==1
   p.click('.advance')
  assert '12 / 12' in p.locator('h2').first.inner_text()
  p.reload()
  assert p.evaluate('pathFor(studioBase).nextReview>Date.now()')
  print(width,'Grade III OK')
