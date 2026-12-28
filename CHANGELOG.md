# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.5.2] - 2026-12-28

### Added

#### API
- `src/libascii/__init__.py`: Added `__dir__`.
- `src/libascii/__init__.py`: Added lazy exports for `HeadlessRenderer`, `TkRenderer`, and `get_char`.
- `src/libascii/renderers/__init__.py`: Added `__dir__`.
- `src/libascii/renderers/__init__.py`: Expanded `__all__` to include all renderer exports.

#### Core
- `src/libascii/grid.py`: Added the `validate_glyph` helper for validating for a single printable character.
- `src/libascii/grid.py`: Added `row_chars` and `row_colors` for read-only row access.
- `src/libascii/grid.py`: Added read-only `width`, `height`, and `filler` properties.
- `src/libascii/game.py`: Added `release_all`.
- `src/libascii/game.py`: Added `off_key_down`, `off_key_up`, `off_mouse_down`, `off_mouse_up`, and `off_frame`.
- `src/libascii/game.py`: Added debug overlay rendering with `renderer.render_overlay` with no mutation to the grid.
- `src/libascii/camera.py`: Added positive integer validation for viewport and world dimensions.
- `src/libascii/camera.py`: Added read-only properties for viewport and world dimensions.

#### Renderers
- `src/libascii/_renderers/base.py`: Added the `Renderer.is_running` property.
- `src/libascii/_renderers/base.py`: Added the `Renderer.render_overlay` hook.
- `src/libascii/_renderers/base.py`: Added support for `first` ordering to `BindingMixin.on_frame`.
- `src/libascii/renderers/headless.py`: Added `font_size` storage.
- `src/libascii/renderers/headless.py`: Added `last_camera` camera snapshot recording.
- `src/libascii/renderers/headless.py`: Added `last_overlay` overlay recording.
- `src/libascii/renderers/headless.py`: Added constructor and `set_size` validation for fps and dimensions.
- `src/libascii/renderers/terminal.py`: Added an incremental input parser.
- `src/libascii/renderers/terminal.py`: Added parser support for arrows, Home, End, Delete, PageUp, PageDown, and function keys.
- `src/libascii/renderers/terminal.py`: Added parser support for modifier parameters, Alt prefixes, and UTF-8 input.
- `src/libascii/renderers/terminal.py`: Added escape timeout flushing for single Escape keys.
- `src/libascii/renderers/terminal.py`: Added SGR and X10 mouse parsing.
- `src/libascii/renderers/terminal.py`: Added fake key-up callback dispatch after key-down dispatch.
- `src/libascii/renderers/terminal.py`: Added driver error propagation from `update`.
- `src/libascii/renderers/terminal.py`: Added camera viewport clipping and padding for full rendering.
- `src/libascii/renderers/terminal.py`: Added camera and viewport clipping plus translation for region rendering.
- `src/libascii/renderers/terminal.py`: Added camera translation for mouse callbacks.
- `src/libascii/renderers/terminal.py`: Added grid bounds checking for mouse callbacks.
- `src/libascii/renderers/terminal.py`: Added overlay rendering for the bottom viewport row.
- `src/libascii/renderers/terminal.py`: Added overlay clearing for the bottom viewport row.
- `src/libascii/renderers/terminal.py`: Added title updates on color TTY.
- `src/libascii/renderers/terminal.py`: Added default foreground and background color escapes in full rendering.
- `src/libascii/renderers/terminal.py`: Added caches for colors, RGB codes, and escapes.
- `src/libascii/renderers/tk.py`: Added generic key dispatchers resolving current bindings dynamically.
- `src/libascii/renderers/tk.py`: Added camera translation for mouse callback coordinates.
- `src/libascii/renderers/tk.py`: Added grid bounds checking for mouse callback coordinates.
- `src/libascii/renderers/tk.py`: Added camera and viewport clipping plus translation for region rendering.
- `src/libascii/renderers/tk.py`: Added `render_overlay` support.
- `src/libascii/renderers/tk.py`: Added validation for width, height, fps, and font size.

#### Input and Keymapping
- `src/libascii/input.py`: Added `release_all`.
- `src/libascii/_utils/keymapping.py`: Added canonical key-name normalization and aliases.
- `src/libascii/_utils/keymapping.py`: Added literal `" "` support as a `space` alias.

#### Shapes
- `src/libascii/shapes/shape.py`: Added `_resolve_border`, `_resolve_fill`, and `_resolve_border_or_fill` helpers.

#### Sprites
- `src/libascii/sprite.py`: Added the public `colors` property.

#### Audio and Misc
- `src/libascii/sound.py`: Added the `SoundError` exception type.
- `src/libascii/sound.py`: Added cancellation for concurrent `play(block=True)` and `stop_all()`.
- `src/libascii/chars.py`: Added `__all__`.
- `src/libascii/chars.py`: Added missing `PIPE_ASCII` bottom corners and junctions.
- `src/libascii/chars.py`: Added Braille index 0.

#### Demos
- `demos/gameoflife.py`: Added an injectable `renderer` constructor parameter.
- `demos/snake.py`: Added an injectable `renderer` constructor parameter.
- `demos/tetris.py`: Added an injectable `renderer` constructor parameter.

