# Native cartridge playtest

Final ROM SHA-256: `6c46e0a9c956e5883b12e7e300e712ed5510aa65c4b4fc1f171bac37efa8b434`

GB Studio official make:rom: successful. GBC-only header and checksum valid.
PyBoy 2.7.0, CGB mode, 160x144, paused exact-frame inputs.

Final recorded boot: `artifacts/playtests/session-16505820-a9b3-470a-8904-1f1498bbd4ab`.

- Boot 180 frames: title and animated tabby.
- Start 20 frames: roof and HUD.
- A 30 frames: ascent and smoothly following camera, peak 14m.
- Neutral 120 frames: roof return; warning then falling crate.
- B 30 frames: rescue ascent with empty inventory, peak 20m.
- Neutral 3600 frames: furniture accumulates, lives decrease, rising pile forces game over; final and best show 20m.
- Start 20 frames: retry resets height and lives.

Earlier recorded input checks confirmed horizontal movement, left-facing animation, jumping onto the landed crate, sofa and piano placement, balloons rising, and stable rendering after the double-buffer fix. Final rescue correction adds a temporary launch hold so B activation is independent of A.

The reviewed interval (frame 380,3980] retained genuine PNGs every four frames. Its journal prefix was authenticated by emulator_review; this does not prove unsampled frames, audio quality, later biome content, all item effects, coordinate rebasing, save-file persistence across emulator restart, or physical Chromatic behavior.

## Grounded movement and readability revision

ROM SHA-256: `1f0aff86f4de628102c51f715a36bc3ec6f5d3804000d6f0175e8eaaa9f475ce`.
Official cartridge and web export builds passed. `python3 tools/check_grounded_movement.py` compiles the actual shipped movement function into a tile fixture and passes roof walking, left/right walking on a two-row platform, and solid side-wall blocking. Browser input checks confirmed walking without A; visible frames confirmed faded clouds and the simplified game-over screen. Black curse balloons and reduced timing were checked in source; a naturally spawned black balloon was not observed in this run.

The previous headless recording has an unresolved access lease, so no replacement headless run or recording maintenance was attempted after that failure. Browser verification remained independent. No cartridge write was dispatched.

## Air movement, recovery, and large-obstacle revision

Native ROM: `build/ClimbKittenClimb-v2.gbc`, also copied to `build/ClimbKittenClimb.gbc`. SHA-256 `9f9bcbb7e4ac146585a1f1b524d9c9c01d096fa7d849f2a626ee97cc08b1806a`. Official ROM and browser builds passed.

Actual-C host fixtures pass roof/platform walking, walls, smooth release-A velocity decay, escape from overlapping furniture, hit cooldown, one-hit hat, 480-tick timers, 180-tick rocket protection, immediate curse preserving inventory, independent curse/positive timers, stable gray sprite colors across biomes, sky-colored furniture backgrounds, all three barrier lanes and withdrawal, and falling-object body intersections.

Browser play showed the gray kitten on the roof at start, jumping/running, irregular furniture without dark rectangular backing, and clean game over. The large building visuals, its warning/readability under active play, and the hard-hat animation require additional human acceptance checks; state-machine tests establish lane width and expiry, not visual quality. Physical stutter/smoothness has not been rechecked on Chromatic. The new ROM has not been flashed.

Native PyBoy is still blocked by the earlier unresolved recording lease. No lease or ownership lock was removed. Independent official browser checks were used.

## v3: fixed right sidebar, large hazards removed

ROM SHA-256 `727fd0a8496b0cfe29366122fe3745282c54b154996c7c6dabe184118dfb4c6e`. Valid 131072-byte GBC-only official build.

Removed every barrier runtime state, collision call and background overlay plus its two art tiles. Playfield is 14 tiles/112px wide with a 48px hardware window. Camera projection and terrain map now cover the full 144px height. Spawn widths, balloon x range, player clamp, sprite clipping and pile-pressure averaging use the smaller field. Five separate held icons and a curse reference icon are generated as original native 16x16 art.

Host regressions pass prior movement/recovery/effects and new checks for sidebar position, all five HUD icon tilemaps, empty-slot clearing, player x <=96px, furniture x+width <=14 columns, and side-panel columns excluded from surface sampling. The all-item panel sheet is rendered from actual C HUD output and real generated 2bpp data. Browser frames show sidebar/field separation and furniture/character visibility. Physical timing and balance remain unverified. No flash attempted.

