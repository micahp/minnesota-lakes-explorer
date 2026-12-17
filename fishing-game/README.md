# Northwoods · Shore fishing

![Chromium gameplay](shore.png)

Open index.html directly in a browser or serve the repository root with `python -m http.server 8000` and visit /fishing-game/. Minnetonka opens as a walkable WebGL shore. Select the other four launch lakes for the preserved stationary canvas experience; its 3D shore button returns to Minnetonka. Unknown lake IDs route to the legacy dock. Keep stickers/ alongside both entry points.

Walk with drag or arrow keys, face a visible shadow, cast, wait through nibbles and hook at full submersion. Retrieve an empty line or switch light to cancel a cast. Walking is disabled until the line or celebration is cleared. The lake-specific journal shows only discovered species and shares the same save between both builds. All 11 Minnetonka species in the curated survey-backed pool can be rolled in 3D, and landed shadows respawn with a new draw. Two existing fish stickers are reused; the remaining illustrations and 3D models are provisional. No virtual catch writes real observations, tokens or wallet records.

## Product planning

Start with [real fishing spots, boats and FISH](LAKES.md), [player stories](STORIES.md) and [planned acceptance scenarios](lake-progression.feature). The current game has five waters. The ten-lake plan, mapped locations, boat progression and owner rewards are proposals.

## Design and evidence

The [Nintendo fishing guide](https://play.nintendo.com/news-tips/tips-tricks/fishing-new-horizons-tips-and-tricks/) describes shadow clues, positioning and waiting for a full bite. The stationary version uses three moving targets; Minnetonka uses four swimming shadows, walking, a pier and props with collision. Both use a 2.2 second response window and a lake-specific collection. Scenery is illustrative rather than map-verified; no boats, seasons or audio yet.

Four destinations come from the original [Minnedemo selection](../docs/minnedemo-react-demo-context-summary-2024-09-02.md#L99). Mille Lacs is the fifth. Survey totals below sum positive TOTAL_CATCH by exact DOW in attached_assets/GLOBAL_CATCH_FILE.CSV, across years, gear and survey types. Counts include species outside the playable selection. Labels may include hybrids. Never sum across same-name waters.

| Lake | DOW | Years | Survey catch | Species labels |
|---|---|---|---:|---:|
| Minnetonka | 27013300 | 1997–2022 | 63,840 | 37 |
| Vermilion | 69037800 | 1981–2022 | 185,591 | 38 |
| Leech | 11020300 | 1986–2022 | 551,282 | 45 |
| Mille Lacs | 48000200 | 1986–2022 | 351,053 | 37 |

Superior (16000100) has no catch rows in that file. The [MN DNR 2024 summer creel report](https://files.dnr.state.mn.us/areas/fisheries/lakesuperior/summercreel2024.pdf) estimates 45,653 lean and 676 siscowet lake trout, 2,354 coho, 1,629 pink and 633 Chinook salmon. Only these four entries are used. This is separate angler evidence and does not change the NFT manifest.

[Gear selectivity](https://www.dnr.state.mn.us/areas/fisheries/waterville/lakesurveys.html) and uneven effort limit comparisons. For gameplay, intersect positive counts with a curated roster and weight each draw by count raised to 0.32. This compresses dominant catches while preserving ordering. Double weights for walleye, black crappie and lake trout at dawn and dusk. Those multipliers and the exponent are design choices. No current fishing probabilities are implied. Test against uniform draws by measuring first five casts, unique discoveries and repeat visits per lake before tuning further. Rerolling is free, so never award scarce assets based on local catches.

Run `python scripts/shore.py` from the root to regenerate inline counts. With Python Playwright and Chromium installed, run `python scripts/test-shore.py` from root for a five-lake catch and reload check. Run `python scripts/test-shore3d.py` for the walkable shore acceptance suite. Both support `CHROME_BIN` to select an installed Chromium. Headless tests do not establish iPhone performance or visual fidelity.

## Record a 3D gameplay demonstration

Install Python Playwright, its Chromium browser, and FFmpeg, then run from the repository root:

```sh
python -m pip install playwright
python -m playwright install chromium
python scripts/render-shore3d.py --output northwoods-walk-and-catch.mp4
```

The recorder uses a fresh browser save, real drag inputs and the cast/hook button. It captures actual compositor frames from the running game: walk, aim, cast, wait for the bite, hook, celebrate and open the journal. It checks that the angler moved and exactly one catch was saved before encoding the H.264 MP4. There are no teleports, forced fish or fabricated catch events. The random seed (default 42) controls encounters, but browser timing can vary. A failed playthrough exits without replacing the output.

Use `--width 720 --height 1280` for a larger portrait, `--width 960 --height 540` for landscape, or `--lowres` on slower machines. `--fps` sets presentation frame rate (not guaranteed renderer throughput); `--seed` changes encounter randomness. Set `CHROME_BIN` or use `--chrome` to select an installed Chromium.

### Angler rig

The original primitive character has been replaced by a stylized local-space
character with two-bone knees and elbows, overlapping hip and shoulder roots,
continuous tapered fabric meshes, supported boots, and separate hands. The rod
uses the right-hand joint, the catch display uses both hand targets, and the
follow camera tracks a smoothed heading so a turn does not lose the character.
The 3D acceptance script checks fixed bone lengths over all fishing poses and
all curated Minnetonka fish sizes. This is a procedural prototype; it is not a
final artist-authored skinned character, and device performance and foot sliding
still need visual testing.
