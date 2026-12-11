# Static illustrated title, V9

User-approved composition: Kit Gunner title-screen style reference; low-angle view of a gray tabby with white lower muzzle in the foreground, looking up at falling cars, a piano, and other ridiculous objects. Vary apparent sizes with distance. Playful sky-is-falling feeling. Static artwork, title “Climb Kitty Climb,” “PRESS START” at bottom, development version in bottom-right.

Reference inspected: Kit Gunner/Game/story/native-intro/00-title-native.png. No source changes were made to that project.

## Image Generation prompt

Create a static Game Boy Color title screen illustration, aspect ratio 10:9, shown as flat front-facing game artwork only, no device mockup. Faithful chunky hand-placed pixel art with a logical resolution of 160 by 144 pixels, enlarged nearest-neighbor. Limited 12-color palette: blue sky, cream highlights, slate gray tabby fur, white muzzle, charcoal outlines, muted purple and warm yellow accents. Strong bold contour clusters and no tiny texture, gradients, antialiasing or 3D. Composition: low-angle view looking up, a big expressive gray striped tabby kitten with white lower muzzle/chest occupies lower-left foreground, body seen in three-quarter view from below, looking UP with wide alert eyes, one paw bracing as if ready to dodge. NOT holding any weapon. A gigantic tumbling car approaches from upper-right, foreshortened underside and wheels visible; an upright piano tumbling in middle distance at upper left. Smaller distant falling plant, armchair and package give clear scale/depth. Playful apocalyptic sky-is-falling adventure. Strong readable silhouettes, overlapping foreground cat and perspective object sizes, sparse speed lines. Reserve top 30 logical pixels for big readable cream outlined pixel title on two lines: 'CLIMB KITTY' then 'CLIMB'. Along bottom a calm dark-blue strip contains cream small pixel text 'PRESS START' centered, and tiny 'V9' in bottom right. No other text. Native-quality composition comparable to charming early handheld game title screens, not a detailed painted poster.

## Native conversion

concept.png is the original detailed generated illustration. title-native.png is the exact 160×144 artwork encoded in the ROM. title-preview.png is its nearest-neighbor 4× enlargement. make_title.py samples to native resolution, authors a crisp footer, snaps colors to 15-bit RGB, fits eight four-color tile palettes, and deduplicates tile data. This is a native conversion of a generated illustration, not exact generated pixel-grid recovery. conversion.json records allocation. check_title.py decodes generated C data and requires pixel equality with title-native.png.

Change VERSION in tools/make_title.py, regenerate and rebuild when incrementing the development version; keep the output ROM filename and this title version consistent. Existing V9 builds remain identifiable at boot. The version tag is baked into the title bitmap and adds no gameplay HUD work.
