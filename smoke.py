from playwright.sync_api import sync_playwright
from pathlib import Path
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
  # Topics saved before removal of the editor must still open after reload.
  p.evaluate("""()=>{
   state.topics.push([1,'Računari','Hardver',[['CPU','Procesor'],['RAM','Memorija']],[]])
   save()
  }""")
  p.reload()
  assert p.evaluate("""()=>{
   if(typeof add!=='undefined'||typeof slides!=='undefined')return false
   const clean=()=>!document.body.innerText.includes('Dodaj temu')&&!document.querySelector('input[type=file]')
   if(!clean())return false
   for(const s of [0,1]){
    school(s)
    if(!clean())return false
    for(const name of new Set(topics.filter(t=>t[0]===s).map(t=>t[1]))){
     school(s,subjectId(s,name))
     if(!clean())return false
    }
   }
   return true
  }""")
  click('Hardver');click('Simulacija')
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
    return ids.length>=291 && ids.every(i=>{
      topic(i)
      return app.querySelector('.trail') && topics[i][3].length===(courses.has(i)?10:12) &&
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
  # Curriculum coverage and state after editing a teacher's selection.
  assert p.evaluate("""()=>{
    const seen=new Set()
    for(const u of units){
      const key=u.subject+'|'+u.title
      if(seen.has(key)||!u.bridge)return false
      seen.add(key)
      const rows=topics[u.id][3]
      if(new Set(rows.map(r=>r[0])).size!==10)return false
      if(!rows.every(row=>{
        const opts=mathChoices.get(row)
        return opts.includes(row[1])&&new Set(opts).size===4&&mathHelp.get(row)!==row[1]
      }))return false
      if(u.generate)for(let a=2;a<=10;a++)for(let b=2;b<=6;b++){
        if(!Number.isInteger(u.generate(a,b)[2]))return false
      }
    }
    return seen.size===266
  }"""
  )
  p.evaluate('topic(units[0].id)')
  p.check('.examMark input')
  p.reload()
  p.evaluate('school(0,subjectId(0,units[0].subject))')
  p.check('#onlyAssigned')
  assert p.locator('[data-unit]:visible').count()==1
  p.fill('#findUnit','ZZZZ')
  assert p.locator('[data-unit]:visible').count()==0
  p.evaluate('explainUnit(units.find(u=>u.grammar).id)')
  p.fill('#word','likes')
  p.click('#gap')
  assert p.locator('#gapStatus.bad').count()==1
  p.fill('#word','liked')
  p.click('#gap')
  assert p.locator('#gapStatus.good').count()==1
  p.evaluate('numberGame(units.find(u=>u.generate).id)')
  for turn in range(5):
   a,h=map(int,p.locator('.unit p').first.inner_text().replace(' ','').replace('a=','').split(',h='))
   if not turn:
    p.fill('#num','-1')
    p.click('#verify')
    assert p.locator('.verdict.bad').count()==1
   p.fill('#num',str(a*h//2))
   p.click('#verify')
   assert p.locator('.verdict.good').count()==1
   p.click('.advance')
  assert p.evaluate("pathFor(units.find(u=>u.generate).id).done.experience")
  print(width,'Course OK')
  # Grade III: use the actual pyramid exercise from the combined exam.
  p.evaluate("""()=>{
    const u=units.find(x=>x.generate&&x.title==='Pravilna piramida · omotač')
    const row=topics[u.id][3].find(r=>r[0].endsWith('Oₒ=32, s=11'))
    start(studioKey([u.id]),2,[row],true,[u.id])
  }""")
  assert p.locator('.question sub.baseIndex').inner_text()=='osn'
  assert p.locator('.studyHint .fraction').count()==1
  p.locator('.choice').filter(has_text='176').click()
  for lang in ['sr','ru','en','sr']:
   p.select_option('.translateCard',lang)
   assert p.locator('.verdict .fraction').count()==2
   assert p.locator('.verdict .fraction').last.locator('bdi').all_text_contents()==['32 · 11','2']
   assert p.locator('.choice.good').count()==1
   assert p.evaluate('document.documentElement.scrollWidth <= innerWidth')
  print(width,'Textbook OK')