## v4: less crowded HUD

Removed gameplay B USE, BEST and its number, LIVES, and HOLD labels. Hearts, bonus box/icon, score, item/area/effect text remain at their prior positions. Best save logic and title/results display are preserved. Rocket icon changed to a 5px fuselage with short fins. Native ROM build passed; actual-C HUD regression confirms all removed label/number rows are blank and all five inventory icons still switch/clear correctly. Host panel sheet regenerated from actual HUD output. ROM SHA-256 `c97295cf3c3ed15cd408dd60e5c5aa4cc28aad395bc8696036041f5745f8b7a0`. No flash attempted.

## v5: centered variable-size HUD

Official native ROM build passed, SHA-256 `5f7f271cd848b4d80e7334d2886d1d47e3b3239c650b50314bc33cdaa6969c90`. Added hand-authored 3x5 labels, 5x7 item names, and 7x12 dynamic score digits. Centered score without leading zeros, current heart group, icon box, item name, active status, and area. Panel uses a bank-1 raster; only changed tile bands upload. Actual-C checks cover five-digit score centering/bounds, heart centering, exact pixels of all five icons, empty-slot erasure, at most twelve tile uploads per score change, and prior movement/effects. The current HUD sheet is emitted from actual C raster/VRAM output.

Browser refresh did not complete: preview closureState unresolved, `Browser recording close acknowledgement is UNKNOWN.` The previous preview is preserved; no alternate route, reset or retry was used. Native timing/physical rendering needs acceptance testing. No v5 cartridge write attempted.

## v6: landing, damage, timers, and milestones

Official native ROM build succeeded, 131072 bytes GBC-only, SHA-256 `7b1302960ed9349e40d64374602aec7b45a9647f72a1b27e0307da2f6d96181d`. First link attempt exposed a 19143-byte platform object exceeding the 16KiB ROM bank limit; generated large graphics were moved into their own banked C module, after which the actual project linked successfully.

Actual-C regressions pass: terrain/collision bytes unchanged throughout the landing animation; top art compresses then restores after four ticks; particles expire; hit immunity prevents repeated damage and permits escape; shield absorption creates no lost heart; active timers shrink/full/half/empty and overlap independently; inventory pixels remain correct; 100/200/800/900m thresholds celebrate, repeated same-height updates do not; stronger existing hat is preserved; countdown/celebration expires cleanly. Existing movement, palette, narrow-field spawn bounds and HUD centering checks remain green.

Browser boot/play showed the new asset bank, score HUD, furniture, damage/recovery, and game over rendering. Audio was implemented with register-level cues but has not been audibly assessed. Milestone and simultaneous timer layouts were validated through host raster captures and state assertions; a full long-run physical acceptance pass remains. No cartridge write attempted.

Timer stacking regression also confirms that activating milk or a hard hat preserves an existing Zoom/Float effect; only activating the other movement bonus replaces it.


## v7 — intermittent jump slowdown (2026-11-18)

- User reported intermittent stutter and slow airborne movement on v6.
- Replaced runtime per-pixel score scaling with precomputed digit row masks; preserved exact centered output for 0, 1–5 digits, and 65535.
- Furniture landing/settle now dirties only affected rows: 28/14 cell reads rather than 266/266. Idle scrolling does no cell reads; crossing one tile streams 14.
- Sprite hardware-limit checks use 18 conservative bands instead of 144 scanlines. Effect countdown redraw checks are limited to every eight updates.
- Actual-C movement and gameplay regressions pass; official GBC-only v7 ROM build and header inspection pass. ROM SHA-256: 4830aa5d765f6a8259b463f2629083a4ea779adf637917c3c74725af5ac6b304.
- Browser export compiled, but preview installation failed with unknown browser-recording close acknowledgement. No closure/rebuild retry or lock removal. Headless recording lease already unresolved. No new emulator visual/performance verification or cartridge flash performed.
- Physical acceptance: repeated left/right jumps, release A midair, repeat while furniture lands and timer bars change. Confirm steady motion, short/long jump control, and readable unchanged HUD. Report any remaining slowdown; host tests do not measure cartridge CPU frame deadlines.


