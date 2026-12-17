# Main screen, class select and awakening (Godot 4.6)

Open this folder in Godot 4.6+ (Import > select `project.godot`) and press Play.
Portrait 720x1280, GL Compatibility renderer (best for 2D on mobile).

- `scenes/main_menu.tscn` – the screen. The pixel world renders in a SubViewport at 1/6 resolution
  so rings, aura, stars and sprite all share the same chunky pixel grid; UI text sits on top at full res.
- `scripts/chakras.gd` – the 7 chakras (name, colour, glow point on the body). One is picked at random each launch; tapping the sky re-rolls.
- `scripts/ripple_rings.gd` – rings rippling out from the head (interval, lifetime, radius are exported).
- `shaders/aura.gdshader` – flickering pixel aura around the silhouette; `sky.gdshader` – dithered night sky tinted by the chakra.
- `scripts/main_menu.gd` – emits `begin_pressed`, `collection_pressed`, `settings_pressed` for wiring up later.
- Fonts: Silkscreen and Pixelify Sans (SIL Open Font License, Google Fonts).
- "ASTRAL ASCENT" is a placeholder title: edit `UI/TitleBox/Title`.

## Flow (all in `scenes/main_menu.tscn`, the alien never leaves the centre)
1. **Menu**: meditating alien (smooth-skin 3D render, 16-frame breathing loop `assets/alien_meditate3d_sheet.png`), random chakra aura. Each chakra has its own ring effect (`ripple_rings.gd`), particles and sky colours from the "Seven chakra floors" doc ramps.
2. **Begin Journey**: menu UI slides away and the third-eye cinematic plays (`assets/third_eye_void_sheet.png`, 76 frames of 120x214, 10 per row): the camera pushes in, a smoky violet eye opens on his forehead and we dive into the void. Tap to skip; skipped with reduced motion. Then the class select slides in. Swipe, use the arrows or tap a colour pip to preview each chakra live.
3. **Awaken**: charge-up, flash, shockwave, sparks; he levitates in meditation (the power stance was dropped) with a light pillar, orbiting chakra orbs, ground glow and glowing eyes (`fx.gd`, `alien.gdshader`).
4. `ascent_started(chakra_index)` signal fires on Begin Ascent: hook the first floor up there. Choose Again settles him back down.

## Settings
`scripts/settings.gd` (autoload `Settings`) saves to `user://settings.cfg`: music and SFX volume (Music/SFX buses), screen shake, vibration, reduced motion.
`scripts/sound.gd` (autoload `Sound`) is placeholder audio: a generated drone that changes note per chakra, and bell chimes, so the sliders do something until real audio exists.

Class names, mechanics and descriptions in `scripts/chakras.gd` are placeholders based on the floors doc.

## Map (`scenes/map.tscn`)
Begin Ascent starts a run (`Run` autoload, `scripts/run_state.gd`) and opens the floor map.
- `scripts/map_gen.gd`: branching, non-crossing paths, 5 rows + boss per floor. Row rules: fight first, rest last, one treasure mid-floor, no elites before row 2, no back-to-back shops or elites.
- `scripts/map_view.gd`: pixel drawing of rooms, paths, boss yantra (one symbol per chakra), floor spine and the alien marker. Tap a glowing room to walk there.
- Rooms are placeholders that say what they will become; beating the boss climbs to the next chakra floor; the crown boss ends the run.
- Pacing: `Run.PACE` holds minutes per room type; `Run.estimate_run_minutes()` averages about 43 minutes across seeds (range 37 to 50), aiming at a 45 minute run.

## Orientation and transitions
- Portrait and landscape both work (`window/handheld/orientation = sensor`). Landscape moves the menu, class select and awakened UI to the sides of the alien (`main_menu.gd: _apply_orientation`). The map centres itself.
- `scripts/transition.gd` (autoload `Transition`) is a black pixel smoke wipe (`shaders/smoke_transition.gdshader`) used for every screen change. When the phone turns, the screen snaps to smoke and clears so the re-layout is hidden.

## First fight (`scenes/fight.tscn`)
Fight rooms on the map now open the fight. Run the scene directly to test it on its own (it starts a test run as the root class).
- **Intro**: the alien walks in from the left (`assets/fight/alien_fight_sheet.png`: walk x8, idle x2, cast x3), a **Rootling** walks in from the right (`assets/fight/rootling_sheet.png`: walk x4, idle x2, attack x3, hurt). Then the hand is dealt.
- **Hand** (`scripts/hand.gd`, `scripts/card.gd`): no panel behind it, the cards float over the cracked ground.
  - Portrait: a carousel. Slide sideways to browse; the centred card grows to full size. Tap it to lift, tap again or swipe it up to play. Tap a side card to centre it.
  - Landscape: the whole hand across the bottom. Tap a card to lift it, tap again or swipe up to play.
  - Card frame and art are 1x pixel art scaled up; card text is laid out at screen size so it stays sharp at any zoom.
- **Cards** (`scripts/card_db.gd`), root class starter deck of 10: Stomp (6 dmg), Bedrock (5 block), Quake (2 energy, 11 dmg), Still (0 energy, +3 Grounded, draw 1). Each has its own effect in `scripts/fight_world.gd` (rock-chip hop, rising stone slabs, gold ground crack, mint calm rings).
- **Class mechanic (The Grounded)**: cards kept in hand at end of turn give 2 Grounded each; Grounded cuts the next hit.
- **Rootling** (30 HP): Bite 7, Harden (8 block), Thrash 3x2. Intent shown above it. Win: crumble, gold, back to the map. Lose: back to the main menu.
- **Background**: `art/fight/fight_root_bg.py` builds the fight backgrounds from the v7 root stage (`stages/root-chakra/depth.py`): `270 640 404` (portrait) and `600 300 180` (landscape). To swap in a newer stage, regenerate the two PNGs in `assets/fight/` and update their floor lines in `BG` at the top of `scripts/fight.gd`.
- Pixel scale: portrait renders at 1/3, landscape at 1/5 (bigger on tablets so the art always fills the screen). Turning the phone mid-fight re-lays everything out behind the smoke transition.
- Art generators: `art/fight/alien_walk.py` (reuses the awaken.py rig), `art/fight/rootling.py`, `art/fight/card_art.py`.