#### Tests
- `tests/test_api_exports.py`: Added tests for lazy top-level exports.
- `tests/test_api_exports.py`: Added tests for lazy renderer exports and caching.
- `tests/test_api_exports.py`: Added tests for `__dir__` and `__all__`.
- `tests/test_api_exports.py`: Added tests for the light-import guarantee.
- `tests/test_demos.py`: Added headless Snake demo tests.
- `tests/test_demos.py`: Added headless Game of Life demo tests.
- `tests/test_demos.py`: Added headless Tetris demo tests.
- `tests/test_tk_renderer.py`: Added display-free Tk validation tests.
- `tests/test_tk_renderer.py`: Added camera-aware Tk full and region rendering tests.
- `tests/test_tk_renderer.py`: Added Tk caching and overlay tests.
- `tests/test_tk_renderer.py`: Added dynamic Tk key and mouse dispatch tests.
- `tests/test_tk_renderer.py`: Added Tk start, update, stop, and restart lifecycle tests.
- `tests/test_camera.py`: Added Camera dimension validation tests.
- `tests/test_camera.py`: Added Camera read-only property tests.
- `tests/test_camera.py`: Added Camera `visible_rect` clamping tests.
- `tests/test_chars.py`: Added `CharLib` immutability tests.
- `tests/test_chars.py`: Added glyph table correction tests.
- `tests/test_chars.py`: Added `get_char` key validation tests.
- `tests/test_chars.py`: Added `__all__` tests.
- `tests/test_color.py`: Added `from_hex` validation tests.
- `tests/test_color.py`: Added normalization tests.
- `tests/test_color.py`: Added `Color` immutability tests.
- `tests/test_game.py`: Added camera validation tests.
- `tests/test_game.py`: Added debug overlay tests.
- `tests/test_game.py`: Added Game property setter tests.
- `tests/test_game.py`: Added callback detachment and action validation tests.
- `tests/test_game.py`: Added run ordering and final refresh tests.
- `tests/test_game.py`: Added start failure rollback tests.
- `tests/test_grid.py`: Added glyph validation tests.
- `tests/test_grid.py`: Added batch validation and no-op tests.
- `tests/test_grid.py`: Added dirty flag and color-row invariant tests.
- `tests/test_grid.py`: Added per-row `dirty_regions` tests.
- `tests/test_grid.py`: Added `blit_rows` color preservation tests.
- `tests/test_grid.py`: Added row accessor and read-only property tests.
- `tests/test_grid.py`: Added empty `set_text` out-of-range x tests.
- `tests/test_headless.py`: Added headless constructor validation tests.
- `tests/test_headless.py`: Added `font_size`, camera, and overlay snapshot tests.
- `tests/test_headless.py`: Added stop cleanup and running state tests.
- `tests/test_headless.py`: Added update callback propagation tests.
- `tests/test_input.py`: Added action-level state tests.
- `tests/test_input.py`: Added tap capture and idempotent `was_pressed` tests.
- `tests/test_input.py`: Added bind validation and unbind state clearing tests.
- `tests/test_input.py`: Added `release_all` tests.
- `tests/test_input.py`: Added closed and reopen behavior tests.
- `tests/test_keymapping.py`: Added literal space tests.
- `tests/test_keymapping.py`: Added canonical key name and modifier tests.
- `tests/test_keymapping.py`: Added malformed binding validation tests.
- `tests/test_keymapping.py`: Added deduplication and combination-limit tests.
- `tests/test_particle.py`: Added particle validation tests.
- `tests/test_particle.py`: Added zero-dt and fade-slot tests.
- `tests/test_particle.py`: Added life-clamped integration simulation tests.
- `tests/test_particle.py`: Added half-up rounding tests.
- `tests/test_particle.py`: Added dead-particle and last-wins draw tests.
- `tests/test_particle.py`: Added diff-only draw tests.
- `tests/test_scene.py`: Added transactional clear tests.
- `tests/test_scene.py`: Added duplicate scene rejection tests.
- `tests/test_scene.py`: Added push and replace rollback tests.
- `tests/test_scene.py`: Added pop re-entry rollback tests.
- `tests/test_shapes_extra.py`: Added shape validation tests.
- `tests/test_shapes_extra.py`: Added read-only dimension tests.
- `tests/test_shapes_extra.py`: Added empty-style skipping and fallback tests.
- `tests/test_shapes_extra.py`: Added width-1, height-1, 2x2, and even-width geometry tests.
- `tests/test_shapes_extra.py`: Added offscreen clipping tests.
- `tests/test_sound.py`: Added polling wait timeout tests.
- `tests/test_sound.py`: Added wait exception propagation tests.
- `tests/test_sound.py`: Added blocking play registration tests.
- `tests/test_sound.py`: Added blocking play stop-generation cancellation tests.
- `tests/test_sound.py`: Added stop and `stop_all` cleanup tests.
- `tests/test_sound.py`: Added `SoundError` wrapping tests.
- `tests/test_sound.py`: Added removed `stop_active` test.
- `tests/test_sprite_extra.py`: Added standard 4-field header tests.
- `tests/test_sprite_extra.py`: Added whitespace cell round-trip tests.
- `tests/test_sprite_extra.py`: Added XPM metadata round-trip tests.
- `tests/test_sprite_extra.py`: Added XPM validation and conflict tests.
- `tests/test_sprite_extra.py`: Added `PathLike` file loading tests.
- `tests/test_sprite_extra.py`: Added Sprite copy and read-only property tests.
- `tests/test_sprite_extra.py`: Added Sprite validation tests.
- `tests/test_sprite_extra.py`: Added epsilon frame timing tests.
- `tests/test_sprite_extra.py`: Added mirrored color cache tests.
- `tests/test_terminal.py`: Added non-TTY escape suppression tests.
- `tests/test_terminal.py`: Added incremental parser coalesced and split sequence tests.
- `tests/test_terminal.py`: Added CSI, SS3, modifier, Alt, and UTF-8 parser tests.
- `tests/test_terminal.py`: Added escape timeout parser tests.
- `tests/test_terminal.py`: Added SGR and X10 mouse parser tests.
- `tests/test_terminal.py`: Added exact palette level tests.
- `tests/test_terminal.py`: Added key dispatch modifier and tap tests.
- `tests/test_terminal.py`: Added owner-thread update and error propagation tests.
- `tests/test_terminal.py`: Added camera viewport larger-than-grid tests.
- `tests/test_terminal.py`: Added camera region translation and clipping tests.
- `tests/test_terminal.py`: Added overlay rendering tests.
- `tests/test_terminal.py`: Added title, size, and fps tests.
- `tests/test_terminal.py`: Added mouse camera translation and bounds tests.
- `tests/test_terminal.py`: Added default color escape tests.
- `tests/test_terminal.py`: Added lifecycle idempotency tests.
- `tests/test_text.py`: Added newline and indentation wrap tests.
- `tests/test_text.py`: Added wrap width guarantee tests.
- `tests/test_text.py`: Added non-padding `draw_text` preservation tests.
- `tests/test_text.py`: Added negative x `draw_text` preservation tests.
- `tests/test_text.py`: Added right clipping tests.
- `tests/test_text.py`: Added alignment validation tests.
- `tests/test_text.py`: Added CRLF and CR splitting tests.
- `tests/test_tilemap.py`: Added tileset validation tests.
- `tests/test_tilemap.py`: Added draw clean tests.
- `tests/test_tilemap.py`: Added clipping tests.

### Changed

#### API
- `src/libascii/__init__.py`: Aligned `TYPE_CHECKING` exports with the export table.
- `src/libascii/renderers/__init__.py`: Cached resolved lazy renderer attributes in module globals.
  - `src/libascii/renderers/__init__.py`: Replaced the `# noqa: F401` with aliased `TYPE_CHECKING` exports.

#### Core
- `src/libascii/grid.py`: United dirty tracking across `set`, batch writers, `fill`, `mark_all_dirty`, `mark_cells_clean`, and `mark_clean`.
- `src/libascii/grid.py`: Batch writers now compare existing cells and mark only changed cells and color.
- `src/libascii/grid.py`: `fill` now runs in a single pass.
- `src/libascii/grid.py`: `set_many` now validates bounds and glyphs and raises before writing.
- `src/libascii/grid.py`: `set_many_unchecked` now skips bounds and glyph checks.
- `src/libascii/grid.py`: `set_text` now clips negative x and returns early for empty text.
- `src/libascii/grid.py`: `blit_rows` now preserves existing colors when colors are omitted.
- `src/libascii/grid.py`: `__setitem__` now takes `(char, color)` at the key coordinates.
- `src/libascii/grid.py`: `dirty_regions` now returns per-row runs.
- `src/libascii/game.py`: `run` now measures frames with monotonic clocks.
- `src/libascii/game.py`: `run` now orders input and frame pump, callback, scene update and draw, refresh, and residual sleep.
- `src/libascii/game.py`: `run` now accepts `callback=None`.
- `src/libascii/game.py`: `run` now refreshes final state before stop.
- `src/libascii/game.py`: `start` and `stop` now register and remove renderer callbacks cleanly.
- `src/libascii/game.py`: `start` now supports restart after `stop`.
- `src/libascii/game.py`: Camera, width, height, title, `font_size`, and `show_debug` now validates.
- `src/libascii/game.py`: `bind_action` now validates keybindings.
- `src/libascii/game.py`: `bind_action` now uses action-name state.
- `src/libascii/game.py`: `set` now requires `char`.
- `src/libascii/camera.py`: `visible_rect` now clamps to non-negative values.