## v8 — uneven stacking and compact shapes (2026-11-18)

Implemented user-approved difficulty changes: random/tower-biased drops rather than valley filling; 8–32px heights and stepped column collision profiles; milestone hearts every 300m and no automatic shield. Jump/movement code is unchanged. Dust now uses palette 0's gray index 2. Two falling objects, four sprites per object, 171 BG tiles and 126 sprite tiles remain the limits. Landing/settling each scan at most 56 cells, and ordinary scroll still streams one row. Score drawing moved into its own banked helper to resolve the initial 16KiB code-bank overflow.

Official v8 ROM build succeeded, 131072 bytes, valid GBC-only header. SHA-256: 3bbe5b5097966aa5237f647a9a699e5f56d5976017c64bb7958387be056548a5. Host actual-C checks pass for movement, all object profiles, falling collisions, reward cadence, spawn distribution, and rendering bounds. Browser export ran with falling cars, stepped furniture, and a tall fridge visible; a sideways jump input was accepted. Paused screenshot: art/v8-browser.png. Browser ROM hashes can differ from native export; both were built from the same source. No headless recording lease was bypassed and no physical v8 timing claim is made. No v8 stream/flash requested or performed.

Next physical acceptance: short/long diagonal jumps while tall and stepped pieces fall/land, movement across the sofa seat and arms, unchanged immunity escape behavior, gray dust readability, rewards at 100/200/300m, and sustained timing during a developed pile.


## V9 — static illustrated title (2026-11-18)

User requested a Kit Gunner-inspired low-angle illustrated title, gray tabby watching ridiculous falling objects at different apparent distances, static PRESS START, and a bottom-right development version. User specified the title wording “Climb Kitty Climb.” Implemented V9 and updated project display name without renaming the project folder.

Generated concept and prompt retained in art/title-v9. Exact native conversion: 160×144, eight four-color palettes, 343 unique tiles, two VRAM banks. Native PNG round-trip from generated C passes. The first browser check caught repeated-tile corruption during a live LCD upload; loader now turns display off for the title upload. Verified correct artwork and V9 label in actual browser frames. Start restored gameplay world, sprites and HUD; final code also blanks the display during this transition to avoid transient scrambled graphics. Saved final browser-title.png; preview remains at title for user inspection.

Actual-C gameplay and movement regressions pass, including title-load/game-art-restore behavior. Official native and browser builds pass. Native ROM: build/ClimbKittyClimb-v9.gbc, 131072 bytes, SHA-256 23ccbf1122c5adc9b2de035a0aa42c0ace99ce99aa6d45d3c0cedf227ff3b8f3, valid GBC-only CLIMBKITTYCLIMB header. Prior versioned ROMs retained. No physical stream/flash or physical performance verification performed. Artwork is loaded once and does not add gameplay sprite or tile processing.


## V10 — safe tops of falling objects (2026-11-18)

User asked about bottom-screen falls, requested helmet/free-hit behavior, and specified that jumping onto falling objects should not hurt. Confirmed existing behavior: bottom falls end the run; hard-hat balloon item absorbs one hit when activated with B and otherwise expires after 480 updates. Kept these rules unchanged and implemented safe top landing/riding.

Swept foot-height checks distinguish descending top contact from side/underside strikes. Riding holds the kitten on the moving column top, detaches on an upward jump or lost horizontal overlap, and hands off to static terrain when the object lands. Its final fall position clamps to the pile height. Two objects and four columns/object remain the bounds; pile support and kitten overlap share one pass. No new rendering work/sprites. Existing movement and jump constants unchanged. Moved palettes to kitten_palettes.c to resolve a 40-byte code-bank overflow without altering hot-loop calls.

Actual-C tests pass for top contact with/without helmet, ten consecutive ride updates through the actual movement function, upward detachment, stepped sofa seat, ground-contact transfer, side-hit helmet consumption, and bottom-fall game over. Existing movement/gameplay and native-title round-trip checks pass. Official native V10 ROM build and inspection pass: 131072 bytes, GBC-only, SHA-256 5ac050fc443c52b12ef7038fe2dce52c261586c71e35b0f85285fc0734e2666e. Title shows V10; original V9 concept preserved. Browser screenshot inspection found a human-paused mid-run game; no rebuild/reload/input was applied to it. Browser export and visual V10 checks deferred; older preview retained. No stream/flash or physical performance verification.


