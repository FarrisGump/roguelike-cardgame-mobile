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
1. **Menu**: meditating alien, random chakra aura. Each chakra has its own ring effect (`ripple_rings.gd`), particles and sky colours from the "Seven chakra floors" doc ramps.
2. **Begin Journey**: menu UI slides away, the class select slides in. Swipe, use the arrows or tap a colour pip to preview each chakra live.
3. **Awaken**: charge-up, flash, shockwave, sparks, then the 8-frame rise into the power stance (`assets/alien_awaken_sheet.png`) with a light pillar, orbiting chakra orbs, ground glow and glowing eyes (`fx.gd`, `alien.gdshader`).
4. `ascent_started(chakra_index)` signal fires on Begin Ascent: hook the first floor up there. Choose Again plays the stance back down.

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
