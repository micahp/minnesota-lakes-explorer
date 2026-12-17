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

def vis(t, timeout=6000):
    t.wait_for_function('game.anglerVisible()', timeout=timeout, polling=100)

def walk(t, key, ms):
    t.keyboard.down(key)
    t.wait_for_timeout(ms)
    t.keyboard.up(key)

def dist(a, b):
    return ((a['x'] - b['x']) ** 2 + (a['z'] - b['z']) ** 2) ** .5

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.getenv('CHROME_BIN'), args=['--use-gl=angle', '--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    t = b.new_page(viewport={'width': 390, 'height': 844})
    errors = []
    t.on('pageerror', lambda e: errors.append(str(e)))
    t.on('console', lambda m: errors.append('console: ' + m.text) if m.type == 'error' else None)
    t.goto(URL)
    wait(t, 'window.game && game.mode==="idle"')
    wait(t, 'game.anglerVisible()')  # first rendered frame
    # Rig invariant across the full walk cycle, every fishing state and species.
    # Both bones must retain their lengths; endpoints (hands/boots) are shared.
    rig_error = t.evaluate("""() => {
        let error=0;
        for(const {body} of Object.values(kinds))
            for(const state of ['idle','cast','soak','nibble','bite','catching','caught'])
                for(let i=0;i<96;i++){
                    const p=anglerPose(state,i/13,true,i/96,body);
                    for(const a of p.arms)error=Math.max(error,
                        Math.abs(Math.hypot(...sub(a.shoulder,a.elbow))-.255),
                        Math.abs(Math.hypot(...sub(a.elbow,a.hand))-.25));
                    for(const l of p.legs)error=Math.max(error,
                        Math.abs(Math.hypot(...sub(l.hip,l.knee))-.285),
                        Math.abs(Math.hypot(...sub(l.knee,l.foot))-.28));
                }
        return error;
    }""")
    assert rig_error < 1e-6, f'limb segment length drifted: {rig_error}'
    assert t.evaluate('game.terrainVertices()') == 40*22*6
    assert t.evaluate('game.speciesPool().length') == 11
    assert t.evaluate('game.speciesPool().every(n=>Object.hasOwn(kinds,n))')
    assert t.evaluate('new Set(Array.from({length:2000},()=>rollSpecies())).size') == 11
    assert not t.evaluate('game.walkable(11.3,-3)'), 'boathouse collision missing'
    assert not t.evaluate('game.walkable(8,12.9)'), 'bench collision missing'
    assert not t.evaluate('game.walkable(-3,shoreZ(-3)-3.5)'), 'boulder collision missing'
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
    vis(t), 'camera lost the angler while walking'
    assert t.evaluate('game.mode') == 'idle', 'walking triggered a cast'

    # Blocked at the shoreline: never clips into the water.
    t.evaluate('game.teleport(0,-2); game.face(0,10)')
    settle(t)
    walk(t, 'ArrowUp', 2500)
    e = t.evaluate('game.pos()')
    assert t.evaluate('game.walkable(%f,%f)' % (e['x'], e['z'])), 'walked into the water'
    assert e['z'] <= t.evaluate('game.shores(%f)' % e['x']) - .35 + .02, 'crossed the shoreline'
    vis(t)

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
    vis(t)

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
    # Fish0 is the only shadow in range, so the engaged fish is deterministic.
    t.evaluate('for(let i=1;i<4;i++) game.placeFish(i,25,25)')
    t.evaluate('game.placeFish(0, %f, %f)' % (land['x'], land['z'] - 1.3))
    act(t)
    wait(t, 'game.mode==="soak"')
    wait(t, 'game.mode==="nibble"')
    settle(t, 300)
    assert t.evaluate('game.mode') == 'nibble', 'nibble phase skipped'
    wait(t, 'game.mode==="bite"')
    assert t.evaluate('document.getElementById("bite").style.display') == 'block', 'full-dip marker hidden'
    species = t.evaluate('game.fish()[0].species')  # fish0 was engaged

    # ---------- W3 + W4 · Land, celebrate, interrupt ----------
    def set_bite(t):
        # Ensure fish0 is the engaged shadow; everyone else is far away.
        t.evaluate('for(let i=1;i<4;i++) game.placeFish(i,25,25)')
        act(t)  # cast from wherever we are
        wait(t, 'game.mode==="soak"')
        land = t.evaluate('game.landing()')
        t.evaluate('game.placeFish(0, %f, %f)' % (land['x'], land['z'] - 1.3))
        act(t)  # reel in
        act(t)  # cast again with fish0 in range
        wait(t, 'game.mode==="soak"')
        wait(t, 'game.mode==="bite"')
        return land

    def to_idle(t):
        if t.evaluate('game.mode') != 'idle':
            act(t)
            wait(t, 'game.mode==="idle"')

    # Hook during the full dip; skip the arc twice and immediately reload: exactly one
    # catch saved, the angler restored to a safe walkable spot with no active cast.
    act(t)              # hook — saved before the celebration
    settle(t, 150)
    act(t, 2)           # skip twice -> caught, then reset
    wait(t, 'game.mode==="idle"')
    assert t.evaluate('game.record()') == {'27013300-' + species: 1}
    t.reload()
    wait(t, 'window.game && game.mode==="idle"')
    pos = t.evaluate('game.pos()')
    assert t.evaluate('game.walkable(%f,%f)' % (pos['x'], pos['z'])), 'restored off the walkable surface'
    assert t.evaluate('game.landing()') is None, 'an active cast survived the reload'
    assert t.evaluate('game.record()') == {'27013300-' + species: 1}, 'reload changed the record'
    # The journal shows the saved catch with its sticker; research and play stay separate.
    t.click('#book', force=True)
    wait(t, 'document.querySelectorAll("#list figure").length>=1')
    fig = t.inner_text('#list')
    assert species in fig.lower() and '1' in fig, 'journal missing the catch'
    t.click('#closeLog', force=True)

    # Dedup: rapid taps during hook/skip/reset/cast must not add a second catch.
    land = set_bite(t)
    act(t, 8)           # hook + skips + resets + stray casts
    wait(t, '["caught","idle","soak"].includes(game.mode)')
    rec = t.evaluate('game.record()')
    assert sum(rec.values()) == 2 and len(rec) <= 2, rec

    # ---------- W4 · Stale windows and stranded saves ----------
    # A stale hook window expires without a catch.
    to_idle(t)
    rec_before = t.evaluate('game.record()')
    set_bite(t)
    wait(t, 'game.mode==="idle"')  # no input: the window lapses
    assert t.evaluate('game.record()') == rec_before, 'expired window saved a catch'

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
    b2 = p.chromium.launch(executable_path=os.getenv('CHROME_BIN'), args=['--use-gl=angle', '--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    c2 = b2.new_context(reduced_motion='reduce', viewport={'width': 390, 'height': 844})
    r = c2.new_page()
    rerrors = []
    r.on('pageerror', lambda e: rerrors.append(str(e)))
    r.on('console', lambda m: rerrors.append('console: ' + m.text) if m.type == 'error' else None)
    r.goto(URL)
    wait(r, 'window.game && game.mode==="idle"')
    assert r.evaluate('game.reducedMotion') is True
    r.evaluate('game.teleport(8,10); game.face(8,30)')
    settle(r)
    act(r)  # first cast
    wait(r, 'game.mode==="soak"')
    land = r.evaluate('game.landing()')
    r.evaluate('game.placeFish(0, %f, %f)' % (land['x'], land['z'] - 1.3))
    act(r)  # reel in
    act(r)  # cast again
    wait(r, 'game.mode==="soak"')
    wait(r, 'game.mode==="bite"')
    act(r)  # hook: reduced motion skips the arc, still reveals the catch
    wait(r, 'game.mode==="caught"')
    assert r.evaluate('document.querySelectorAll("#prize .badge").length') >= 1, 'no still reveal'
    assert r.evaluate('game.heldSpecies()') is not None, 'no held catch model'
    assert rerrors == [], rerrors
    c2.close()
    b2.close()

    # Fresh-player end-to-end catch without teleporting or placing fish.
    fresh = b.new_context(reduced_motion='reduce', viewport={'width':390,'height':844})
    newbie = fresh.new_page()
    newbie.goto(URL)
    wait(newbie, 'window.game && game.mode==="idle"')
    act(newbie)
    wait(newbie, 'game.mode==="bite"')
    act(newbie)
    wait(newbie, 'game.mode==="caught"')
    assert newbie.evaluate('Object.values(game.record()).reduce((a,b)=>a+b,0)') == 1
    assert newbie.evaluate('game.heldSpecies()') is not None
    newbie.click('#book')
    assert newbie.locator('#list figure').count() == 1
    fresh.close()

    # ---------- Integration with the preserved build ----------
    b3 = p.chromium.launch(executable_path=os.getenv('CHROME_BIN'))
    g = b3.new_page(viewport={'width': 390, 'height': 844})
    g.goto(Path('fishing-game/index.html').resolve().as_uri() + '?lake=11020300', wait_until='domcontentloaded')
    g.wait_for_url('**/stationary.html?lake=11020300', timeout=10000)
    g.select_option('#lake','27013300')
    g.click('#walkable')
    g.wait_for_url('**/index.html?lake=27013300')
    g.select_option('#place','69037800')
    g.wait_for_url('**/stationary.html?lake=69037800')
    assert g.locator('#lake').input_value() == '69037800'
    g.close()
    b3.close()

    if os.getenv('CAPTURE'):
        t.screenshot(path=os.environ['CAPTURE'], timeout=90000, animations='disabled')
    assert errors == [], errors
    print('PASS: W1 walk/pier/collision/distinct inputs, W2 range/approach/nibble/full dip, '
          'W3 one-catch-per-hook/skip-reload/reduced motion, W4 stale window/stranded save/reload restore')
    b.close()