## V11 — Mountain King music (2026-11-19)
Imported the user-supplied Mountain King.uge unchanged, with native music metadata and a looping scene-start music event. Removed the old square-wave background tune. Existing effects retain their tones; music channels 1 and 4 are temporarily masked during sound_timer, with immediate driver masking before register writes and automatic music restoration afterward. Landing noise reserves four ticks. Channels 2 and 3 continue while effects play. Milestone tones use the same channel reservation. Title now shows V11. Native build and actual-C regressions pass; listening balance and physical timing remain unverified. No cartridge write performed.


## V12 — restore full music after effects
Confirmed both music files are present and source .uge SHA-256 matches exactly. Fixed channel restoration: the music ISR only reapplies global mute while managed SFX are active; direct-register effects must explicitly call driver_set_mute_mask(0) when their timer ends. V11 only cleared the global flag, leaving channels muted. V12 explicitly restores the driver mask. Official native build passes; listening verification remains pending.


## V13 — enclosed-pocket escape
Added bounded terrain enclosure checks on B presses only. If blocked on both sides with overhead furniture, B triggers a protected escape boost regardless of rescue cooldown and preserves held inventory. Normal B behavior outside pockets remains unchanged. Actual-C pocket fixture verifies escape with held milk and active cooldown and movement clears the enclosing terrain. Official native build passes. Exact annotated V12 scene not replayed; paused browser/annotation retained. No V13 browser refresh or cartridge write.


## V14 — starting score upload
User annotated a broken-looking starting digit in V12. Kept the paused annotation intact. Added display-off initialization for the complete sidebar and per-tile critical VRAM-bank selection/upload. Moved upload helper to kitten_hud.c to fit the gameplay bank. Added actual-C assertion that the complete starting zero buffer reaches simulated VRAM. Native build and host regressions pass. The exact cause of the V12 visual corruption is not confirmed by host tests; V14 startup appearance still needs actual emulator/physical verification. Includes V13 escape fix. Browser remains V12.


## V15 — fixed score tiles, fail cue, no speed pickup
Replaced the split-pixel score path with twenty immutable bank-1 tiles (108–127), blank tile 128, and two window map rows. Digits now occupy whole tile columns at y16–31; odd-length numbers sit four pixels left of exact center. No per-score VRAM glyph upload or shifting. Removed unused scaled-font branch to fit the gameplay bank. Added descending square-wave fail cue and 90-update retry lockout. Removed item 4 from the balloon selection table; remaining types are hat/milk/rocket/float/curse. Retained existing reverse-controls curse; heavy-paws lower-jump curse proposed, not implemented without user selection. Host actual-C tests cover digit tile references, death delay, channel restoration and no speed spawns. Official native build passes (SHA-256 fac5c9b5a1985a3a0e99d5d481a2b440c8936c20411eb32e45a816c49ac1697a). Exact physical score appearance/fail audio still needs verification. No cartridge write.


## V16 — Heavy Paws and manual glitch rescues
Black curse balloons now split 3:1 between reverse controls and Heavy Paws (normal jump impulse 64 vs92). Curse duration480 updates, pickup immediate, last curse replaces previous; label distinguishes HEAVY/REVERSE. Overall nominal black-balloon weight stays20%; shoes excluded. Three Select rescues per run, HUD RESCUE count. Manual invincible glitch ascent moves through furniture, dynamically finds highest pile column, rises24px above the highest stack, moves over a supporting two-column footprint, then releases into normal gravity with90-update protection. No automatic charge use or refills. Reuses two warning sprites as glitch accents, adds no art tiles. Removed unlimited enclosed-pocket B override; B retains normal held-item/rescue behavior outside Select mode. Tests cover exhausted charges, invincibility, alignment, return to ordinary floor collision on real furniture, and Heavy Paws keeping lateral controls. Official native build passes. Physical appearance/audio/performance not yet verified; no cartridge write.


