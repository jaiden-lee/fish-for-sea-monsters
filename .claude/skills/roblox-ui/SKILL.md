---
name: roblox-ui
description: Build, restyle or change any menu, button, HUD, sign or label in this game, in its chunky cartoon stud style, scaled for phones, tablets and computers. Use for everything in StarterGui, for BillboardGuis and SurfaceGuis, and for the scripts that control them.
---

# Menus in the cartoon stud style

This is Allison's UI guide, adapted to this game. **Colors come from [`STYLE_GUIDE.md`](../../../docs/agents/STYLE_GUIDE.md) and `Palette.Ui`, never from anywhere else.** Allison picked them after seeing several other versions: dark ship wood, one deep color per menu, flat, and no aqua, purple or cream.

## Where things are

| What | Where |
| --- | --- |
| The menus | `StarterGui` in Studio. They aren't synced to this repo |
| Scripts that draw the menus | `scripts/menus/` in this skill |
| The kit those scripts use | `scripts/UiKit.luau` |
| Colors | `Palette.Ui` in `src/Shared/Palette.luau` |
| Look and effects in the game | `src/Client/UiStyle.luau` |
| Moving buttons, by tag | `src/Client/UiEffects.local.luau` |
| Icons, studs, shine and rays | `scripts/make_ui_art.py` draws them into `docs/concept_art/ui/` |

To change a menu, change its script in `scripts/menus/` and install it again. A change made by hand in Studio is lost the next time someone installs that menu, so make it in the script too.

## 1. Look

- **Outlines** on every panel, card, button and text: `Ui.Outline`, `LineJoinMode` Round, `StrokeSizingMode` ScaledSize. `Gold` buttons are the exception: their dark text has no outline.
- **Studs:** a tiled `StudOverlay` on every panel, header, card and button. It's our own square stud, because models here never have round ones. Keep it faint: 0.8 to 0.9 transparent.
- **Hard shadow:** a button's `Shadow` is a darker copy of its face, a little lower. Never a soft, blurry shadow.
- **Fills:** use a name from `Palette.Ui.Fills`, or `Palette.Ui.Rarity[...]`. They are flat. Don't add gradients.
- **One color per menu:** give its header and its own buttons the same fill, and its X `Wood`. Selling and Leave are `Red`, buying is `Green`.
- **Font:** Fredoka One.
- Tilt small things a little, such as icons and "NEW!", by 14 degrees at most.
- Icons come from the sheet with `UiStyle.setIcon`. No emoji.

## 2. Size

- Give places and sizes in design pixels. The kit writes them as Scale, and only stud tiles are in pixels.
- Anchor everything in the middle, and give anything that must keep its shape a `UIAspectRatioConstraint` (`Kit.shape`).
- Every text is `TextScaled` with a `UITextSizeConstraint`. The limit is 90, or 100 for big numbers such as luck. It counts real pixels, so with 48 the text looks tiny inside its button on a 1080p screen.
- Things around the edge of the screen all use `UiStyle.hudScale()`, never a scale of their own. For the real middle of the screen use `UiStyle.middle(gui)`: 0.5 is a bit too low, because a `CoreUISafeInsets` gui starts below the top bar.
- Big panels use `Kit.panel` and `UiStyle.setOpen`, which makes them fill small screens and stay moderate on big ones.
- `CoreUISafeInsets` for menus. Fishing and training use `DeviceSafeInsets`, because they cover the whole screen.
- Anything to tap is at least 44 pixels tall on a phone. `Pad` makes the part to tap bigger than the button looks.
- Strokes at the edge of a `ScrollingFrame` are cut off, so `Kit.list` has padding.
- `UiEffects` sets how far a `Kit.list` scrolls, through its `UiList` tag. Don't use `AutomaticCanvasSize`: it comes out too short for cards with an aspect ratio, and the last ones can't be reached.

## 3. Movement

- `UiButton` tag: grows and tilts under the mouse, and presses down onto its shadow. `Kit.button` adds it.
- `UiPulse` for the main button, `UiSweep` for a band of light, `UiSpin` for rays.
- `UiStyle.pop`, `burst`, `flyCoins`, `counter` and `refuse` for things that just happened.
- **Reduce Motion:** check `UiStyle.isCalm()` in any new effect. Menus then don't tilt, spin or throw things.
- Flashes are single and soft, never more than two in a second.

## 4. Steps

1. Look at the menu in `StarterGui` and at its script in `src/Client/`. Keep the names that script uses.
2. Change or add a file in `scripts/menus/`. It returns the ScreenGuis it made. Example: `Shops.luau`.
3. Run `bash .claude/skills/roblox-ui/scripts/push.sh`. It copies the kit into `src/Server/UiBuildTemp`, and Script Sync brings it into Studio. If Script Sync is off, make the same ModuleScripts in `ServerStorage.UiBuildTemp` through the Studio MCP.
4. In Edit mode: `require(<UiBuildTemp>:Clone().install)({ "Shops" })`. It replaces the menus with those names.
5. Play, and take a screenshot of every state: open, empty, full, too expensive, pressed.
6. Test a small phone, a phone with a notch, a tablet and a computer with the Device Simulator. Look for text that is cut off, overlaps and things under the thumbstick, and scroll every list to its end. Put the simulator back afterwards.
7. Check the output for errors, then delete `UiBuildTemp` in Studio and run `push.sh clean`.

A list has one hidden `CardTemplate` or `SlotTemplate`, and its script clones it.

## Traps

- **A sign in the world that nothing may hide:** draw it on the screen, like `src/Client/PondSigns.luau`. `AlwaysOnTop` on a `BillboardGui` never showed up in Studio's screenshots or videos, so we couldn't check it.
- Never name an object after a property, such as `Size`: a script then gets the property. That's why the moving part of a bar is `Level`, and the size over a held fish `SizeName`.
- To change a button's color, use `UiStyle.paint` or `UiStyle.setButton`. They change the face, the shadow and the text color together.
- Studio remembers what a module returned the first time. That's why `install` works on clones. In Edit mode `UiStyle` can still see an old `Palette`, so the kit gives it colors, not names.
- For a button in a color from outside `Palette.Ui`, such as a region's water, use `UiStyle.paint(button, Palette.Ui.fillOf(color))`.
- Never `require` `PlayerData` from a test command in a playtest. It opens the save a second time and kicks the player. Change Depth or money with the chat commands of `TestRods` instead.
- Simulated mouse clicks in Studio land 58 pixels lower than asked on menus, the height of the top bar. Aim that much higher.
- After changing an icon sheet, upload it again and put the new ID in `UiStyle.Images`. The first sheet is full. New icons go on the second, `icons-2.png`, and in `MORE_ICONS`. The third, `icons-3.png`, has the weather, in `WEATHER_ICONS`.
