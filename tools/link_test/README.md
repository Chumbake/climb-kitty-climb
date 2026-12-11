# Chromatic link test v2

Use the same `ClimbKittyClimb-LinkTest-v2-MBC5.gbc` build on two compatible
cartridges. Connect the two Chromatics with the Link Cable. On one, press
**A** for Host. On the other, press **B** for Join. Either device can host.

- **LINK OK** means that device is receiving complete controller samples.
  **WAITING** means it has yet to receive one. **LOST** means about half a
  second has elapsed without a complete sample after a working connection.
- A check mark in the upper-right means the link is receiving controller
  samples. An X means waiting or disconnected. The square near the middle
  follows the **other** console's D-pad (A and B also move it up and down).
  This works even when the text is invisible. The smaller moving diamonds
  are local animation.
- **YOU** shows this device's buttons. **PEER** shows the other device's
  buttons. The columns are Right, Left, Up, Down, A, B, Select, and Start.
  Hold a button or a combination while the other player checks the display.
- **RX SAMPLES** should keep rising on both devices, even with no buttons
  held. Expect roughly 300 samples per ten seconds with an uninterrupted
  connection. The counter wraps after 65,535.
- Unplug the cable during a session and confirm both devices show **LOST**
  and clear their peer input. Reconnect and check that **LINK OK** returns
  and the counters advance again. Hold Select + Start on both devices to
  return to the role menu, then swap Host and Join and repeat.
- The moving markers keep sprite updates running during communication. Note
  any freezes, recurring dropouts, or input combinations that fail to appear.

The host clocks one byte per video frame at the normal Game Boy serial rate.
Each controller sample uses two bytes, so the expected sample rate is about
30 Hz. The display refreshes every four frames. Holding each button makes it
easy to check the diagnostic display. The full multiplayer engine will need
its own timing test with scrolling, audio, and collision work active.

## Build

From the GB Studio project directory, use GBDK 4.5.0:

```sh
lcc -Wm-yC -Wm-yt0x19 -Wm-yo4 -Wm-ynCKCLINKV2 \
    -o build/ClimbKittyClimb-LinkTest-v2-MBC5.gbc tools/link_test/link_test.c
```