#### Renderers
- `src/libascii/_renderers/base.py`: Binding lists are now mutated in place and `off_...` methods remain symmetric with `on_...`.
- `src/libascii/renderers/headless.py`: `update` now invokes callbacks on the caller thread.
- `src/libascii/renderers/headless.py`: `stop` now clears grid, region, camera, and overlay snapshots.
- `src/libascii/renderers/terminal.py`: `_InputDriver` now only parses bytes and queues events on the reader thread.
- `src/libascii/renderers/terminal.py`: `TerminalRenderer.update` now dispatches queued input and callbacks on the caller thread.
- `src/libascii/renderers/terminal.py`: Keybindings are now stored raw so `off_key_down` and `off_key_up` remove expanded bindings.
- `src/libascii/renderers/terminal.py`: Non-TTY and plain output now removes all escapes.
- `src/libascii/renderers/terminal.py`: Terminal `start` is now idempotent.
- `src/libascii/renderers/terminal.py`: Terminal `stop` is now idempotent.
- `src/libascii/renderers/terminal.py`: Driver `stop` now reports join timeouts.
- `src/libascii/renderers/terminal.py`: Unix setup now uses cbreak to preserve Ctrl+C.
- `src/libascii/renderers/terminal.py`: Unix stop now restores terminal state.
- `src/libascii/renderers/terminal.py`: Unix stop now unregisters its atexit hook.
- `src/libascii/renderers/terminal.py`: Mouse reporting now writes to the configured stream instead of stdout.
- `src/libascii/renderers/terminal.py`: Windows input now uses timeout polling.
- `src/libascii/renderers/terminal.py`: Windows input now maps scan codes to escape sequences.
- `src/libascii/renderers/terminal.py`: Windows setup now saves and restores the console mode.
- `src/libascii/renderers/terminal.py`: Key dispatch now matches full modifier sets.
- `src/libascii/renderers/terminal.py`: xterm-256 palette levels now use the standard cube values.
- `src/libascii/renderers/tk.py`: `start` is now idempotent.
- `src/libascii/renderers/tk.py`: `stop` is now idempotent and destroys widgets.
- `src/libascii/renderers/tk.py`: `start` now recreates widgets after `stop`.
- `src/libascii/renderers/tk.py`: `update` now processes events on the owner thread.
- `src/libascii/renderers/tk.py`: `update` now runs callbacks on the owner thread without after tick scheduling.
- `src/libascii/renderers/tk.py`: Window close now stops the renderer and ends `Game.run`.
- `src/libascii/renderers/tk.py`: Frame callback exceptions now propagate instead of freezing tick scheduling.
- `src/libascii/renderers/tk.py`: Text widget now uses `wrap="none"`.
- `src/libascii/renderers/tk.py`: Overlays now update row caches.
- `src/libascii/renderers/tk.py`: Render caches are now keyed on camera and grid state.

#### Input and Keymapping
- `src/libascii/input.py`: Action state is now keyed solely by action name.
- `src/libascii/input.py`: `was_pressed` is now an idempotent per-frame edge that captures taps.
- `src/libascii/input.py`: `tick()` now publishes pending presses into the current frame.
- `src/libascii/input.py`: `bind_action` now validates keybindings before mutating.
- `src/libascii/input.py`: `bind_action` now clears per-action state.
- `src/libascii/input.py`: `unbind_action` now clears all per-action press state.
- `src/libascii/input.py`: Closed instances now reject `bind_action`.
- `src/libascii/input.py`: `close` and `reopen` now reset frame state consistently.
- `src/libascii/_utils/keymapping.py`: Modifier matching is now case-insensitive.
- `src/libascii/_utils/keymapping.py`: `[...]` modifier tokens are now normalized.
- `src/libascii/_utils/keymapping.py`: Expanded key combinations are now deduplicated globally.
- `src/libascii/_utils/keymapping.py`: `MAX_COMBINATIONS` is now enforced before choice and modifier expansion.
- `src/libascii/_utils/keymapping.py`: Modifier ordering is now derived from the modifier table.

#### UI
- `src/libascii/scene.py`: Pushing or replacing a scene already on the stack now raises `ValueError`.
- `src/libascii/color.py`: `from_hex` now strictly validates `#RGB` and `#RRGGBB` strings.
- `src/libascii/color.py`: `Color.value` is now read-only and immutable.
- `src/libascii/text.py`: `draw_text` now validates alignment before processing.
- `src/libascii/text.py`: `draw_text` now splits CRLF and CR input.
- `src/libascii/text.py`: `wrap` now preserves explicit newlines and indentation.
- `src/libascii/collision.py`: `rect_overlap` now uses half-open semantics.
- `src/libascii/collision.py`: Rect now validate finite numeric values without truncation.
- `src/libascii/collision.py`: Rect now reject non-numeric values.

#### Shapes
- `src/libascii/shapes/shape.py`: `StyledShape` now validates positive integer dimensions, single-glyph style strings, and Color or None colors.
- `src/libascii/shapes/shape.py`: `StyledShape.width` and `height` are now read-only properties.
- `src/libascii/shapes/line.py`: `Line` now validates integer endpoints, single-glyph `char`, and Color or None color.
- `src/libascii/shapes/line.py`: `Line.draw` now clips segments to the grid.
- `src/libascii/shapes/rectangle.py`: Rectangle draw loops are now clipped to grid bounds.
- `src/libascii/shapes/ellipse.py`: Ellipse draw now clips to visible ranges and exits early when offscreen.
- `src/libascii/shapes/ellipse.py`: Ellipse border now falls back to fill when the border char is empty.
- `src/libascii/shapes/triangle.py`: Triangle draw loops are now clipped to visible grid bounds.

