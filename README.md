# Climb Kitty Climb

Native color-only Game Boy Color climber. Current revision: **V26, with Solo, Link Co-op, and Link Versus in one ROM**. Open `project.gbsproj` in GB Studio 4.3.2 (engine ABI 4.3.0-e1). The native scene type remains Platformer.

## Current layout

- Left: **112×144px** gameplay area (14 columns of 8px tiles), 30% narrower than the original field.
- Right: fixed **48×144px** HUD, rendered in the hardware window independently of camera scrolling.
- Score is the highest height reached, measured in meters (4 pixels per meter). Best height remains on title/game-over screens. There is no duplicate height score.
- HUD: score/meters, up to five hearts, boxed bonus icon, item name, short altitude-area name, and active-effect/curse/pause label. BEST, LIVES, HOLD, and B USE labels are removed from gameplay. The rocket has a slim five-pixel fuselage.
- The tall temporary building hazards have been removed completely from runtime and artwork. Difficulty now comes from maneuvering in the narrower field.

## Controls

D-pad: run. A: jump; hold higher, release lower. B: use the held bonus. Start: start/pause/resume/retry. Browser: arrows, Z, X, Enter.

B with an empty slot is an emergency escape boost, with a 900-tick cooldown. Hits give a blinking 120-tick recovery window and a small hop; overlapping furniture walls/ceilings can be passed during recovery, so the kitten can escape. Three starting hearts, maximum five.

## Inventory

Only one useful item is held. New useful pickups replace it. Its original 16×16 icon remains in the sidebar box until used, replaced, or the run resets.

| Item | Icon | Effect |
| --- | --- | --- |
| Hard hat | Yellow helmet | Absorbs one hit; expires after 480 ticks |
| Milk | Milk bottle | Adds one heart, maximum five |
| Rocket | Rocket | Boosted jump and 180-tick protection |
| Zoom | Speed boot | Faster running for 480 ticks |
| Float | Feather | Slower descent for 480 ticks |

Black curse balloons immediately reverse left/right for 480 ticks. They do not occupy or replace inventory; CURSE appears in the effect row. Curse and useful-effect timers are independent. Game ticks are simulation updates; physical duration varies if the game misses frames.

Separate editable bonus previews are in `art/bonus_icons/`. `inventory-panels.png` renders all five held states through the actual C HUD into a host-side tile fixture; it is not an emulator screenshot.

## World and limits

Two pooled falling actors: cartons, sofas, fridges, pianos, cars, vending machines, potted plants, milk crates. Each warns, falls, and becomes solid background tiles. Spawn selection and collisions are confined to 14 columns. Pushing is not implemented. Objects have bottom-aligned tile profiles: low packages/crates, a tall fridge, stepped sofa/car/piano, and a taller plant. Footing and falling-hit tests follow these profiles.

Altitude regions change every 100m: roof, city, mountains, sky, Earth orbit, Moon, station, space. A heart is granted only every 300m, up to five; milestones do not grant protection. Background shapes are decorative. The gray striped kitten and white muzzle keep the same palette across regions.

The pile uses a 64-row SRAM tile ring with row tags; the background uses a 32-row circular map. Camera updates stream only newly exposed rows; landed pieces dirty changed rows. The sidebar draws its frame once and updates individual fields only when their values change. BG tile loading is split at signed tile ID 128 so the HUD icons do not overwrite the tilemap. Runtime sprites use 126 tiles; BG uses 171, with non-overlapping VRAM allocation.

SRAM bank 1 `A000–A77F` is scratch terrain/cache. Bank 0 `BFF0–BFF4` stores best height with signature/checksum, written on a new-best game over. Do not add ordinary GB Studio save events over these areas without migration. Height storage is 16-bit.

## Link Co-op and Versus

Use the same `build/ClimbKittyClimb-v26.gbc` on both cartridges. Connect the
Link Cable with both Chromatics off. Power them on, press **Select** on
both title screens, then choose **A** to host on one unit and **B** to
join on the other. The host is gray and the guest is orange. The host uses **Left/Right** in the lobby to choose Co-op or Versus before pressing **A**. The guest can press **B** from either lobby selection.

