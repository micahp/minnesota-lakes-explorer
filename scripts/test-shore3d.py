"""W1–W4 acceptance checks for the 3D walkable shore. Run from repo root with Playwright Chromium.

Covers the planned scenarios in fishing-game/shore.feature: walking without
casting, pier boarding and collision, reading the water (attention range,
continuous approach, nibble vs full dip), one-catch-per-hook under rapid taps,
skip-and-reload interruption safety, reduced motion, stranded-save recovery and
stale-window expiry. No wallet, contract or network access is involved.
"""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

URL = Path('fishing-game/index.html').resolve().as_uri() + '?lowres'
LONG = 20000

def act(t, n=1):
    for _ in range(n):
        t.click('#act', force=True, no_wait_after=True)

def wait(t, expr, timeout=LONG):
    t.wait_for_function(expr, timeout=timeout, polling=100)

def settle(t, ms=700):
    t.wait_for_timeout(ms)

def walk(t, key, ms):
    t.keyboard.down(key)
    t.wait_for_timeout(ms)
    t.keyboard.up(key)

def dist(a, b):
    return ((a['x'] - b['x']) ** 2 + (a['z'] - b['z']) ** 2) ** .5

with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader'])
    t = b.new_page(viewport={'width': 390, 'height': 844})
    errors = []
    t.on('pageerror', lambda e: errors.append(str(e)))
    t.on('console', lambda m: errors.append('console: ' + m.text) if m.type == 'error' else None)
    t.goto(URL)
    wait(t, 'window.game && game.mode==="idle"')
    wait(t, 'game.anglerVisible()')  # first rendered frame
    print('fps', t.evaluate('game.fps'))

    # ---------- W1 · Explore on foot ----------
    # Arrows walk; release stops; camera keeps the angler in view; walking never casts.
    p0 = t.evaluate('game.pos()')
    walk(t, 'ArrowUp', 900)
    p1 = t.evaluate('game.pos()')
    settle(t, 600)
    p2 = t.evaluate('game.pos()')
    assert dist(p0, p1) > .2, 'arrows did not walk'
    assert dist(p1, p2) < .02, 'did not stop on release'
    assert t.evaluate('game.anglerVisible()'), 'camera lost the angler while walking'
    assert t.evaluate('game.mode') == 'idle', 'walking triggered a cast'

    # Blocked at the shoreline: never clips into the water.
    t.evaluate('game.teleport(0,-2); game.face(0,10)')
    settle(t)
    walk(t, 'ArrowUp', 2500)
    e = t.evaluate('game.pos()')
    assert t.evaluate('game.walkable(%f,%f)' % (e['x'], e['z'])), 'walked into the water'
    assert e['z'] <= t.evaluate('game.shores(%f)' % e['x']) - .35 + .02, 'crossed the shoreline'
    assert t.evaluate('game.anglerVisible()')

    # Board the pier, then its side edge blocks stepping off into the water.
    t.evaluate('game.teleport(8,-0.5); game.face(8,10)')
    settle(t)
    walk(t, 'ArrowUp', 2500)
    q = t.evaluate('game.pos()')
    assert t.evaluate('game.onPier()'), 'could not walk onto the pier'
    assert q['y'] > .5, 'not standing on the pier deck'
    walk(t, 'ArrowRight', 1500)
    s = t.evaluate('game.pos()')
    assert t.evaluate('game.walkable(%f,%f)' % (s['x'], s['z'])), 'clipped off the pier into the water'
    assert s['x'] <= 9.12, 'walked through the pier side rail'
    assert t.evaluate('game.anglerVisible()')

    # Drag walks; a quick tap never casts (movement and casting are distinct inputs).
    t.evaluate('game.teleport(2,-3); game.face(2,5)')
    settle(t)
    t.mouse.move(195, 422)
    t.mouse.down()
    t.mouse.move(195, 262, steps=8)
    settle(t, 300)
    t.mouse.up()
    d = t.evaluate('game.pos()')
    assert dist(d, {'x': 2, 'z': -3}) > .2, 'drag did not walk'
    assert t.evaluate('game.mode') == 'idle', 'drag triggered a cast'
    t.mouse.click(195, 300)
    settle(t, 400)
    assert t.evaluate('game.mode') == 'idle', 'a tap on the water cast a line'

    # ---------- W2 · Read the water ----------
    # Cast beyond every shadow's attention range: no bite, and the line retrieves.
    t.evaluate('for(let i=0;i<4;i++) game.placeFish(i,25,25)')
    t.evaluate('game.teleport(8,10); game.face(8,30)')  # pier end, out over open water
    settle(t)
    act(t)
    wait(t, 'game.mode==="soak"')
    land = t.evaluate('game.landing()')
    assert land, 'no landing point'
    settle(t, 1500)
    assert t.evaluate('game.fish().every(f=>!f.engaged)'), 'a distant shadow engaged'
    act(t)  # Reel in
    assert t.evaluate('game.mode') == 'idle' and t.evaluate('game.landing()') is None, 'could not retrieve the line'

    # A shadow in range turns and swims continuously to the float before nibbling.
    t.evaluate('game.placeFish(0, %f, %f)' % (land['x'], land['z'] - 1.3))
    act(t)
    wait(t, 'game.mode==="soak"')
    f0 = t.evaluate('game.fish()[0]')
    assert f0['engaged'], 'nearby shadow did not engage'
    wait(t, 'game.mode==="nibble"')
    f1 = t.evaluate('game.fish()[0]')
    assert dist(f1, land) < .5 and dist(f1, land) < dist(f0, land), 'fish did not reach the float'

    # Pull during a nibble: a miss, no catch, no name revealed.
    body = t.evaluate('document.body.innerText').lower()
    assert f0['species'] not in body, 'species name leaked before landing'
    act(t)
    assert t.evaluate('game.mode') == 'idle', 'early pull did not reset'
    assert t.evaluate('Object.keys(game.record()).length') == 0, 'early pull saved a catch'
    assert t.evaluate('game.fish()[0].engaged') is False, 'spooked shadow stayed engaged'

    # Recast: only the full submersion is the hook opportunity; nibbles keep the float visible.
    t.evaluate('game.placeFish(0, %f, %f)' % (land['x'], land['z'] - 1.3))
    act(t)
    wait(t, 'game.mode==="soak"')
    wait(t, 'game.mode==="nibble"')
    settle(t, 300)
    assert t.evaluate('game.mode') == 'nibble', 'nibble phase skipped'
    wait(t, 'game.mode==="bite"')
    assert t.evaluate('document.getElementById("bite").style.display') == 'block', 'full-dip marker hidden'

    # ---------- W3 + W4 · Land, celebrate, interrupt ----------
    # Hook during the full dip: exactly one catch, then rapid taps cannot duplicate it.
    species = t.evaluate('game.fish().find(f=>f.engaged) || game.fish()[0]')['species']
    act(t, 6)  # first press hooks; the rest may skip or reset
    wait(t, '["caught","idle"].includes(game.mode)')
    settle(t, 600)
    rec = t.evaluate('game.record()')
    assert rec == {'27013300-' + species: 1}, rec
    # The journal shows the saved catch with its sticker; research and play stay separate.
    act(t) if t.evaluate('game.mode') == 'caught' else None  # Cast again
    assert t.evaluate('game.mode') == 'idle'
    t.click('#book', force=True)
    wait(t, 'document.querySelectorAll("#list figure").length>=1')
    fig = t.inner_text('#list')
    assert species in fig.lower() and '1' in fig, 'journal missing the catch'
    t.click('#closeLog', force=True)

    # Second hook: skip the arc twice and immediately reload — exactly one more catch,
    # and the angler returns to a safe walkable spot with no active cast.
    t.evaluate('game.teleport(8,10); game.face(8,30)')
    settle(t)
    t.evaluate('game.placeFish(0, %f, %f)' % (land['x'], land['z'] - 1.3))
    act(t)
    wait(t, 'game.mode==="soak"')
    wait(t, 'game.mode==="bite"')
    act(t)      # hook (catch is saved before the celebration starts)
    settle(t, 150)
    act(t, 2)   # skip twice
    t.reload()
    wait(t, 'window.game && game.mode==="idle"')
    pos = t.evaluate('game.pos()')
    assert t.evaluate('game.walkable(%f,%f)' % (pos['x'], pos['z'])), 'restored off the walkable surface'
    assert t.evaluate('game.landing()') is None, 'an active cast survived the reload'
    assert t.evaluate('game.record()') == {'27013300-' + species: 2}, t.evaluate('game.record()')

    # ---------- W4 · Stale windows and stranded saves ----------
    # A stale hook window expires without a catch.
    t.evaluate('game.teleport(8,10); game.face(8,30)')
    settle(t)
    t.evaluate('game.placeFish(0, %f, %f)' % (land['x'], land['z'] - 1.3))
    act(t)
    wait(t, 'game.mode==="bite"')
    wait(t, 'game.mode==="idle"')  # no input: the window lapses
    assert t.evaluate('game.record()') == {'27013300-' + species: 2}, 'expired window saved a catch'

    # A stranded offshore save restores to a safe walkable spot.
    t.evaluate("localStorage.setItem('northwoods-pos-v1', JSON.stringify({x:8,z:50,h:0}))")
    t.reload()
    wait(t, 'window.game && game.mode==="idle"')
    pos = t.evaluate('game.pos()')
    assert t.evaluate('game.walkable(%f,%f)' % (pos['x'], pos['z'])), 'resumed off the walkable surface'

    # Light button cycles Day/Dusk/Dawn without disturbing play.
    for label in ('Dusk', 'Dawn', 'Day'):
        t.click('#time', force=True, no_wait_after=True)
        assert t.inner_text('#time') == label
    assert t.evaluate('game.mode') == 'idle'

    # ---------- W3 · Reduced motion ----------
    c2 = b.new_context(reduced_motion='reduce', viewport={'width': 390, 'height': 844})
    r = c2.new_page()
    rerrors = []
    r.on('pageerror', lambda e: rerrors.append(str(e)))
    r.on('console', lambda m: rerrors.append('console: ' + m.text) if m.type == 'error' else None)
    r.goto(URL)
    wait(r, 'window.game && game.mode==="idle"')
    assert r.evaluate('game.reducedMotion') is True
    r.evaluate('game.teleport(8,10); game.face(8,30)')
    settle(r)
    r.evaluate('for(let i=0;i<4;i++) game.placeFish(i,25,25)')
    r.evaluate('game.placeFish(0, 8, 22)')
    act(r)
    wait(r, 'game.mode==="soak"')
    wait(r, 'game.mode==="bite"')
    act(r)  # hook: reduced motion skips the arc, still reveals the catch
    wait(r, 'game.mode==="caught"')
    assert r.evaluate('document.querySelectorAll("#prize .badge").length') >= 1, 'no still reveal'
    assert rerrors == [], rerrors
    c2.close()

    # ---------- Integration with the preserved build ----------
    g = b.new_page(viewport={'width': 390, 'height': 844})
    g.goto(Path('fishing-game/index.html').resolve().as_uri() + '?lake=11020300')
    g.wait_for_url('**/stationary.html?lake=11020300', timeout=8000)
    g.close()

    if os.getenv('CAPTURE'):
        t.screenshot(path=os.environ['CAPTURE'])
    assert errors == [], errors
    print('PASS: W1 walk/pier/collision/distinct inputs, W2 range/approach/nibble/full dip, '
          'W3 one-catch-per-hook/skip-reload/reduced motion, W4 stale window/stranded save/reload restore')
    b.close()