#### Sprites
- `src/libascii/particle.py`: Particle positions now use half-up rounding.
- `src/libascii/particle.py`: Particle constructor now validates life, glyphs, and fade chars.
- `src/libascii/particle.py`: `ParticleSystem.update` now rejects non-finite dt.
- `src/libascii/sprite.py`: Frames and colors are now copied with read-only copy properties.
- `src/libascii/sprite.py`: Sprite now validates single-glyph cells and Color or None colors.
- `src/libascii/sprite.py`: Sprite fps and dt validation now rejects bools, non-integers, and non-finite values.
- `src/libascii/sprite.py`: XPM parsing now supports standard 4-field headers.
- `src/libascii/sprite.py`: XPM parsing now supports optional `; fps= loop=` metadata.
- `src/libascii/sprite.py`: `from_xpm_file` now opens UTF-8 and accepts `PathLike` paths.
- `src/libascii/sprite.py`: Mirrored color matrices are now cached with flip and frame state.
- `src/libascii/tilemap.py`: Tilemap now validates tileset entries at construction.
- `src/libascii/tilemap.py`: Tilemap now validates hashable tile IDs at construction.
- `src/libascii/tilemap.py`: Tilemap draw now clips row and column loops to the visible grid range.
- `src/libascii/tilemap.py`: Tilemap now copies tileset tuples.
- `src/libascii/tilemap.py`: Tilemap properties now return copied data.

#### Audio and Misc
- `src/libascii/sound.py`: `wait_done` now polls `is_alive()` instead of spawning waiter threads.
- `src/libascii/sound.py`: Blocking `play` now registers non-blocking playback before waiting and returns early when stopped.
- `src/libascii/sound.py`: `stop` is now locked and removes the stopped handle.
- `src/libascii/sound.py`: `stop_all` now clears active handles atomically.
- `src/libascii/sound.py`: Lifecycle operations now prune handles.
- `src/libascii/sound.py`: None arguments now raise `TypeError` consistently.
- `src/libascii/sound.py`: Playback errors now raise `SoundError`.
- `src/libascii/sound.py`: Playback error messages now include a `playsound3` install hint.
- `src/libascii/chars.py`: `_ReadOnlyDict` now blocks `|=` and re-initialization.
- `src/libascii/chars.py`: Inner `CharLib` mappings are now copied and exposed through `MappingProxyType` without a mutable `_CHARLIB` alias.
- `src/libascii/chars.py`: `get_char` now validates category key types.
- `src/libascii/chars.py`: `CharLib` is now typed as a `Mapping`.

#### Demos
- `demos/gameoflife.py`: Rendering now uses a diffed buffer synced to the game grid.
- `demos/gameoflife.py`: Particles are now emitted in display space.
- `demos/gameoflife.py`: Particles are now updated only while unpaused.
- `demos/gameoflife.py`: Pause and cell toggles now use key-down callbacks.
- `demos/gameoflife.py`: Key-down toggle callbacks now run before tick.
- `demos/gameoflife.py`: Neighbor computation now uses a grid snapshot.
- `demos/snake.py`: Direction input now uses a key-down queue.
- `demos/snake.py`: Rendering now uses a diffed buffer synced to the game grid.
- `demos/tetris.py`: Piece type and rotation are now stored with wall and floor kicks.
- `demos/tetris.py`: Colors are now hoisted.
- `demos/tetris.py`: Rendering now uses a diffed buffer synced to the game grid.
- `demos/tetris.py`: Manual refresh was removed after the `Game.run` ordering fix.
- `demos/tetris.py`: Hard drop now binds `space`.
- `demos/tetris.py`: Actions are now processed independently instead of an `elif` chain.

#### Tests
- `tests/test_collision.py`: Updated half-open overlap expectations.
- `tests/test_game.py`: Updated action queries to use `is_pressed`.
- `tests/test_game.py`: Updated context manager lifecycle expectations.
- `tests/test_grid.py`: Updated `set_many` out-of-bounds tests to expect `IndexError`.
- `tests/test_grid.py`: Updated `__setitem__` tests to `(char, color)` values.
- `tests/test_grid.py`: Updated `set_text` clipping tests for left clipping and empty early returns.
- `tests/test_input.py`: Updated composite binding test to use a valid keybinding.
- `tests/test_keymapping.py`: Updated alternative and event expectations to canonical `Return`.
- `tests/test_sound.py`: Updated None argument tests to expect `TypeError`.
- `tests/test_sprite_extra.py`: Updated multi-frame XPM test to the 5-field header.
- `tests/test_sprite_extra.py`: Updated cpp=2 XPM test to expect `ValueError`.
- `tests/test_terminal.py`: Updated color tests to use tty streams.
- `tests/test_terminal.py`: Updated plain output tests to assert no ANSI escapes.
- `tests/test_text.py`: Updated long-word wrap tests for hard splitting.
- `tests/test_tilemap.py`: Updated unhashable tile ID test.

### Removed

#### Core
- `src/libascii/grid.py`: Removed the redundant `_dirty` flag and `_expand_dirty` hook.
- `src/libascii/grid.py`: Removed default `char` values from `set` and `fill`.
- `src/libascii/game.py`: Removed duplicate `action_is_pressed`, `action_was_pressed`, and `action_is_held` aliases.

#### Renderers
- `src/libascii/renderers/tk.py`: Removed the duplicate local `Grid` import from `_empty_grid`.

#### UI
- `src/libascii/collision.py`: Removed the unused `Grid` import.

#### Shapes
- `src/libascii/shapes/ellipse.py`: Removed dead border and cache code.
- `src/libascii/shapes/ellipse.py`: Removed duplicated border resolution.

#### Sprites
- `src/libascii/particle.py`: Removed the duplicated `_update_char()` call.
- `src/libascii/sprite.py`: Removed the unused `TypeVar`.
- `src/libascii/tilemap.py`: Removed the `TypeError` swallow for unhashable tile IDs.

#### Audio and Misc
- `src/libascii/sound.py`: Removed the redundant `stop_active` alias.
- `src/libascii/chars.py`: Removed the `__main__` demo block.
- `src/libascii/chars.py`: Removed obsolete `ELLIPSE_*` keys from `DOTS`.

#### Demos
- `demos/gameoflife.py`: Removed the private `get_char` import.
- `demos/gameoflife.py`: Removed dead constants.
- `demos/snake.py`: Removed the `OPPOSITE` direction table.

### Fixed

#### Core
- `src/libascii/game.py`: Fixed debug overlay clearing order so the bottom grid row is restored.

#### Renderers
- `src/libascii/renderers/terminal.py`: Fixed SGR mouse press and release flags.
- `src/libascii/renderers/terminal.py`: Fixed X10 mouse release and button decoding.
- `src/libascii/renderers/terminal.py`: Fixed split and coalesced input framing.
- `src/libascii/renderers/terminal.py`: Fixed truncation of long input tokens.
- `src/libascii/renderers/terminal.py`: Fixed driver stop dropping the thread reference after a join timeout.
- `src/libascii/renderers/tk.py`: Fixed dynamic binding addition and removal after start.
- `src/libascii/renderers/tk.py`: Fixed overlays not being restored on grid redraw.

#### Input and Keymapping
- `src/libascii/_utils/keymapping.py`: Fixed incorrect keybindings being accepted.
- `src/libascii/_utils/keymapping.py`: Fixed choice groups dropping a preceding key.