Both screens show one team pool of **five hearts**. A furniture hit on
either kitten spends a team heart, and losing the fifth heart ends the
run. The camera eases upward as either kitten lands higher and begins
scrolling early when a kitten nears the top edge. Ordinary jumps
leave the view steady. Falling below the view
automatically starts an unlimited rescue bubble, and **Select** starts
one manually. A bubbled kitten floats toward their partner, then drops
onto a visible platform with brief hit protection. Both kittens
bubbling at once ends the run. Results show the ending cause, the team’s
highest altitude, and how many shared hearts Gray and Orange each lost
to furniture hits.

In Versus, each kitten starts with three hearts and one rescue charge.
Select uses a charge manually, and an offscreen fall uses it automatically.
A rescue balloon refills an empty charge. The last kitten standing wins.
Results show the winner, the losing kitten’s cause of elimination, and
the highest altitude reached by either kitten. If both are eliminated
on the same update, the result is a draw.

During link play, **Start** on either unit pauses or resumes both
screens. While paused, **Select** returns both players to the lobby.
From the results or link-loss screen, press **Select**. Return both units to the lobby before
starting a new match. **Start** in the lobby launches solo play.

## Build and edit

- Latest: `build/ClimbKittyClimb-v26.gbc`. The unversioned `build/ClimbKittyClimb.gbc` and legacy `build/ClimbKittenClimb.gbc` point to the same build.
- Version history: V24 was the last standalone solo release. The V25 title first shipped in Co-op v4. The Co-op and Link suffixes tracked multiplayer development through Link v6. V26 continues the main game version sequence and includes all three modes.
- V26 browser export: `build/web-v26/`; serve via the Chromatic plugin.
- Runtime: `plugins/kitten/engine/src/states/platform.c`.
- Native sprites: `assets/sprites/` PNGs and `.gbsres` metadata.
- Pixel recipes and generated runtime tiles: `tools/make_art.py` (Pillow required). Update the recipes and regenerate when editing runtime art. Editor sprite/event edits alone do not replace specialized mechanics.
- Small version-bound `actors_render` and `scroll_update` patches route this single Platformer scene through the custom renderer. Review them before engine upgrades or adding other scene types. No engine ejection.

## Verification

`python3 tools/check_grounded_movement.py` checks the real C movement function against roof, platform, side-wall, A-release, and recovery fixtures. `python3 tools/check_gameplay.py` checks damage, inventory effects, stable palette, narrow-field spawn/clamp bounds, HUD icon switching and empty-slot clearing. Add `--render-hud` using a Python with Pillow to produce the icon-panel sheet.

The actual project builds through the official GB Studio CLI with a valid GBC-only header. Browser visual checks cover the new layout, scrolling HUD, character movement and falling furniture. Physical performance, item readability and narrower-field balance still need a Chromatic playtest. The v10 update has not been flashed. Prior evidence and history are retained in `PLAYTEST.md` and `artifacts/playtests/`.

## HUD typography

The sidebar uses a 3x5 label font, 5x7 bonus names, and 7x12 score digits. Score drops leading zeroes and is centered for one through five digits. Hearts center as a group for the current life count; the 32px bonus frame and 16px image share the same center. SCORE/METERS, hearts, icon/name, and bottom status/area have separate vertical groups.

The HUD raster uses CGB VRAM bank 1, tile IDs 0-107. SRAM bank 1 A800-AEBF is its 1728-byte tile buffer and AF00-AF6B stores dirty-tile flags. A score-only update uploads at most twelve changed tiles. AF80-AF9F holds world-row dirty flags. Original world BG/sprite allocation is unchanged.

## Feedback polish

