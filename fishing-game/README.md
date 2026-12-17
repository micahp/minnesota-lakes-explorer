# Northwoods · Shore fishing

![Chromium gameplay](shore.png)

Open index.html directly in a browser or serve the repository root with `python -m http.server 8000` and visit /fishing-game/. [Portrait capture](portrait.png). The original WebGL dock lives in dock.html. Other lake IDs still route to that experience and require its generated catalog. Keep stickers/ beside index.html for original art. Missing images use temporary illustrated badges. See [player stories](STORIES.md) and [acceptance scenarios](shore.feature).

Tap a moving shadow or cast at the middle fish with the button. Wait past the small dips and tap when the bobber disappears. Early pulls and late taps lose the fish. Change waters or light to reroll the three encounters. The local journal counts discoveries separately by lake and species. The game writes no physical observations, tokens or wallet records. Switching lakes or light ends a cast.

## Product planning

Start with [real fishing spots, boats and FISH](LAKES.md), [player stories](STORIES.md) and [planned acceptance scenarios](lake-progression.feature). The current game has five waters. The ten-lake plan, mapped locations, boat progression and owner rewards are proposals.

## Design and evidence

The [Nintendo fishing guide](https://play.nintendo.com/news-tips/tips-tricks/fishing-new-horizons-tips-and-tricks/) describes shadow clues, positioning and waiting for a full bite. This original canvas version uses a fixed angler, Minnesota scenery, three moving targets, a 2.2 second response window and a lake-specific collection goal. No copied sprites. Scenery is illustrative. This is a 2D prototype, without free movement, seasons or audio.

Four destinations come from the original [Minnedemo selection](../docs/minnedemo-react-demo-context-summary-2024-09-02.md#L99). Mille Lacs is the fifth. Survey totals below sum positive TOTAL_CATCH by exact DOW in attached_assets/GLOBAL_CATCH_FILE.CSV, across years, gear and survey types. Counts include species outside the playable selection. Labels may include hybrids. Never sum across same-name waters.

| Lake | DOW | Years | Survey catch | Species labels |
|---|---|---|---:|---:|
| Minnetonka | 27013300 | 1997–2022 | 63,840 | 37 |
| Vermilion | 69037800 | 1981–2022 | 185,591 | 38 |
| Leech | 11020300 | 1986–2022 | 551,282 | 45 |
| Mille Lacs | 48000200 | 1986–2022 | 351,053 | 37 |

Superior (16000100) has no catch rows in that file. The [MN DNR 2024 summer creel report](https://files.dnr.state.mn.us/areas/fisheries/lakesuperior/summercreel2024.pdf) estimates 45,653 lean and 676 siscowet lake trout, 2,354 coho, 1,629 pink and 633 Chinook salmon. Only these four entries are used. This is separate angler evidence and does not change the NFT manifest.

[Gear selectivity](https://www.dnr.state.mn.us/areas/fisheries/waterville/lakesurveys.html) and uneven effort limit comparisons. For gameplay, intersect positive counts with a curated roster and weight each draw by count raised to 0.32. This compresses dominant catches while preserving ordering. Double weights for walleye, black crappie and lake trout at dawn and dusk. Those multipliers and the exponent are design choices. No current fishing probabilities are implied. Test against uniform draws by measuring first five casts, unique discoveries and repeat visits per lake before tuning further. Rerolling is free, so never award scarce assets based on local catches.

Run `python scripts/shore.py` from the root to regenerate inline counts. With Python Playwright and Chromium installed, run `python scripts/test-shore.py` from root for a five-lake catch and reload check.
