"""Browser acceptance checks. Run from repo root with Playwright Chromium."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.getenv('CHROME_BIN'))
    t = b.new_page(viewport={'width':390,'height':844})
    errors = []
    t.on('pageerror', lambda error: errors.append(str(error)))
    t.goto(Path('fishing-game/stationary.html').resolve().as_uri())
    def empty():
        t.click('#book')
        assert not t.locator('#list figure, #list img').count()
        assert 'first sticker' in t.inner_text('#list')
        assert not t.evaluate("roster.some(n=>document.body.innerText.toLowerCase().includes(n))")
        t.click('#closeLog')
    t.click('#time')
    empty()
    t.click('#act')
    t.click('#act')
    empty()
    for i in range(5):
        t.select_option('#lake',index=i)
        empty()
        t.click('#act')
        t.wait_for_function("mode==='bite'",timeout=6000)
        if i==0:
            t.click('#book')
            t.wait_for_timeout(2500)
            t.click('#closeLog')
            assert t.evaluate("mode==='bite'")
        t.click('#act')
        assert t.evaluate("mode==='caught' && pool().some(([n])=>n===target.name)")
        t.click('#book')
        assert t.locator('figure').count()==1
        assert t.inner_text('figcaption').lower()==t.evaluate('target.name')
        t.click('#closeLog')
    t.reload()
    t.select_option('#lake',index=0)
    t.click('#book')
    assert t.locator('figure').count()==1
    t.click('#closeLog')
    # Force the same species for a second cast, then use normal timing and UI.
    t.click('#act')
    t.evaluate("target.name=Object.keys(record).find(k=>k.startsWith(sel.value+'-')).slice(9)")
    t.wait_for_function("mode==='bite'",timeout=6000)
    t.click('#act')
    t.click('#book')
    assert t.locator('figure').count()==1 and '2 caught' in t.inner_text('#list')
    t.click('#closeLog')
    # Known repeat and art fixtures. Include corrupt and foreign-lake entries.
    t.evaluate("""localStorage.setItem('northwoods-virtual-v2',JSON.stringify({
      '27013300-walleye':2,'27013300-black crappie':1,'27013300-bluegill':3,
      '27013300-pumpkinseed':-1,'16000100-lake trout':2
    }))""")
    t.reload()
    t.select_option('#lake',index=0)
    t.click('#book')
    t.wait_for_function("document.querySelectorAll('figure img').length===2")
    assert t.locator('figure').count()==3 and '6 caught' in t.inner_text('#list')
    assert 'lake trout' not in t.inner_text('#list').lower()
    if os.getenv('CAPTURE'): t.screenshot(path=os.environ['CAPTURE'])
    assert not errors, errors
    print('PASS: hidden roster, early pull, five lake catches, reload, count and artwork fixtures')
    b.close()