Furniture collisions lock immediately on landing. Only the drawn top half compresses by 1px for four simulation ticks, then returns to its normal art; two dust puffs expand/fade across 18 ticks. A two-entry feedback pool keeps particle work bounded and respects the renderer's existing scanline cap.

Damage has a dedicated short noise/sweep sound, an 8-tick hit pose, a floating cracked-heart effect for 36 ticks when a heart is lost, and the existing 120-tick blinking escape window. Landing sounds defer to important cues. The hard hat flashes during its final 90 ticks, absorbs only one hit, and retains its original expiry. Rocket/rescue invulnerability no longer forces a long injured pose.

Active curse, hard-hat, and Zoom/Float icons appear below the held inventory. Each gets a 12px shrinking bar directly beneath it, centered as a group. Simultaneous effects have independent bars; the held item remains separate. Bar redraws are quantized to twelve steps per duration rather than refreshing the whole HUD every tick.

Every 100m, a brief gold height banner appears above the playfield, the HUD echoes the milestone for 96 ticks, and a three-note rising cue plays. The height-based background changes remain. Milestones grant a heart only every 300m, up to five, and preserve existing hat duration without adding protection. Milestones continue in deep space even after the last background transition.

Generated large graphics now live in `plugins/kitten/engine/src/core/kitten_art.c`, loaded through a banked helper. Compact font/icon lookup data stays with the gameplay code. This keeps individual code/data banks within the 16KiB limit. Backgrounds use 171 tiles and sprites 126 tiles in bank 0; milestone text uses at most fourteen sprite tiles in VRAM bank 1, separate from the HUD at $9000.

`art/bonus_icons/active-effects.png` is an actual-C HUD fixture showing full hat, half-duration Zoom, short curse, overlapping effects, and a 100m milestone. It is a host-rendered view, not an emulator capture. Physical audio quality, animation timing, and performance need another Chromatic acceptance pass.

## v7 performance fix

The intermittent jumping slowdown reported on v6 is addressed by reducing rendering work, without changing movement or jump physics. Score digits use generated 7x12 row masks instead of scaling the font and writing individual pixels during every height change. Exact-pixel regression checks compare zero and all five score widths to the original renderer. Furniture landing scans only its two affected rows (28 cells), and settle restoration scans one row (14 cells), replacing two 266-cell scans. Camera scrolling still streams a single row. Sprite-limit accounting uses 18 conservative eight-line bands rather than 144 scanline counters; cosmetic sprites can be omitted conservatively to maintain the hardware limit. Effect-bar change checks run every eight updates; activation/expiry still dirty the HUD immediately.

The official native v7 build and actual-C movement/gameplay regressions pass. Rendering-work assertions cover landing, settling, idle camera, and single-row scrolling. These quantify work reduction, not cartridge frame timing. Browser export compiled but preview installation returned `Browser recording close acknowledgement is UNKNOWN`; its old preview/recording ownership was preserved, with no retries or forced closure. The existing headless recording lease is also unresolved, so new emulator gameplay and physical frame timing remain unverified. Test v7 on the Chromatic, especially diagonal jumps with A released while furniture lands.

## v8 difficulty and object profiles

Placement is 75% random and 25% biased toward existing towers using four bounded candidate checks. It no longer searches eight candidates for the lowest landing. Object profiles, in pixels from left to right, are:

| Object | Width | Column heights |
| --- | --- | --- |
| Package | 16 | 8, 8 |
| Sofa | 32 | 16, 8, 8, 16 |
| Fridge | 16 | 32, 32 |
| Piano | 32 | 16, 16, 16, 8 |
| Car | 32 | 8, 16, 16, 8 |
| Vending machine | 24 | 16, 16, 16 |
| Plant | 16 | 16, 24 |
| Crate | 24 | 8, 8, 8 |

Movement and jumping are unchanged. All shapes remain at most eight BG tiles and four falling sprites. There are still two falling actors. Landing touches at most four rows (56 cells); settle restoration marks only actual top rows. Top-tile lookup data avoids runtime division in scrolling. Dust uses the gray kitten-palette shade, without adding a palette or sprites. The score writer and its digit masks have a separate generated banked helper (`kitten_score.c`) to fit code banks.

