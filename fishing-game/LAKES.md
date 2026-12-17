# Northwoods · Minnesota locations, boat progression and lake rewards

Planning snapshot · December 17, 2026. The goal is geographic realism with the simple, rounded visuals of the [3D preview](https://northwoods-mn-fishing.sunnypath128.chatgpt.site/bay/). That separate preview uses a fictional shore. The five-water game in this branch has no boat unlocks, production catch verification or FISH transfers.

## Build one recognizable place first

Start at [Lake Minnetonka Regional Park](https://www.threeriversparks.org/location/lake-minnetonka-regional-park). The public fishing pier, shore fishing, launch and boathouse provide a natural first trip. Walk from shore to the pier, discover a fish, earn a canoe through play, launch and return. Try [Narrows Channel](https://oronomn.gov/DocumentCenter/View/348/List-of-Access-Points-PDF) as a second location sharing the same lake ID and journal.

Before calling the scene geographically accurate, record a dated reference map, permitted imagery and shoreline geometry. Match the shoreline bend, relative pier and launch positions and sightlines. Compare an overhead render against the map. Ask five familiar visitors to identify the location without its label. Proposed test target is four correct identifications. Check touch movement, shore collision, boarding and save recovery on a phone before copying the design to other lakes. Leave unsourced depth, habitat and encounter assumptions labeled as game design. A lake survey cannot identify a productive cast at one particular dock.

## Ten-water shortlist

Keep the original four Minnedemo lakes plus Mille Lacs. Add five for distinct play opportunities. This is a game shortlist, not a statewide fishing ranking. Locations are references for design, subject to current access checks.

| Water | DOW | Survey years | Raw labels | Walleye | First scene or reason |
|---|---|---|---:|---:|---|
| Minnetonka | 27013300 | 1997–2022 | 37 | 1,185 | Regional Park introduction |
| Superior | 16000100 | separate | — | — | [Two Harbors at Lighthouse Point](https://www.dnr.state.mn.us/fishing/trout/northshore.html), breakwater and salmonids |
| Vermilion | 69037800 | 1981–2022 | 38 | 18,067 | [Vermilion–Soudan](https://files.dnr.state.mn.us/maps/state_parks/spk00285.pdf), wooded islands |
| Leech | 11020300 | 1986–2022 | 45 | 25,766 | Shingobee Island pier near Walker |
| Mille Lacs | 48000200 | 1986–2022 | 37 | 43,481 | Father Hennepin State Park piers |
| Lake of the Woods | 39000200 | 1982–2022 | 56 | 39,970 | [Zippel Bay](https://www.dnr.state.mn.us/state-parks/virtual-tours/zippel-bay/dialup.html), marina and winter expansion |
| Rainy | 69069400 | 1986–2023 | 43 | 18,099 | [Black Bay](https://www.nps.gov/voya/planyourvisit/visitorcenters.htm), island navigation |
| Pepin | 25000100 | 1981–2023 | 84 | 13,802 | Mississippi River environment, high diversity. Specific landing TBD |
| Bde Maka Ska | 27003100 | 1972–2020 | 24 | 172 | [Urban fishing pier](https://www.dnr.state.mn.us/fishing/downtown/bde-maka-ska.html), Minneapolis skyline |
| Winnibigoshish | 11014700 | 1999–2023 | 45 | 13,675 | 405,555 recorded yellow perch. Specific landing TBD |

[Leech and Mille Lacs pier references](https://files.dnr.state.mn.us/maps/water_access/fishingpier_map.pdf). Consider Upper Red for a later winter release only after representing the [reservation boundary and access](https://www.dnr.state.mn.us/regulations/fishing/redlake.html) correctly.

### How to read the data

From [GLOBAL_CATCH_FILE.CSV](../attached_assets/GLOBAL_CATCH_FILE.CSV), blob f8fc719cc6c2278cdd2903a230a053b47dbdd41f. Strip spreadsheet quoting from ID, zero-pad to eight digits and match DOW exactly. Keep positive TOTAL_CATCH, count distinct SPECIES_CODE strings, and sum TOTAL_CATCH where the code is walleye. Raw labels include hybrids and unidentified entries. Pepin's 84 include “unknown fish one”, excluded from the 83-label candidate record. Gear and sampling effort differ across years and lakes. [DNR survey methodology](https://www.dnr.state.mn.us/lakefind/surveys.html). Keep these research numbers outside the discovery UI.

Superior has no matching rows here. Its four playable entries come from [2024 DNR summer creel estimates](https://files.dnr.state.mn.us/areas/fisheries/lakesuperior/summercreel2024.pdf). The current [candidate pipeline](../scripts/build-lake-catalog.py) excludes it. Key the lake registry by DOW with separate location IDs, evidence sources, playable status and optional NFT binding (chain, contract, token). A playable lake can have no token. Resolve Superior's eligibility before freezing the immutable mint dataset.

## Boat progression hypothesis

Test shore → canoe first. Proposed levels are 1 shore rod, 3 tackle, 5 canoe, 10 rowboat, 15 motorboat, 20 depth finder, 25 ice fishing and 30 boat customization. Earn access through gameplay independent of NFT ownership. Make the first canoe reachable from shore. Give it one sheltered route to a distinct fishing area. Boarding changes movement, cast origin and reachable habitat. Disembark at a marked landing. Preserve an accessible return action and a shore-only route. A depth finder shows terrain without naming unseen fish.

Measure whether players revisit the same lake and reach a second fishing area versus the shore-only build. Watch for stranded saves and frustrated first trips before extending the ladder.

## Real fishing, virtual fishing and lake NFT holders

The earlier Proof of Fish pitch tied real catches to community data and angler FISH. The February 2026 discussion also described possible holder airdrops. The intended relationship is that eligible fishing activity on a lake can reward both the angler and that lake's NFT holder. Ownership conveys no property or access rights. The original deck and a definitive split were not recovered.

- **Fish** stores consented evidence privately, verifies identity of the lake and species, checks duplicates and records review status. Publish only consented lake-level observations. Preserve source and corrections separately from DNR surveys. Reviewed evidence can inform a versioned game roster without granting a discovery.
- **Play** saves virtual discoveries separately. Local saves and client telemetry are editable. They cannot authorize payouts or count as fisheries evidence. Evaluate independently validated milestones and tournaments in a simulation first.
- **Collection** shows unique anglers, verified physical catches, virtual sessions, species discovered, community observations, pending and credited reward totals separately. Suppress precise locations and sensitive small groups. Simulated values must be labeled. No actual wallet movement in the prototype.

### Simulation inputs only

| Eligible event | Angler FISH | Holder FISH |
|---|---:|---:|
| Verified physical catch | 100 | 10 |
| Independently confirmed first documented species | 500 | 50 |
| Validated virtual milestone | 10 | 1 |
| Tournament completion | 50 | 5 |

These illustrative amounts are unapproved. The [historical demo](../react-demo/src/App.jsx#L109) simulated eight FISH per inch. The [ERC-721](../contracts/src/ProofOfFish.sol#L132) mints a lake snapshot and has no distribution function. No entitlement, issuance or funding is implied.

For simulation, use one event ID and one reward per role. Treat a first-species award as replacing the base award. Snapshot ownership at a recorded finalized block when the event is accepted. Keep a missing holder share unissued. Hold self-dealing and disputed claims for review. Apply emission limits and record corrections as linked adjustments. Test replay, transfer timing, duplicate photos, bots and coordinated farming. Decide funding, caps, ownership timing, eligibility, appeals and transferability before implementing payouts.

Review [Apple guidelines 3.1.1 and 3.1.5(v)](https://developer.apple.com/app-store/review/guidelines/) before distribution. NFT ownership cannot unlock iOS app functionality and cryptocurrency task rewards raise separate restrictions. Keep boat progression wallet-free and evaluate token proposals independently of the playable build.
