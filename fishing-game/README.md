# Northwoods — fishing prototype

A standalone, browser-playable low-poly fishing vertical slice for Minnesota Lakes on Chain. This folder is isolated from the existing Lake Explorer. It uses WebGL and procedural geometry in a single HTML file, with no dependencies, build step, or external artwork.

![Actual in-engine gameplay screenshot](screenshot.jpg)

## Run locally

From the repository root:

```sh
python3 -m http.server 8000
```

Open `http://localhost:8000/fishing-game/` in a WebGL-capable browser. Alternatively, open `fishing-game/index.html` directly.

## Play

1. Tap **Cast line** (or press Space).
2. Wait for a bite, then tap **Hook fish**.
3. Tap **Reel in** repeatedly to land the fish.
4. Open the **Field journal** to see catches. The journal persists in browser-local storage.

## Prototype scope

- Procedural 3D dock, character, trees, terrain, animated water, rod, fishing line and bobber.
- Cast, wait, bite, hook, reel and catch states; touch and keyboard controls.
- Local virtual catch journal with fish species and lengths.
- Tested in desktop Chromium through a full catch and reload; mobile device performance not yet verified.

The lake environment and fish encounter table are illustrative, **not actual DNR lake geometry or survey-derived probabilities**. No NFT, wallet, real-world catch verification, multiplayer or conservation-data integration is implemented. Virtual catches must remain separate from verified real-world records.

The next integration should reuse the Lake Explorer's lake identity and fish data loaded by `../js/data-loader.js`, with explicitly documented game-specific species availability, data provenance and missing-data behavior. This prototype does not alter the existing explorer or its production entry point.

## Data-backed mode (foundation branch)

Generate the candidate catalog: `python scripts/build-lake-catalog.py` from the repo root. Open the game with `?lake=<8-digit DOW>` via the vision screen. This restricts available species to positive historical catch records matched by exact DNR ID; the scene, encounter weighting and virtual lengths are still illustrative. Missing/unmatched catalogs block lake-specific play. The standalone game continues to work as the original demo, with a separate local journal per selected lake.
