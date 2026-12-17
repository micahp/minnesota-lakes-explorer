# Northwoods player stories

The first trip succeeds when a new player can choose a shore, find a fish by watching the water, land it, and find the same picture again after reopening the game. A miss should teach timing without spoiling the surprise. A return trip should offer a reason to explore a different spot.

## Current shoreline scope

- **J1 · First visit.** As a curious player, I want an empty album instead of a checklist so I can discover what lives here. Hide names, locked silhouettes, totals, counts from surveys, alt text and named hints until discovery. Fish / Explore can show survey records deliberately. Visiting those records never fills Play. The offline dataset remains inspectable in source.
- **J2 · My first catch.** As a player, I want a clear moment where the fish comes out of the water, its name appears and I earn its picture. Use the same species artwork for the reveal and album. First here and repeat are different outcomes. Let me linger, open the journal, or cast again. A miss never earns a sticker.
- **J3 · My return trip.** As a collector, I want one entry per species per lake, with repeat counts. Seeing a fish elsewhere should leave this lake a mystery. Keep existing local saves. Warn if saving fails. Never write a virtual catch to a real report, wallet or reward balance.
- **J4 · Interruptions.** As a mobile player, I want to read the journal without losing a bite. Pause the encounter while it is open. A change of lake or light cancels an unfinished cast. Keep the chosen species stable during a cast.

The five launch waters use the new album. The legacy dock is separate. Existing demo illustrations in react-demo/public/fish-catch-pics are reused byte-for-byte for walleye and crappie (mapped provisionally to black crappie). The spotted pink-striped trout illustration needs identification before use. Other entries use temporary rendered badges. Approve species identification, transparent sticker art and distribution rights before calling this a final art set. Never show an unrelated species as a fallback.

## Current playable milestone · 3D shore

- **W1 · Explore on foot.** As a new player, I can steer a rounded 3D angler by dragging or using keys, stop on release, and follow the beach onto a dock. The camera keeps the angler and likely casting area in view. Shore, props and water constrain walking. Movement and casting have distinct inputs. Start within one cast of a visible target.
- **W2 · Read the water.** As an angler, I use drifting shadows, ripples and direction to aim. Wind moves branches and water independently from bites. A nearby fish turns and swims toward the landing point. Distant casts stay empty and can be retrieved. Nibbles leave the float visible. A full dip has visual and optional sound or haptic cues. Muted play remains viable.
- **W3 · Land and celebrate.** As a collector, I want the line to tighten, the rod to bend, and a distinct species model to leave the water, follow the line, and settle in the angler's hands. A first discovery gets a new-sticker flourish. A repeat gets a shorter count update. Skipping animation, backgrounding and rapid taps must never duplicate the catch. Reduced motion uses a still reveal.
- **W4 · Return to play.** As a returning player, I want the same place and progress after an interruption. Save a landed catch before celebrating. Restore a safe position after a reload. A stale hook window never resolves itself into a catch.

## Acceptance and decisions

See shore.feature. Scenarios are product requirements. The Python browser smoke test covers a subset of J1–J4. The 3D browser suite covers W1–W4 on Minnetonka, including geometry, collisions, hidden species and navigation. Physical device testing remains outstanding. Keep the stationary build for comparison and expand the walkable environments only after usability testing.

For the first moderated test, ask five new players to land one fish and show it in their journal without coaching. Target four successes within two minutes, zero names leaked before landing and zero duplicate saves. Compare with the current stationary build. Record misses due to aiming versus timing, mistaken taps while walking, and whether a player chooses another cast. On a target iPhone check portrait and landscape, silent mode, reduced motion, background/resume, and a sustained 30 fps during a five-minute walk and cast. These are proposed targets, not measured results. If walking interferes with catching, keep a stationary cast option and revise movement before adding scenery.

## Real places and lake participation · planned

See [lake research and design decisions](LAKES.md) and [Gherkin scenarios](lake-progression.feature). These extend W1–W4.

- **GEO-01** As a local angler, I want to recognize the actual pier, shoreline and boat launch from their relative positions so I can revisit a familiar place.
- **GEO-02** As a remote visitor, I want to learn a location's name and explore its landmarks without seeing the fish roster.
- **BOAT-01** As a shore angler, I want to earn my first canoe through play and launch it without a wallet.
- **BOAT-02** As a returning player, I want to cross water to a new habitat, fish there and return to a familiar landing without losing my journal.
- **ECO-01** As a lake NFT holder, I want to see eligible activity, pending and credited rewards, and why an event was excluded.
- **ECO-02** As a real angler, I want credit for useful observations and control over the privacy of my fishing spot.
- **ECO-03** As a collector, I want separate trends for verified community observations and virtual visits so I can understand both.
- **DATA-01** As a player, I want reviewed observations to inform later encounters without changing my past discoveries or revealing new species.
