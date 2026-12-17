from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as p:
 b=p.chromium.launch()
 t=b.new_page(viewport={'width':844,'height':390});t.on('pageerror',lambda e:print('ERROR',e))
 t.goto(Path('fishing-game/index.html').resolve().as_uri());t.wait_for_timeout(300)
 for i in range(5):
  t.select_option('#lake',index=i);t.click('#act');t.wait_for_function("mode==='bite'",timeout=6000);t.click('#act');t.wait_for_function("mode==='caught'");print(t.locator('#hint').inner_text(),flush=True);t.click('#book');assert '1 /' in t.locator('#list').inner_text();t.click('#closeLog')
 t.reload();t.click('#book');assert '1 /' in t.locator('#list').inner_text();print('persisted')