#### UI
- `src/libascii/scene.py`: Fixed `clear()` exiting lower scenes twice.
- `src/libascii/scene.py`: Fixed failed hooks leaving orphaned entered scenes or losing stack state.
- `src/libascii/color.py`: Fixed direct and `from_hex` hex shorthand normalizing differently.
- `src/libascii/text.py`: Fixed `draw_text` writing alignment padding as colored cells.
- `src/libascii/text.py`: Fixed `draw_text` erasing untouched cells.
- `src/libascii/text.py`: Fixed negative x `draw_text` work growing unbounded.
- `src/libascii/text.py`: Fixed `wrap` leaving too long words unsplit.

#### Shapes
- `src/libascii/shapes/ellipse.py`: Fixed even-width ellipses collapsing or snapping asymmetrically.
- `src/libascii/shapes/ellipse.py`: Fixed empty style cells being written by ellipses.
- `src/libascii/shapes/rectangle.py`: Fixed empty style cells being written by rectangles.
- `src/libascii/shapes/triangle.py`: Fixed height-1 triangles drawing nothing.
- `src/libascii/shapes/triangle.py`: Fixed even-width triangle weirdness.
- `src/libascii/shapes/triangle.py`: Fixed empty style cells being written by triangles.
- `src/libascii/shapes/rectangle.py`: Fixed width-1 rectangles skipping middle side cells.
- `src/libascii/shapes/rectangle.py`: Fixed rectangle drawing perimeter cells twice.
- `src/libascii/shapes/line.py`: Fixed fractional endpoints hanging the algorithm.

#### Sprites
- `src/libascii/particle.py`: Fixed fade index never rendering the last fade character.
- `src/libascii/particle.py`: Fixed zero-dt updates overwriting the initial character.
- `src/libascii/particle.py`: Fixed dead particles still being drawn.
- `src/libascii/particle.py`: Fixed duplicate positions racing in `ParticleSystem.draw`.
- `src/libascii/sprite.py`: Fixed frame timing dropping frames on floating boundaries.
- `src/libascii/sprite.py`: Fixed XPM parsing failing for space glyphs.
- `src/libascii/sprite.py`: Fixed XPM parsing skipping all-whitespace rows.
- `src/libascii/sprite.py`: Fixed XPM acceptance of cpp greater than 1.
- `src/libascii/sprite.py`: Fixed XPM acceptance of duplicate color keys.
- `src/libascii/sprite.py`: Fixed XPM acceptance of missing colors.
- `src/libascii/sprite.py`: Fixed XPM acceptance of trailing data.
- `src/libascii/sprite.py`: Fixed XPM serialization not detecting conflicting colors across frames.

#### Audio and Misc
- `src/libascii/sound.py`: Fixed `wait_done` swallowing waiter exceptions.
- `src/libascii/sound.py`: Fixed `wait_done` spuriously raising for dead handles.
- `src/libascii/chars.py`: Fixed vertically inverted `PIPE_EXTENDED` corner glyphs.
- `src/libascii/chars.py`: Fixed swapped right and upper three-quarter block glyphs.

#### Demos
- `demos/gameoflife.py`: Fixed initial cell toggle crashing with `IndexError` due to doubled cell width.
- `demos/gameoflife.py`: Fixed cursor drawing only one display column.
- `demos/gameoflife.py`: Fixed camera not following the cursor at initialization.
- `demos/snake.py`: Fixed food spawn hanging when no cells are free.
- `demos/snake.py`: Fixed food spawn excluding the last column.
- `demos/snake.py`: Fixed self-collision treating movement into the vacating tail as game over.
- `demos/snake.py`: Fixed game-over overlay crashing on small boards.
- `demos/tetris.py`: Fixed quit being ignored after game over.
- `demos/tetris.py`: Fixed drop timer not resetting on lock.
- `demos/tetris.py`: Fixed drop timer not resetting on spawn.
- `demos/tetris.py`: Fixed gravity and lock overwriting the board after game over.
- `demos/tetris.py`: Fixed negative-y pieces being accepted and drawn over the top border.
- `demos/tetris.py`: Fixed game-over text padding wiping the board row.



## [0.5.1] - 2026-11-22
### Fixed