## V17 — bubble presentation
Replaced RESCUE text with three 8px ring/reflection icons at x8/20/32, y64. Spent icons are erased, not dimmed. Added transparent24px circle and upper-left white reflection around kitten, rendered as six bank1 sprites using12 tiles at index32 (separate from milestone text). Cat remains visible throughout active rescue. Existing rescue mechanics unchanged. Actual-C icon removal/clear checks and gameplay regressions pass; native build valid. Human-paused V16 browser retained; no V17 browser refresh or cartridge write. Physical appearance/performance not verified.


## V18/V19 — new objects and four fixed poses

Added toaster, television, aquarium/filter, grandfather clock, and raised-cab pickup. V18 introduced thirteen upright designs and two reusable falling sprite slots, reducing resident bank0 sprite tiles126→78; BG tiles171→231. V19 adds four immutable orientations per design (52 spawn entries). A chosen pose persists through fall/landing. No continuous spinning. Precomputed sprites/profiles plus CGB tile flips; the rotated BG atlas adds104 tiles in bank1 IDs129–232, avoiding HUD/score and bubble/milestone allocations. Read-only tables in bank1 SRAM B000–B67F; tile attribute cache B680–B83F; two-bit per-cell pose uses previously unused terrain-row bytes. Sound helper moved to its own bank and redundant reset/unused strings removed to fit the 16KiB gameplay bank. Existing speeds/timing/two-object cap unchanged.

All52 pose collision masks/heights, landed tile IDs and palette/bank/flip attributes, top surfaces, four-sprite limits, two-slot texture isolation, movement and title round-trip checks pass. Native build/valid header: build/ClimbKittyClimb-v19.gbc,131072bytes,SHA-256 e54f2ae6c79df66ff1b26ab48b8d09df0172f7c54d1abd7410a7e02cd4558e4b. Browser run showed normal and vertical cars, clocks, fixed pile poses, rescue and score. Paused task-owned V19 run remains available. No physical performance benchmark or cartridge write; compare timing against V17, especially warning-time texture loads combined with effects.


## V20 — automatic off-screen bubble rescue (2026-11-21)
User requested automatic consumption of a rescue bubble on off-screen fall, with game over only once bubbles are exhausted. Movement now checks actual viewport exit (camera-24px) rather than retired-floor threshold. Starts the same ck_rescue_tick path as Select, zeroes momentum and applies protection; active-bubble guard prevents repeat consumption. This rule also applies while hurt/invincible. Tests cover one charge spent, no repeated charges over following ticks, no-charge death, and complete ascent/release/landing on actual furniture. Movement and title regressions pass. Native V20 ROM valid, SHA-256498e5bdbd372979f480d968f7d5a4d75e7dd4296e89efbf18874fc2e986f19fe. Physical behavior/performance not verified; no cartridge write.


## V21 — larger, low-contrast decorative stages (2026-11-21)

Implemented eight precomputed112×256 panoramas with larger mountains, Earth horizon, cratered moon, solar-panel station and ringed planets. Muted palette6; no collision surfaces or additional sprites. 55 reusable tile slots/stage, max actual counts27/16/22/46/55/53/46/52. Bank0 slots exclude ground43 and object/settle data; bank1 slots233–255 follow rotated furniture232 and avoid HUD/sprite allocation. Cached maps at SRAM B840/BA00; no per-frame uploads, only row lookup and existing camera streaming. Palette buffer byte offset explicitly casts the engine's palette-entry pointer; browser check caught the initial layout error, corrected before final artifact. Host palette layout updated to match the engine, with preservation assertions for palettes0–5 and7.

Actual-C gameplay tests and movement regressions pass. All8 panorama tile/map/attribute/palette round-trips pass, including no collision and VRAM slot checks. V21 native128KiB header valid; SHA-256301b9eac61cb2fe63f9b250d3fabb041a94a73e01ca7c133b1fe5fd2036d8ec2. Browser rooftop scene and foreground contrast observed (browser-rooftops.png); representative native stage crops saved(all-stages.png). No physical timing benchmark or cartridge write. User-facing preview updated from idle title and task-owned test left paused for playtesting.