Actual-C tests cover each shape's occupied cells and column heights, stepped falling collisions, reward intervals, spawn distribution, score pixel equivalence, and rendering work limits. Official native build and browser playback pass; a paused browser screenshot is `art/v8-browser.png`. Sampled browser frames verify appearance and input response, not sustained frame timing. No v8 physical stream or cartridge write was performed; native Chromatic smoothness still requires playtesting.

## V9 illustrated title

The title now reads **Climb Kitty Climb**, following the user's requested wording. The static 160×144 illustration shows a gray tabby with white muzzle/chest looking up at a large tumbling car, a piano, and smaller distant objects. PRESS START is at the bottom; **V9** appears in the bottom-right so the installed development revision can be identified at boot. The version is baked into the title art. Change `VERSION` in `tools/make_title.py`, regenerate and rebuild when incrementing versions; match the ROM filename to that tag.

`art/title-v9/concept.png` retains the original generated illustration. `title-native.png` is the exact native artwork, `title-preview.png` its enlarged view, and `browser-title.png` an actual browser emulator screenshot. `BRIEF.md` retains the creative brief and generation prompt. `tools/make_title.py` writes the native PNGs and `plugins/kitten/engine/src/core/kitten_title.c`. The importer fits eight four-color 15-bit palettes and 343 unique tiles across two VRAM banks. The detailed concept was sampled and palette-fitted to native resolution, not recovered from a generated exact pixel grid.

The title loads once with the display off to avoid interrupt-time VRAM corruption. Starting gameplay restores the existing world/sprite data, HUD, and palettes while the display is off, then resumes. No gameplay movement or difficulty rules changed, and title art adds no per-frame gameplay rendering work. Existing best-height storage remains intact, but the title itself now only shows artwork, name, prompt, and version. Controls and best height remain documented here; best also remains on game over.

`check_title.py` decodes generated C tile/palette data and requires exact equality with the native PNG. Run with the Pillow interpreter. Actual-C gameplay tests cover one-time title loading and gameplay-art restoration as well as existing regressions. Official native/browser builds pass. The title and Start transition were observed in the browser; physical cartridge appearance and timing are unverified. No V9 stream or cartridge write was performed.

## V10: land on falling objects safely

Descending onto the highest overlapping column of a falling object now lands the kitten safely. It can ride the top downward without a hover/fall cycle and jump off with the existing jump controls. Landing consumes neither hearts nor helmet protection. Falling furniture still damages the kitten if it strikes its side or underside. Stepped objects use their actual column heights, including the low sofa seat. On pile contact the object clamps to its final support height and transfers the kitten to the static terrain without sinking below the ground.

Movement acceleration, jump impulse, gravity, and A-release easing are unchanged. Previous foot height is recorded for swept top-contact detection. Existing two-object/four-column limits remain; support and overlap checks share one bounded pass per falling object. Palettes moved to a separate banked helper, used on resets/biome changes, to fit the gameplay bank without adding a hot-loop bank call. No sprites or effects were added.

Falling below the retired bottom boundary still ends the run immediately regardless of hearts or an active helmet. A hard hat is already a balloon bonus: collect into inventory, activate with B, and it absorbs one hit before breaking, or expires after 480 updates. This revision does not change the bottom-fall rule or helmet rewards.

Title version is V10, generated from the retained V9 illustration into art/title-v10. The native ROM and actual-C regressions pass, including safe top landing, continuous riding through the real movement/update loop, jumping away, stepped seats, final pile contact, unchanged side-hit/helmet behavior and bottom-fall game over. Tile/palette round-trip passes. Your existing browser was paused mid-game, so V10 browser refresh was deferred to preserve that run; its displayed game is still an older build. V10 has not been streamed/flashed or visually verified on hardware.

## V18/V19 expanded inventory and fixed orientations