- `Game.run()` now wrap the frame loop in `try/finally` calling `self.stop()` so that a callback exception no longer leaves the Tk mainloop running or a terminal in raw mode with the cursor hidden, etc. removed the manual `refresh()` call so `refresh` is called exactly once per frame by the renderer frame loop. added a `threading.Lock` (`_refresh_lock`) serializing concurrent `refresh()` calls (Terminal `InputDriver` thread vs main thread).
- `HeadlessRenderer.tick()`: now calls `update()` so `refresh` (and other frame bindings!) dispatch exactly once per frame instead of twice. removed an incorrect `@override`.
- `SceneManager.push()`/`pop()`/`replace()`/`clear()` now calls `enter()`/`exit()` before mutating the stack, so a failed `enter()`/`exit()` leaves the stack structurally correct instead of a half-entered or lost scene.
- `ActionMap`: all mutation (`key_down`/`key_up`/`tick`/`bind_action`/`unbind_action`/`close`) and read (`is_pressed`/`was_pressed`/`is_held`/etc) paths are now guarded by a `threading.Lock`, eliminating wrong `is_held()` and unreliable `was_pressed()` under access from multiple threads.
- `Grid.set_many_unchecked()`: validates every cell's bounds upfront and raises `IndexError` before writing, so negative coordinates no longer silently corrupt adjacent cells because Python negative indexing.
- `SceneManager.push()`/`pop()`/`replace()`/`clear()` now calls `enter()`/`exit()` before mutating the stack, so a failed `enter()`/`exit()` leaves the stack structurally correct instead of a half-entered or lost scene.
- `ActionMap`: all mutation (`key_down`/`key_up`/`tick`/`bind_action`/`unbind_action`/`close`) and read (`is_pressed`/`was_pressed`/`is_held`/etc) paths are now guarded by a `threading.Lock`, eliminating wrong `is_held()` and unreliable `was_pressed()` under access from multiple threads.
- `Game.run()`: the frame loop is exception-safe (`try/finally` calls `self.stop()`); `refresh` is dispatched exactly once per frame by the renderer frame loop; `TkRenderer.start()` is non-blocking (schedules `_tick` via `root.after()`) and `TkRenderer.update()` pumps `root.update()`; `run()` loop order is `renderer.update()` → `callback()` → `sleep()`.
- `HeadlessRenderer.tick()`: now calls `update()` so `refresh` (and other frame bindings!) dispatch exactly once per frame instead of twice; removed an incorrect `@override`.
- `BindingMixin`: binding registration now deduplicates identical entries and gained `off_key_down`/`off_key_up`/`off_mouse_down`/`off_mouse_up`/`off_frame` detachment methods.
- `Sprite._current_colors()`: mirrors `flip_h`/`flip_v` identically to `_current_chars()`, so flipped colored sprites keep color/char alignment.
- `Grid.blit_rows()`: colorless sprites (`colors=None`) no longer erase underlying cell colors; ragged `chars`/`colors` rows are padded/truncated to the span instead of raising `ValueError` or corrupting grid width.
- `Ellipse`: even-dimension extreme rows are snapped to a single cell so the ellipse spans full height (e.g. `Ellipse(6,6)` draws all 6 rows).
- `Rectangle`: fill is drawn over the full extent first and the border pass skips cells whose resolved border char is empty, so `fill="#"` renders a solid block and an empty border leaves fill showing on edges.
- `TerminalRenderer._render_region()`: applies the camera offset/viewport (clips to the viewport) so an active camera renders the correct area.
- `Grid`: added public `mark_all_dirty()`; `Game.set_camera()` calls it so camera moves force a repaint.
- `input.py`/`base.py`/`game.py`: `key_down()` records `_pressed_frame` only on the press transition (auto-repeat no longer breaks `was_pressed()`/`is_held()`); `_just_pressed` pulse catches intra-frame taps; pressed state is keyed by `(action, key)`; `key_down`/`key_up` ignore unbound names; `unbind_action()` detaches renderer bindings.
- `Grid.dirty_cells()`: returns all cells when `_fully_dirty` (set by `fill()`), restoring the invariant that `dirty` implies `dirty_cells()` is non-empty.
- `Tilemap`: deep-copies `tile_grid` and shallow-copies `tileset` on construction; properties return copies; missing tiles are skipped (transparent passthrough); unhashable `tile_id`s are treated as missing.
- `Sound`: tracks active play_objects and provides `stop_all()`/`stop_active()` (errors from already-exited playback are swallowed), so in-flight sounds can be stopped and play_objects no longer leak.
- `chars`: removed the 5 duplicate/misnamed `ROUNDED_T_UP/DOWN/LEFT/RIGHT`/`ROUNDED_CROSS` entries (they duplicated sharp PIPE_EXTENDED glyphs and LEFT/RIGHT were swapped); genuine `ROUNDED_*_TURN` entries kept.
- `Game`: owns a `scene_manager` (`SceneManager`) exposed as a public attribute with `push_scene`/`pop_scene`/`replace_scene`/`clear_scenes` delegation, driven after the user callback in `run()`.
- `Grid.dirty_color_rows()` now returns a copy of the internal dirty row set instead of the reference.
- `TkRenderer`: renamed misnamed `_FRAME_INTERVAL_MS` to `MS_PER_SECOND`.
- `HeadlessRenderer.stop()`: clears `last_grid`/`last_region` so old grid/region references are released.
- `Camera.visible_rect()`: clamps width/height so right/bottom never exceed world bounds.
- `ActionMap`: added public `reopen()` to reset a closed instance for reuse.
- `TerminalRenderer._InputDriver`: buffers partial escape sequences across reads so split key sequences assemble correctly.
- Shapes (`rectangle`, `ellipse`, `triangle`, `line`): removed unreachable `width==0`/`height==0` guards, dead locals, and redundant assignments; standardized inline bounds checks on `grid.in_bounds()`. Drawing behavior unchanged.
- `Sound`: encapsulated `ps` -> private `_ps`; added `__all__ = ["Sound"]`; `Sound.__init__` validates `path` (str|Path, non-empty); `play(block: bool = False)` forwards `block` and wraps playsound errors with path context; `stop()` swallows `OSError`/`ProcessLookupError` from already-exited playback; `wait_done(play_object, timeout=None)` supports a timeout raising `TimeoutError`; added `close()` / `__enter__` / `__exit__`. `tests/test_sound.py` updated (`sound_module.ps` → `sound_module._ps`).
- `Grid.mark_cells_clean()` now removes old `_dirty_cells_list` items and `_dirty_color_rows` rows without dirty cells.
- `Grid.set_text()` now guards against writing an inverted dirty BB for empty and/or out-of-range text.
- `Grid.set()` skips dirty-marking when char/color are unchanged; validates single-char `char`; removed dead `_expand_dirty` min/max fields.
- `TkRenderer` camera branch uses dirty-region diffing + rebuild-on-offset-change, keeping `_row_cache`/`_color_cache` in sync; `_apply_colors` shadow cache sizes to passed colors' dimensions for sliced grids.
- `TerminalRenderer`: plain mode emits cursor-home `\x1b[H`; `_screen_cleared` reset on `start()`; atexit registered once; non-tty input thread sleeps instead of busy-spinning; `_COLOR_RGB_CACHE` defined above `_color_to_rgb`; 3-digit hex expanded / invalid hex raises `ValueError`; `_row_runs()` clamps `x_start`/`x_end`.
- `_utils/keymapping.py`: deduplicates modifier combinations after each expansion; `[modifier]` skips already-present modifiers; plain-key branch raises `ValueError` when a key follows an already-set key; `MAX_COMBINATIONS` enforced after each pattern/token expansion.
- `text.align()` validates `width > 0` and `mode` at the top; `draw_text()` raises `IndexError` for out-of-bounds `x` as well as `y`.
- `chars.get_char()` widens `name` hint to `str | int`; distinguishes missing category vs missing name; `CharLib` exposed read-only.
- `Color` normalizes hex to lowercase; rejects `bool` RGB components; rejects non-conforming types in `__init__`.
- `Particle.update()` / `ParticleSystem.update()` clamp negative `dt`; death branch applies final fade char; `fade_chars` copied on assignment.
- `Sprite.update()` caps iterations via arithmetic frame advance; `fps` is a property recomputing `_frame_duration`; XPM `to_xpm_string()` computes `cpp` from max cell length and validates single-char cells; `_parse_xpm_frame()` enforces exact row length and raises on unknown cell char; `_build_xpm_color_map()` detects char/color conflicts.
- `Tilemap.draw()` pre-filter documented via `in_bounds_cells` naming; `set_many_unchecked` raises `IndexError` out of bounds (P0).
- `collision.rect_overlap()`/`point_in_rect()`/`grid_cell_overlap()` validate 4-tuple length and non-negative width/height; object branch raises `AttributeError` on missing `x`/`y`/`width`/`height` instead of degrading to a zero-size rect.
- `collision`: `rect_overlap()`, `point_in_rect()`, and `grid_cell_overlap()` reject wrong-length rects and negative width/height; `grid_cell_overlap()` requires `x`/`y`/`width`/`height` on objects instead of defaulting missing attributes to 0.
- `Grid.mark_cells_clean()`: removes cleaned `(x, y)` entries from `_dirty_cells_list` and prunes `_dirty_color_rows` rows with no remaining dirty cells, preventing unbounded growth of stale entries.
- `Grid.set_text()`: guards the dirty-bbox expansion with `x_start <= x_max` so empty/out-of-range text never writes inverted bounds.
- `Grid.set()`: skips dirty-marking entirely when char and color are unchanged, avoiding duplicate `_dirty_cells_list` entries and redundant redraws.
- `Grid`: removed the never-read `_dirty_min_x`/`_dirty_min_y`/`_dirty_max_x`/`_dirty_max_y` slots and all writes to them; `_expand_dirty()` now only sets `_dirty = True`.
- `Grid.set()`: validates `len(char) == 1` and raises `ValueError` otherwise, enforcing the single-glyph contract so rows stay column-aligned.