## V22 — doubled timed bonuses / balloon bubble refills (2026-11-21)
Hard hat/Float480→960, rocket boost22→44 and protection180→360; widened hurt counter to16-bit. Curse durations remain480. Milk, bubble route, damage immunity and empty-B cooldown/boost unchanged. Timer bars corrected for960. If bubbles<3, newly spawned balloons have20% chance of type8 immediate refill; capped3, preserves inventory, positive-colored. At max no refill selection. Spawn timing unchanged. Actual-C checks pass for refill eligibility/cap, held-item preservation, new duration values, overflow and existing gameplay/movement. Native V22 header valid,128KiB,SHA-256a53413d762fe8b401d9022ea95bdf9ceb1a109e2cde3c0cd2a0d1ad5b50c2294. No cartridge flash or physical verification.

## V23 — occupied-slot balloon pass-through (2026-11-23)
All balloon collection now requires an empty item slot. Actual-C tests cover pass-through and continued ascent for all eight types, unchanged held item/bubble count/curse state, and ordinary empty-slot collection including capped bubble refills. Native build passes, valid 128KiB ROM. SHA-256: 46879ed198e8d763621d125393a67c8bf5a412a2952ce52608f1954804b41a85. Not flashed.

## V24 — playtest feedback (2026-11-24)
Confirmed fail tone and bubble-refill eligibility/cap already existed. Added frozen gameplay mode3 for90 updates before game-over mode2, A-only retry, six fatal-object phrases and bottom-fall message. Fatal collision now exits drop/update logic before landing or pickup audio can overwrite the death cue. First5 starts choose upright variants, then all52 poses return.

Terrain regression fixtures reproduce low old landings aliasing higher live ring rows, including upright/inverted sofa pair at the reported camera height. Retire below-view falling objects, skip retired landing rows, preserve newer row tags and column tops, and reject landings beyond a320px upper horizon. Exact physical incident remains unverified; no evidence implicates balloons.

Removed repeating256px scenery mapping and DISPLAY_OFF stage loader. One panorama per400px band, last space view held onscreen. Prepare at most one16-byte tile per update once old motif leaves view; map swap dissolves from sky using small RGB555 steps. No changes to movement/jump constants. Native build valid128KiB; SHA-2568f77b602b3bc354bb35bb0269d23f3e4f380ab0892cf28dfa46235d6c1fbb4a0. Actual-C gameplay/movement checks and art round-trip checks pass.

Official web export passed; URL http://127.0.0.1:50925/c8b3c9a5c8ef84160310dda89c4c2fc6e5ac01fd3a07d8ca799f6936de872e51/ . Local built-in browser access unavailable in this chat; no browser frames observed. Public PyBoy run blocked by existing unresolved recording lease, which was preserved. Visual transition, physical speed and audio still need playtesting. No cartridge flash.

## V27 — pause menu (2026-11-28)
Native and official browser builds pass. Host checks pass for solo frozen movement, resume, Select exit without spending rescue, and synchronized linked exit. Browser observed centered PAWS and visible Start Resume / Select Menu labels, then Select returning to the V27 illustrated title. Physical two-device pause/exit remains unverified. ROM262144bytes; SHA-256e17af18898c8b3d71c5df3d6bf69a915fb9d7e97224f45447107d68ca9bf34c7. No cartridge flash.

## V28 (2026-12-02)
Gameplay/movement/title checks pass, including replay retaining join role and versus mode, bubble icon removal, and completed object art before warning ends. Official native and browser builds pass; V28 title observed in browser. ROM262144bytes SHA-2566f2fad855ff452622541f263a30bc1e50881c4b730396b14fe499e45462d0f57. Initial linker failure traced to platform bank16564>16384bytes; moved spawn selection into separate bank and rebuilt successfully. No flash. Physical linked speed/replay and new bubble artwork during gameplay remain unverified.

## V29 — playtest polish
The warning spans the incoming object's width and pulses in its last 12 updates. Bubble refills play a separate sound and brighten the new icon for 36 updates. Versus also shows +1 for the collecting player. A linked rematch preserves the results while waiting for the other player. The first solo run per boot displays the controls for 100 updates. A solo height record shows NEW BEST and plays a chime after the fail tone.

Native build, gameplay checks, movement checks, and title art checks passed. V29 is 262144 bytes. SHA-256 6fd67a14ee5e45fbc82ddb45cd1fcff83b33b04ff98356db9a633b1fe998d91e. Hardware timing and the physical link rematch still need a two-device playtest.