Five additions: toaster, television, aquarium with side filter, grandfather clock, and pickup truck with raised cab/lower bed. Thirteen object designs now each have four fixed spawn poses: upright, upside down, 90° left, 90° right. A pose never changes during a fall or after landing. Movement, jump controls, warning duration, drop intervals/speeds and the two-active-object cap remain unchanged. Each pose needs at most four sprites and eight source tiles. Normal upright squash remains; rotated pieces retain rigid artwork, with landing dust preserved.

Falling art uses two eight-tile slots in sprite bank0, loaded once at warning start. Sprite bank0 usage is78 tiles; normal BG usage231. Rotated BG art uses104 canonical tiles in bank1 IDs129–232, physically $8810–$8E8F, separate from HUD bank1 IDs0–128 and rescue/milestone sprites. Hardware flip attributes reuse 180°/270° tile artwork. Terrain's four spare bytes per ring row now store two-bit orientation fields per column. No continuous rotation or additional physics simulation.

Read-only orientation tables are copied from ROM into SRAM bank1 B000–B67F at art initialization; attribute cache uses B680–B83F. Existing scratch terrain/HUD and bank0 best-score storage are retained. This runtime owns these scratch ranges; do not overlay generic GB Studio save data without migration. Updated palette checks include attributes so flipped/rotated tiles cannot reuse stale palette/bank/flip state.

Authoring recipes: tools/make_art.py; all13 editor poses remain available in furniture.png/.gbsres. The runtime builds all52 object orientations from those source pixels. make_art.py also generates the object table addresses and artwork loader. Keep layout constants and native tests in sync if expanding the catalog further. Existing versioned V17/V18 ROMs remain available for comparison.

Verification: all52 collision profiles, top surfaces, landed tile IDs/attributes and sprite-count bounds pass actual-C checks. Two live sprite slots are verified independent. Native V19 ROM is128KiB and has a valid GBC-only header. Browser V19 booted, and upright/vertical cars, clocks, different pile poses, and rescue play were observed; art/title-v19/browser-poses.png records the run. Browser samples and work bounds do not prove cartridge frame timing; compare with V17 on Chromatic before accepting performance. V19 has not been flashed.

## V20 automatic fall rescue
When the kitten fully exits below the viewport (feet lower than camera minus24px), a remaining bubble is spent automatically. It invokes the same invincible ascent/alignment/release as Select and preserves hearts, held items and helmet. The active bubble prevents repeated spending. With zero charges, that fall triggers game over even during hit immunity. Manual Select use remains available. Actual-C tests cover single-charge consumption, immunity cases, exhaustion and safe return to real pile collision. Native build/header checks pass; hardware playtest pending.

## V21 distinct background panoramas

All eight100m stages now have precomputed112×256 decorative panoramas: rooftops, city towers, larger mountain silhouettes, broad high-sky clouds, an Earth-like orbital horizon, a64px cratered moon, a station with photovoltaic wings, and ringed/distant planets. Palette6 uses three low-contrast shades plus the stage sky; solid furniture retains separate higher-contrast palettes/outlines. Scenery never enters terrain/collision data. No extra actors, sprites, animation or rotation work.

Each stage uses at most55 tiles, deduplicated with CGB flip attributes. Fixed scenery slots: bank0 IDs41,42,44–48,231–255 and bank1 IDs233–255. Ground tile43, furniture, rotated furniture, score/HUD and bubble sprite allocations are preserved. Panorama tile/attribute maps use SRAM bank1 B840–B9FF and BA00–BBBF. Stage tiles/maps load only on reset and biome changes, briefly with display off; ordinary camera scrolling streams existing rows and performs direct map lookups instead of procedural cloud/mountain/star arithmetic. No per-frame panorama upload. ROM remains128KiB.