## [0.5.0] - 2026-11-20

### Added

- `Game.run(callback)` pumps frames at `fps` and calls `refresh()` each frame
- `Game.camera` / `Game.set_camera()`; `Game` accepts `camera: Camera | None` and passes it to `renderer.render`
- `SceneManager.clear()` exits all scenes and empties the stack 
- `Shape.draw(grid, x=0, y=0)` and all shapes accept an optional draw offset
- `draw_text()` accepts a single `str` (split on `"\n"`) in addition to `list[str]`
- `Color.from_hex()` accepts `#RGB` shorthand (e.g. `#f00`) in addition to `#RRGGBB`
- A `TerminalRenderer`
- `ParticleSystem.update()` filters in place instead of reallocing a list.
- `Game.run(callback)` pumps frames at `fps` and calls `refresh()` each frame
- `Game.camera` / `Game.set_camera()`; `Game` accepts `camera: Camera | None` and passes it to `renderer.render`
- `SceneManager.clear()` exits all scenes and empties the stack 
- `Shape.draw(grid, x=0, y=0)` and all shapes accept an optional draw offset
- `draw_text()` accepts a single `str` (split on `"\n"`) in addition to `list[str]`
- `Color.from_hex()` accepts `#RGB` shorthand (e.g. `#f00`) in addition to `#RRGGBB`
- A `TerminalRenderer`
- `ParticleSystem.update()` filters in place instead of reallocing a list.
- `Renderer.update()` non-blocking frame pump on `Renderer` ABC

### Changed

- `ParticleSystem.update()` filters dead particles in place
- `Sprite` caches mirrored frames; invalidates on flip/frame change
- `Sprite.from_xpm_string()` validates input
- `Triangle.draw()` batches cells into a single `set_many_unchecked` call
- `Ellipse.draw()` hoists lookups out of the cell loop and caches intervals
- `Ellipse`/`Rectangle`/`Line`/`Triangle` apply the `x`/`y` draw offset
- `StyledShape.fill_color`/`border_color` default to `None` instead of `Color("")`
- `TerminalRenderer._row_runs` compares colors by value (`==`) not identity (`is`)
- Terminal input thread `select` timeout is tied to the remaining frame interval
- `TerminalRenderer.start()` no longer blocks joining the input thread
- `wrap()` builds lines with a word list + `" ".join()` and uses `str.split()`
- `align()` truncates lines longer than `width` to exactly `width` columns
- `wrap("", width)` still returns `[]`; `wrap(text, width)` with `width <= 0` raises `ValueError`
- `SceneManager.replace()` raises `IndexError` on an empty stack, matching `pop()`
- `Camera.follow()` centers using `(viewport - 1) // 2` (API-28)
- `__all__` and `_IMPORT_MAP` are generated from a single source
- Lazy `__getattr__` caches resolved attributes on the module
- `Grid._dirty_cells` replaced with a 2D dirty-flag array + counts (`_dirty_flags` and `_dirty_count`), eliminating the overhead of per-cell tuples
- `Grid.content`/`Grid.colors` return `tuple(tuple(...))` views instead of raw lists, stopping external mutation bypassing dirty tracking.
- `Grid.mark_cells_clean()` no longer iterates all dirty cells to recompute a bounding box. bbox fields are removed entirely.
- `CharLib.get_char()` raises `ValueError` (not `KeyError`) for unknown category/name
- `import libascii` does not import tkinter or playsound3
- `Grid.dirty_region()` replaced with `Grid.dirty_regions()` returning per-row dirty rectangles; `Game.refresh()` renders each separately so scattered cells no longer force the whole grid to be redrawn.
- `_InputDriver` no longer holds a `TerminalRenderer` reference; frame/key/mouse bindings are now injected.
- Terminal setup/restore exceptions narrowed. Terminal state restored via `atexit`/`finally`.
- Terminal `_NAMED_COLORS` bright variants use distinct RGB values instead of duplicating normal colors.
- `StyledShape._border_char` uses `left`/`right` boundary params. `Triangle` no longer overrides semantics.
- `Tilemap.tile_grid`/`tileset` encapsulated behind read-only properties.
- `expand_keybinding`/`keybinding_to_events`: `{a,b}` choices emit separate key combos (not modifiers). Unknown `[modifier]` validated. The combination count is capped at 64.
- `Game.refresh()` renders the debug line as a separate region instead of folding it into dirty tracking.
- `sound.py` reduced `cast()` usage.
- Magic numbers replaced with named constants: `_FRAME_INTERVAL_MS` (tk), `_ELLIPSE_EPSILON` (ellipse), `_MAX_READ_BYTES` (terminal).
- `TkRenderer.start()` no longer blocks on `root.mainloop()`; returns immediately after scheduling `_tick` via `root.after()`
- `Game.run()` drives the frame loop calling `renderer.update()` each frame; previously unreachable with the default `TkRenderer`
- `Game.start()`/`stop()` are non-blocking; `with Game(...) as game:` no longer blocks with `TkRenderer`
- `Game.refresh()` is now called automatically each frame by the renderer frame loop, so that `start()`/`stop()`,  along with `with Game(...) as game:` render without needing a manual call to `refresh()`
- `Renderer`/`BindingMixin` moved to `src/libascii/_renderers/base.py`; `renderers/__init__.py` lazy-loads concrete renderers via `__getattr__` so `import libascii.renderers` does not import `tkinter`
- `TkRenderer` imported lazily inside `Game.__init__` only when no renderer is provided
- `Grid._expand_dirty(x0, y0, x1, y1)` now tracks a dirty bounding box instead of being a no-op
- `Grid.mark_clean()` resets dirty flags in-place instead of reallocating the `width × height` 2D list each frame
- `Grid.fill()` resets dirty flags in-place and `_dirty_count = 0` before marking fully dirty
- `Grid.mark_clean()` resets only cells dirtied since the last clean instead of scanning the whole grid.
- `Grid.dirty_cells()` now builds its frozenset from the dirty-cell list (O(n dirty cells)) instead of scanning the whole grid (O(w×h)).
- `Grid.dirty_regions()` groups dirty rows with overlapping x- into multiple rectangles instead of one, so scattered cells no longer force to redraw the whole grid.
- `TkRenderer._apply_colors()` skips rows that were not wiped or had a color change, avoiding scanning all cells when colors are unchanged.
- `ParticleSystem.update()` now compacts dead particles in place with a write index, avoiding a list allocation on every frame with particle deaths.
- `Grid.mark_cells_clean()` resets `_fully_dirty` and bounding box when dirty count reaches zero
- `Game.refresh()` calls `grid.mark_clean()` when `dirty_regions()` returns empty but the grid is dirty, preventing a stuck-dirty state
- `set_text()` raises `IndexError` for out-of-bounds `x` as well as `y`, matching `set`/`get` (previously clipped `x` silently)
- `__setitem__()` accepts `(x, y, char, color)` tuples matching `set_many()` (previously `(char, color)`)
- `Line.color` defaults to `None` instead of `Color("")`, matching other shapes
- Fixed `Rectangle.draw()` so that the border-character selection is handled by `StyledShape._border_char()`
- `TerminalRenderer.render()` applies `camera` offset/viewport in `_render_full()`, matching `TkRenderer`
- `TerminalRenderer.on_key_down()`/`on_key_up()` expand keybindings via `expand_keybinding()` so everything work identically across renderers
- `TerminalRenderer._dispatch_key()`/`_dispatch_mouse()` no longer swallow exceptions (as per the Zen of Python)
- `draw_text()` raises `IndexError` for out-of-bounds `y`, to match `set_text()`
- `Grid.fill()` skips dirty marking when the grid is the same as the fill char/color. Also added `force` parameter to force a redraw.
- `TerminalRenderer._hide_cursor()`/`_show_cursor()` no longer swallow all `Exception`s. Changed to`OSError`.
- `Game.unbind_action(name)` added to remove a action binding.
- `Game.is_pressed()`/`was_pressed()`/`is_held()` added to align with `ActionMap`, alongside with `action_is_pressed()`/`action_was_pressed()`/`action_is_held()` as aliases.

### Fixed

- `Game.run()` loop unreachable with default `TkRenderer` (blocked on `mainloop()`)
- Stuck-dirty state when `dirty_regions()` returned `[]` while `grid.dirty` was `True`
- Import-light guarantee: `import libascii` no longer imports `tkinter` or `playsound3`
- `TerminalRenderer.start()` no longer blocks indefinitely
- `TerminalRenderer.start()` no longer renders an empty grid.
- `demos/tetris.py`: `run()` now keeps the program alive with a loop.
- `TkRenderer.render()` rebuilds the widget's line structure (aka newlines between rows) when the row cache length changes, to fix a collapsed one-line widget that made `clear()`/`draw()` frames to pile everything onto the first row.

## [0.4.0] - 2026-11-08

### Added

- A particle system
- Collision system
- A stack-based `Scene`  system for creating, managing, and enter/exiting scenes
- More tests
- Text utils in `text.py`
- `font_size` pram in `Game` for controlling font size

### Changed

- Some dict keys in `libascii.chars` have been renamed (`BLACK` to `FILLED` and all `WHITE` to `OUTLINE`) to better fit now the grid is colored.

### [0.3.0] - 2026-11-07

### Added

- Tests
- A `_show_debug` flag to show debug info
- A `Camera` class; for only displaying a small part ("viewport") of the whole grid
- A `Spite` class for creating sprites, includes serialize and deserialize from a XPM-like format.
- A `Tilemap` class for creating a tilesets and tilemaps for displaying on the grid
- A `ActionMap` class for better and cleaner binding of keys

### Changed

- Lots of optimization, including dirty flag on grid to prevent unnecessary rendering

## [0.2.2] - 2026-11-07

### Fixed

- `TkRender` now no longer bubble key presses

## [0.2.1] - 2026-11-07

### Changed

- `Game` is now backend-agnostic: rendering is handled by a `Renderer`
  (`libascii._renderers.Renderer`). `TkRenderer` (using tkinter) is the default. a
  `HeadlessRenderer` is used for tests.
- `Game` callbacks receive Python arguments (key `str`, cell `(x, y)`)
  instead of `tk.Event` objects.
- `Game` is now a context manager(`with Game(...) as game:`).
- `Game.fps` is validated to be positive; `Renderer.set_fps` validates too.
- `Grid.set`/`Grid.get` now raise `IndexError` when out of bounds. added
  `__getitem__`/`__setitem__` and `__repr__`. `content`/`colors`
  are exposed via read-only properties.
- `Grid`, `Rectangle`, `Ellipse`, `Triangle` reject negative width/height.
- `Color` now has `__eq__`, `__hash__`, and `__repr__`.
- `Rectangle`, `Ellipse`, `Triangle` share a `StyledShape` base class; mutable
  `Color("")` defaults replaced with `None` in `__init__`.
- `Sound.from_wav` removed (constructor already accepts a path).
- `chars.get_char(category, name)` added as a typed accessor for `CharLib`.
- `__init__.py` simplified: removed redundant `@overload` declarations;
  added `__all__`.

## [0.2.0] - 2026-11-07

> [!WARNING] I wiped my work and accidentally published 0.2.0. Please use 0.2.1

### Changed

- `Game` is now backend-agnostic: rendering is handled by a `Renderer`
  (`libascii._renderers.Renderer`). `TkRenderer` (using tkinter) is the default. a
  `HeadlessRenderer` is used for tests.
- `Game` callbacks receive Python arguments (key `str`, cell `(x, y)`)
  instead of `tk.Event` objects.
- `Game` is now a context manager(`with Game(...) as game:`).
- `Game.fps` is validated to be positive; `Renderer.set_fps` validates too.
- `Grid.set`/`Grid.get` now raise `IndexError` when out of bounds. added
  `__getitem__`/`__setitem__` and `__repr__`. `content`/`colors`
  are exposed via read-only properties.
- `Grid`, `Rectangle`, `Ellipse`, `Triangle` reject negative width/height.
- `Color` now has `__eq__`, `__hash__`, and `__repr__`.
- `Rectangle`, `Ellipse`, `Triangle` share a `StyledShape` base class; mutable
  `Color("")` defaults replaced with `None` in `__init__`.
- `Sound.from_wav` removed (constructor already accepts a path).
- `chars.get_char(category, name)` added as a typed accessor for `CharLib`.
- `__init__.py` simplified: removed redundant `@overload` declarations;
  added `__all__`.

## [0.1.1] - 2026-11-06

## Added

- Added README

### Fixed

- Bumped deps
- Fixed leftover "asciilib" from rename

## [0.1.0] - 2026-11-06

### Added

The base and core package `libascii`

- `src/libascii` - package root
  - `libascii.__init__` - a `__init__.py` file containing a lazy loader.
  - `libascii.chars` - A library of ASCII and Unicode characters to use.
  - `libascii.color` - A `Color` class for defining colors for the rest of the package.
  - `libascii.game` - the basic `Game` class for creating a game.
  - `libascii.grid` - Bare `Grid` class representing the `Game` grid.
  - `libascii.sound` - A `Sound` class which acts as a wrapper around `simpleaudio`.
    - `libascii.shapes` - Shapes to draw on the `Game` canvas
      - `libascii.shapes.__init__.py` - Re-exporting various shape classes from different files.
      - `libascii.shapes.ellipse` - Ellipses
      - `libascii.shapes.rectangle` - Rectangles
      - `libascii.shapes.shape` - Base shape class
      - `libascii.shapes.triangle` - Triangles