Authoring: tools/make_scenery.py and generated kitten_scenery.c. art/scenery-v21/all-stages.png shows representative144px crops of the native panoramas; numbered PNGs retain full256px scenery strips. tools/check_scenery.py round-trips generated tile data, map bank/flip flags and15-bit palettes exactly to those PNGs, checks slot bounds, and renders the comparison sheet. Actual-C tests use the real loader, engine-compatible palette entries, and verify all stages preserve other palettes, scenery attributes and empty collision cells. Native builds and regressions pass; the rooftop run was observed in the browser. Upper-stage appearance is verified through exact native asset decoding, not a full700m playthrough. Physical performance/transition timing need a Chromatic test. No V21 cartridge write.

## V22 bonus durations and bubble refills
Hard hat960 updates (one hit still breaks it); Float960 updates; rocket44 boost updates and360 protection updates. Curse durations remain480; milk has no timer; manual/automatic bubble travel and recovery rules unchanged. Damage recovery and empty-B emergency boost are not inventory bonuses and retain their timings. Protection storage is now16-bit so360 does not wrap. Effect bars use960 as full duration.
When below three bubbles, a newly spawned balloon has a20% selection chance to contain an immediate bubble refill (type8). These are positive-colored, not black curse balloons. Collection restores one charge capped at3, updates bubble icons, and preserves the held item. At max charges no refill balloon is selected. Spawn interval unchanged. Host tests cover selection/cap/inventory, duration values and protection overflow. Native build passes; physical timing and audio remain unverified for V22. No cartridge write.

## V23 balloon collection
All balloons pass through Kit while the held-item slot is occupied, including curses and bubble refills. They continue rising and can still be collected after the slot is emptied. Empty-slot behavior, balloon timing, and movement remain unchanged.

## V24 playtest fixes
The first five object spawns are upright; subsequent spawns use all four fixed orientations. Death freezes the gameplay scene for90 updates while the descending fail tone plays, then opens a cause-of-death menu. The fatal object is named with one of six verbs, or the menu reports a bottom-screen fall after all bubbles are spent. Only A retries.

Scenery no longer wraps every256 pixels. After a panorama scrolls out of view, the next stage prepares one16-byte tile per update in the same55 reserved slots. Stage changes dissolve colors and scenery from the sky without disabling the LCD. The final space panorama stays in view. Stage milestones remain every100m; the background can finish preparing after an unusually fast bubble ascent.

Retire falling objects below the view before they reach an old floor, skip out-of-view landing rows, preserve newer row tags and column tops, and reject landings beyond the safe storage horizon. These address reproducible terrain-ring alias cases consistent with the missing-stack report. The exact physical sofa incident has not been reproduced. Bubble refills remain eligible only below3 charges, and V23 occupied-slot balloon pass-through remains.

## V27 — PAWS and main-menu return
Start pauses with a large centered PAWS overlay. Start resumes; Select returns to the title/main menu, ending the current run and preserving a new best height. The sidebar labels both controls. In linked co-op/competitive play, either player can pause/resume or return both players to the main menu via synchronized existing controls. Eight paused-only sprites use bank1 tiles14–29, clear of milestone and bubble tiles. No active gameplay processing added. Latest ROM: build/ClimbKittyClimb-v27.gbc.

## V28 — multiplayer playtest polish
Linked result screens offer A to replay using the retained host/join role and previous mode. Both players press A; Select still opens the lobby. PAWS is normal-sized. Competitive HUD shows a bubble icon under each BUBBLE label, removed when spent. Competitive refill balloons already restored one rescue charge (maximum one per player); they now use pale bubble outline/reflection artwork instead of a red balloon. Solo type8 refills use the same art, retaining the solo cap3.

Performance: split object sprite uploads into32-byte chunks over four existing warning updates; compute scenery row once per world row; avoid unnecessary linked solo-timer HUD invalidation; mark score dirty only when meters change. Spawn selection moved to a banked helper to fit the16KiB code-bank limit, without changing RNG order/placement rules. Jump/movement/timing constants unchanged. Physical linked performance and rematch handshake still need hardware checks. Latest ROM build/ClimbKittyClimb-v28.gbc.
