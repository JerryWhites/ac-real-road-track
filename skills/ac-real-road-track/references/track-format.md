# Track folder format: Assetto Corsa track folder, point-to-point (A-to-B), single layout

Research only, read from an AC install (read-only, nothing modified).
Tags: **[LOCAL]** = read from the install, **[WEB]** = from a linked source, **[INFER]** = my deduction, **[UNVERIFIED]** = recall or forum claim, test it.

Worked examples in the install (all hold `AC_AB_START_L`):
- `content\tracks\IriPass\` (`Downhill.kn5`, `Uphill.kn5`). Real P2P ("run": "Point to Point"), 2 layouts, full file set, 7 km. **Best reference.**
- `content\tracks\Jested_winter\`. P2P-style mod, single layout at root, **empty `ai\` folder**, no `AC_START_n`.
- `content\tracks\magione\`. Vanilla Kunos single-layout circuit (root `ai\ data\ ui\ map.png models.ini`), shows the vanilla layout and `AC_TIME_n`.

---
## 1. Folder structure (single layout)

Single-layout layout, taken from vanilla `magione` and from `Jested_winter` [LOCAL]:

```
content\tracks\<id>\
  <id>.kn5                 MANDATORY (the mesh + all AC_* dummies)
  models.ini               recommended (vanilla magione has it)
  ai\fast_lane.ai          see section 4
  ai\pit_lane.ai           see section 4
  data\surfaces.ini        strongly recommended
  data\map.ini             needed for the in-game map
  data\cameras.ini         optional
  data\groove.ini  lighting.ini  audio_sources.ini  crew.ini  overlays.ini   optional
  extension\ext_config.ini optional (CSP)
  map.png                  needed for the in-game map
  ui\ui_track.json         needed for CM/launcher
  ui\preview.png           needed for CM/launcher
  ui\outline.png           needed for CM/launcher
  skins\                   optional (road/skin variants, `ks_*` have them)
```
Multi-layout tracks instead use `models_<layout>.ini`, `<layout>\data`, `<layout>\ai`, `<layout>\map.png` and `ui\<layout>\*` (IriPass, Vallelunga) [LOCAL]. We do not need that. Layout name must not be mixed into the single-layout tree.

`models.ini` quoted from `magione\models.ini` [LOCAL] (one `[MODEL_n]` per kn5; ours has one):
```
[MODEL_0]
FILE=magione.kn5
POSITION=0,0,0
ROTATION=0,0,0
```
**[UNVERIFIED]** whether a missing `models.ini` falls back to `<id>.kn5` by folder name. Don't risk it, ship `models.ini`.

### ui\ui_track.json
Vanilla `magione\ui\ui_track.json` [LOCAL] (all 8 vanilla fields):
```json
{
	"name": "Magione",
	"description": "Autodromo di Umbria",
	"tags" : ["circuit","original","drift","Italy"],
	"geotags": ["lat", "lon"],
	"country": "Italy",
	"city": "Magione",
	"length": "2507",
	"width": "11",
	"pitboxes": "18",
	"run": "clockwise"
}
```
IriPass downhill (P2P, adds author/version/year/url) [LOCAL]:
```json
"length": "7000 Meters", "width": "2000 Meters", "pitboxes": "15", "run": "Point to Point",
"author": "Averdrian(Vortek)", "version": "v1.0", "year": 2021, "url": null,
"geotags": ["lat","lon"], "country": "Japan", "city": null
```
Jested_winter uses real geotags `["50° 44′ 03″ N", "14° 58′ 00″ E"]`, `"length": "15km"`, `"run": "counter-clockwise"`, plus `author`, `version`, `year`, `url` [LOCAL].

Field meanings ([hagn99 wiki](https://www.sites.google.com/site/hagn99/assettocorsa/modding/tracks/ui/ui_track-json), old fan wiki [WEB]):
| field | meaning | needed? |
|---|---|---|
| name | visible name | yes |
| description | hover text (HTML `<br>` ok, Jested uses it) | optional |
| tags | category filter | optional |
| geotags | "Unknown. Maybe used in a later version to show the location" [WEB]. Vanilla ships the literal placeholders `["lat","lon"]`; real values (Jested's, below) are accepted by CM (Jested) | optional |
| country, city | filter | optional |
| length | free string ("7000 Meters", "15km", "2507"). **Display only**, nothing computes from it | yes (display) |
| width | free string | optional |
| pitboxes | string; "Count of available pitboxes. Sets limit for AI selection" [WEB] | yes, **set = number of `AC_PIT_n`** |
| run | hover text. Use `"Point to Point"`. Forum: rally tracks put `"run": "point-to-point"` and a `rally` tag ([post](https://assettocorsamods.net/goto/post?id=16615)) | yes (display) |
| author/version/year/url | CM shows them | optional |

Required vs not: no source documents any field as hard-required. All installed tracks carry at least name/tags/country/city/length/width/pitboxes/run, so ship all. I found nothing saying a missing field crashes.

### Images [LOCAL, `file` on installed PNGs]
| file | vanilla | mods |
|---|---|---|
| `ui\preview.png` | 355x200 RGB (magione, vallelunga) | 1920x1080 (IriPass), 3840x2160 (Jested). CM scales. Use 1920x1080 |
| `ui\outline.png` | 365x192 RGBA, white line art on transparent | IriPass ships **10x10** RGBA (placeholder, works), so size is not critical. Use 365x192 |
| `map.png` | RGBA, 1 px = 1 m at SCALE_FACTOR=1, size == `WIDTH`x`HEIGHT` of `map.ini` (magione 342x861; Jested 3448x1632; Iri 1587x739) | |
Missing preview/outline: CM shows blank images; no crash reported **[UNVERIFIED]**.

### data\*
- `surfaces.ini`: see section 3. If absent the game logs `WARNING: Surface definition file %S not found` (string in `acs.exe` [LOCAL]), so falling back to `system\data\surfaces.ini` is implied, not a crash. Ship it anyway.
- `map.ini`: section 5.
- `cameras.ini` (TV cams, header `VERSION=3`, `CAMERA_COUNT=n`, `[CAMERA_n]` with `POSITION FORWARD UP MIN_FOV MAX_FOV IN_POINT OUT_POINT SPLINE ...`; `IN_POINT/OUT_POINT` are spline positions 0..1 where the camera is active) [LOCAL: IriPass has 55]. Also `cameras_start.ini`, `cameras_1.ini` (named sets, `SET_NAME=`). `acs.exe` has the strings `/data/cameras.ini` and `/data/cameras_`. **Optional**: Jested_winter has no `cameras.ini` at all (and no `ai` content), and ships. **[UNVERIFIED]** how replay/TV camera behaves with none (free camera still works).
- `groove.ini`: tyre rubber-in. Minimal valid file (IriPass) [LOCAL]: `[HEADER]` / `GROOVES_NUMBER=0`. Optional.
- `lighting.ini` (IriPass) [LOCAL]: `[LIGHTING]` `SUN_PITCH_ANGLE=45` `SUN_HEADING_ANGLE=200`. Optional (CSP weather overrides sun anyway).
- `audio_sources.ini`: `[REVERB_n] ENABLED NODE=<dummy name> MINDISTANCE MAXDISTANCE PRESET=CUSTOM DECAY_TIME ...`; `NODE` points at a kn5 dummy such as `AC_AUDIO_AMBIENT`. Optional; omit.
- `crew.ini` (`[HEADER]` `SIDE=1` = pit crew side, 1 left / -1 right) and `overlays.ini` (`[MAIN] OVERLAYS_COUNT`, `[CHECKPOINT_n] WORLD_POSITION OFFSET WIDTH HEIGHT ORIENTATION`, checkpoint billboard; `acs.exe` has `texture/checkpoint.png`). Optional.

---
## 2. Named dummies (nodes in `<id>.kn5`)

Engine-known strings found in `acs.exe` as UTF-16 [LOCAL]: `AC_AB_START_L, AC_AB_START_R, AC_AB_FINISH_L, AC_AB_FINISH_R, AC_OPEN_FINISH_L, AC_OPEN_FINISH_R, AC_TIME_ (prefix), AC_AUDIO_, AC_CREW_, AC_POBJECT`. `AC_START_n / AC_PIT_n / AC_HOTLAP_START_n` are built with a number at runtime, so not visible as strings, but present in every installed kn5.

| dummy | role | for us |
|---|---|---|
| `AC_AB_START_L`, `AC_AB_START_R` | **start timing gate**: left and right end of a line across the road. Lap/run timer starts when the car crosses the segment L-R | **yes, 1 pair** |
| `AC_AB_FINISH_L`, `AC_AB_FINISH_R` | **finish gate**, same idea | **yes, 1 pair** |
| `AC_TIME_n_L/R` (n = 0,1,2...) | circuit timing: gate 0 is the S/F line, 1.. are sector splits. On P2P use only for **intermediate splits** ([post by luchian](https://www.assettocorsamods.net/goto/post?id=7999): "If you want intermediate times, you need to set AC_TIME_0_L/R, somewhere on the way (e.g. at half distance)"; extra gates: "just increment the number (always start from 0, for the first one)") | optional. Do not put TIME_0 on the start line next to AB_START |
| `AC_OPEN_FINISH_L/R` | open finish used by the Kunos drag strip (counts from where you start) | no |
| `AC_START_n` (n from 0) | race grid slots. `AC_START_0` = pole. Used for Race/Qualify standing start | **yes**, at least 1; IriPass has 5, vanilla magione 18 |
| `AC_PIT_n` (n from 0) | pit boxes. **Practice, Hotlap and Time Attack spawn in `AC_PIT_n`**. Count = `pitboxes` in ui_track.json | **yes**, at least 1; IriPass 15, Jested 12, magione 18 |
| `AC_HOTLAP_START_0` | where a car appears in Hotlap-type starts (flying/rolling start). Jested and magione have it, IriPass has **none** and ships | **yes, 1** (cheap insurance) |
| `AC_AUDIO_*`, `AC_CREW_n_*` | reverb zones, pit crew models | no |

Quotes: "At the start, you need AC_AB_START_L/R", "At the finish, you need AC_AB_FINISH_L/R." (luchian, [thread](https://www.assettocorsamods.net/goto/post?id=7999)). A-to-B start and finish may even share a place: "On routes from A to B you can have them in the same place" (Won, [thread](https://assettocorsamods.net/goto/post?id=16615)). Hillclimb/reverse: swap L and R / renumber TIME gates.

### Exact geometry from the installed examples [LOCAL, parsed from `Downhill.kn5`]
I parsed the dummy nodes (kn5 node = int type=1 (dummy), name, int childCount, byte active, 16 floats row-major matrix; translation = floats 12..14). Values are the node-local matrix (IriPass dummies sit under a parent, so world y differs: AI line y=-7.2 vs dummy y=+4.72 at the same x,z. **Put ours directly under the root with identity parent**).

```
AC_START_0     pos 212.72  4.72   99.74   row0 (-1,0,0)  row1 (0,1,0)  row2 (0,0,-1)
AC_START_1..4  x=212.72, z = 105.80 / 111.86 / 117.92 / 123.98  (6.06 m apart, same x, same orientation)
AC_AB_START_L  pos 208.07  4.72   74.04    AC_AB_START_R pos 219.61 4.72 74.04   (gate width 11.54 m, 25.7 m ahead of START_0)
AC_AB_FINISH_L pos 1491.56 -383.59 -444.09  AC_AB_FINISH_R pos 1483.40 -383.59 -435.93  row0 (.71,0,-.71) row2 (.71,0,.71)
AC_PIT_0       pos 219.03  4.72  133.45  (same orientation; pits every ~5.7 m, 2 columns x=219.03 and x=212.75)
AI line (fast_lane.ai): starts (212.72,-7.20,99.61)  ends (1547.69,-396.56,-379.04), i.e. the line runs ~86 m PAST the finish gate.
```
**Forward axis**: the car faces the **dummy's local +Z = third matrix row (row2)**, local +Y = up. Proof: AC_START_0 row2 = (0,0,-1); the grid is stacked at increasing z (99.7 -> 124.0) behind the start gate at z=74, so cars drive toward -z. At the finish row2=(+.71,0,+.71) and the gate-normal agrees with the travel direction (start -> finish). Jested_winter agrees (START_L/R, FINISH, HOTLAP_START all have row2=(-.74,0,-.67), line start->finish).
**Left/Right**: for forward f=(fx,fz) in the xz plane and d = R - L, `fx*dz - fz*dx = +1` on all four gates in both tracks, i.e. R is on the driver's right when looking along +Z with y up in the file's own coordinates. For the start gate above: L at x=208 (smaller x), R at x=219.6, car facing -z. **[INFER]** swapped L/R would make the timer miss or count the wrong crossing direction: verify in game.

Dummy orientation only matters for L/R spawns (AC_START/PIT/HOTLAP) and gate direction; for the timing gates only the two positions are used **[INFER]**.

How many: P2P minimum = 1 AB_START pair + 1 AB_FINISH pair + 1 AC_START + >=1 AC_PIT (+1 HOTLAP_START). Jested_winter has **no `AC_START_n` at all** and works (Practice spawns in pits), only 1 `AC_AB_START_L/R`... (it contains START_L, START_R, FINISH_L, FINISH_R, HOTLAP_START_0, PIT_0..11).

Practical numbers for ours: put gates ~10-12 m wide across the carriageway, AB_START ~25 m ahead of AC_START_0 (as in IriPass), grid slots 6 m apart behind it, pits 5.7 m apart, AI/centerline continuing a few dozen metres beyond the finish gate. Finish must be **after** the start gate along the route ("you must set finish line a bit before the actual start-objects" only matters if start and finish coincide; [thread](https://assettocorsamods.net/goto/post?id=16615)). Superstage developer: "timing features on point-to-point tracks are not great; many timing apps will malfunction" ([overtake.gg listing](https://overtake.gg/downloads/short-point-to-point-testing-track.59454), 403 for the bot, quoted from search snippet **[UNVERIFIED]**).

---
## 3. Physics surfaces

### Mesh naming rule
A kn5 mesh becomes a driveable/collidable physics object when its **name = `<digits><SURFACE_KEY><anything>`** (key is matched at the start after the digits). Seen in installed kn5 [LOCAL grep]:
- Jested_winter: `1ROAD`, `1ROAD.001`, `1ROAD.300`, `1WALL`, `1WALL_J`
- IriPass: `1WALL_SignZigzag_016`, `1WALL_lamp_042`
- Vallelunga (vanilla): `02ROAD001`, `14ROAD001`, `19ROAD004`, `19SAND`, `01PITS`, `05WALL010`: **1 or 2 digits both occur**; what the number means is not documented anywhere I found (Kunos uses it to group objects), so use `1` consistently.
- `WALL` is **not** in the system surfaces.ini: it is a special key for collision-only (no road surface) geometry used throughout. **[INFER]**
- Sources: "the road or pits or grass or ... has to have a number in front of its name: 1PIT_xxx, 2ROAD_xxx, 1ROAD_xxx" ([overtake.gg](https://www.overtake.gg/threads/pit-lane-and-crazy-ai.175179/), via search snippet); "In order to set a specific mesh to act as a physical surface you have to use one surface type keyword in its name" ([hagn99](https://www.sites.google.com/site/hagn99/assettocorsa/modding/tracks/data/surfaces-ini)).
- Mesh without a matching name = visual only, **no collision** (cars fall through). Name with a digit prefix but unknown key makes the game log `ERROR: SURFACE NOT FOUND FOR OBJECT:%S CAN BE: ...` and `ERROR: Mesh ... CAN BE: ...` (strings in `acs.exe` [LOCAL]; a "not game breaking" log line per a moderator, [assettocorsamods](https://www.assettocorsamods.net/threads/tutorial-build-your-first-track-basic-guide.1113/)).
- **Limit**: "Keep phys meshes lower than 25000 verts ... not the 65000 limit - otherwise there will be holes" (forum, [UNVERIFIED]). Split the road into chunks `1ROAD_000`, `1ROAD_001`... (as Jested does: `1ROAD.001..300`), <=~20k verts each. Also "AC doesn't like objects that aren't scaled at 100%": bake transforms. Don't give two meshes the same name (duplicate names reported to make the car sink).
- Materials have no effect on physics ("Materials have NO effect on the physics" [WEB]).

### Default keys: `system\data\surfaces.ini` [LOCAL, complete file]
```
[SURFACE_0]  KEY=ROAD   FRICTION=1    DAMPING=0   WAV=          WAV_PITCH=0   FF_EFFECT=NULL DIRT_ADDITIVE=0 BLACK_FLAG_TIME=0 IS_VALID_TRACK=1 SIN_HEIGHT=0    SIN_LENGTH=0   IS_PITLANE=0 VIBRATION_GAIN=0   VIBRATION_LENGTH=0
[SURFACE_1]  KEY=GRASS  FRICTION=0.6  DAMPING=0   WAV=grass.wav WAV_PITCH=0   FF_EFFECT=NULL DIRT_ADDITIVE=1 BLACK_FLAG_TIME=0 IS_VALID_TRACK=0 SIN_HEIGHT=0.03 SIN_LENGTH=0.5 IS_PITLANE=0 VIBRATION_GAIN=0.2 VIBRATION_LENGTH=0.6
[SURFACE_2]  KEY=KERB   FRICTION=0.92 DAMPING=0   WAV=kerb.wav  WAV_PITCH=1.3 FF_EFFECT=1    DIRT_ADDITIVE=0 BLACK_FLAG_TIME=0 IS_VALID_TRACK=1 SIN_HEIGHT=0    SIN_LENGTH=0   IS_PITLANE=0 VIBRATION_GAIN=1.0 VIBRATION_LENGTH=1.5
[SURFACE_3]  KEY=SAND   FRICTION=0.8  DAMPING=0.1 WAV=sand.wav  WAV_PITCH=0   FF_EFFECT=0    DIRT_ADDITIVE=1 BLACK_FLAG_TIME=0 IS_VALID_TRACK=0 SIN_HEIGHT=0.04 SIN_LENGTH=0.5 IS_PITLANE=0 VIBRATION_GAIN=0.2 VIBRATION_LENGTH=0.3
```
(one key per line in the real file; condensed here.)

### Track override: `<track>\data\surfaces.ini`
A track defines its **own full list** of `[SURFACE_n]` blocks (n = 0,1,2... consecutive); the `KEY` is what mesh names reference. Keys are free: installed tracks use `ROAD GRASS KERB SAND GRAVEL CONCRETE CURB OUT PITS PIT CARPET PAINT DIRT ASPHALT TERRAIN RUMBLE ...` (count over installed tracks [LOCAL]). Jested_winter defines `ROAD(0.75) RUMBLE TERRAIN GRAVEL` only, so a track need not redefine the system four **[INFER]**. Whether track keys merge with or replace the system file is **[UNVERIFIED]**: define every key you use in ours.

IriPass `downhill\data\surfaces.ini` [LOCAL], a good minimal template: ROAD `FRICTION=0.97`, `GRASS FRICTION=0.8 WAV=grass.wav WAV_PITCH=1.3 FF_EFFECT=1 IS_VALID_TRACK=0 VIBRATION_GAIN=0.1 VIBRATION_LENGTH=0.2`, `GRAVEL FRICTION=0.96 DIRT_ADDITIVE=0.05`.
Jested ROAD+bumps-free values: `FRICTION=0.75 ... SIN_HEIGHT=0 SIN_LENGTH=0` (low-grip touge); TERRAIN: `FRICTION=0.6 DAMPING=0.04 WAV=grass.wav FF_EFFECT=1 DIRT_ADDITIVE=1 IS_VALID_TRACK=0 BLACK_FLAG_TIME=10 SIN_HEIGHT=0.03 SIN_LENGTH=0.5 VIBRATION_GAIN=0.2 VIBRATION_LENGTH=0.6`.

### Every key
From [hagn99 surfaces.ini page](https://www.sites.google.com/site/hagn99/assettocorsa/modding/tracks/data/surfaces-ini) quoted, + observations:
| key | meaning | asphalt (typical) | grass (typical) |
|---|---|---|---|
| KEY | "name of the surface. Objects use surfaces by this name" | ROAD | GRASS |
| FRICTION | grip multiplier on the tyre model (1 = full) | 0.97-1.0 (Jested 0.75 = wet-ish) | 0.6-0.8 |
| DAMPING | "slow down factor" (rolling drag) | 0 | 0 (0.04 Jested) |
| WAV | sound while touching, from the AC sfx surface set | empty | grass.wav |
| WAV_PITCH | "scales how fast the sound is played" | 0 | 0-1.3 |
| FF_EFFECT | force-feedback effect id (`NULL` none; 1 = used on grass/kerb). hagn99: "unknown" | NULL | NULL or 1 |
| DIRT_ADDITIVE | "marks the surface as dirty": amount of dirt put on tyres; 0..1. CSP also uses >=0.7 as a gravel/SurfacesFX trigger | 0 | 1 |
| IS_VALID_TRACK | "valid track. Invalid surfaces will trigger the penalty system" 1/0 | 1 | 0 |
| BLACK_FLAG_TIME | seconds off-valid before black flag (0 = never). hagn99: "unknown" | 0 | 0 (Jested 10) |
| SIN_HEIGHT | "simulates a bumpy road. This defines the height of the bumps in meters" | 0 | 0.03 |
| SIN_LENGTH | bump frequency: "1 = 1 meter, 2 = 0.5 meter, 0.5 = 2 meter" | 0 | 0.5 |
| IS_PITLANE | "marks the surface as a pitlane and activates the limiter" | 0 (1 for `PITS`) | 0 |
| VIBRATION_GAIN / VIBRATION_LENGTH | FFB/camera vibration amplitude and period (hagn99 "unknown") | 0 / 0 | 0.1-0.2 / 0.2-0.6 |

Missing keys (Jested ROAD omits `WAV=`): accepted. Bump forum advice: "wave amplitude y = H*sin(L*x)", it is uniform "no direction, applied as you drive along", start "around 0.005 for height and 0.1 for length" (Mitch9), "when sunken too deep, you have set sin_height too high", try 0.0025 (fughettaboutit) ([thread](https://assettocorsamods.net/goto/post?id=20665)).

### CSP: Perlin noise / road roughness
[CSP "Tracks - Surface tweaks"](https://github.com/ac-custom-shaders-patch/acc-extension-config/wiki/Tracks-%E2%80%93-Surface-tweaks) (also [cup.acstuff.club mirror](https://cup.acstuff.club/docs/csp/tracks/surface-tweaks)): "Along with regular surface properties, such as `FRICTION` or `DAMPING`, there are now some extra ones added by CSP." Keys go **inside the same `[SURFACE_n]` blocks of the track's `data\surfaces.ini`** (the page doesn't name the file; the SIN keys it extends live there, and `_EXT_` keys are not in any ext_config template in `extension\config`) **[INFER]**.
- `_EXT_PERLIN_NOISE`: "set to 0 to make sure sine noise will be used despite CSP settings"; `1` replaces sine with Perlin noise; `SIN_HEIGHT` and `SIN_LENGTH` are still used, now for the Perlin noise.
- `_EXT_PERLIN_OCTAVES`: number of octaves, 1..10.
- `_EXT_PERLIN_PERSISTENCE`: amplitude multiplier for following octaves.
- `_EXT_SURFACE_TYPE` (`EXTRATURF GRASS GRAVEL KERB OLD SAND ICE SNOW`), `_EXT_SURFACE_TYPE_MODIFIER` (`LOOSE REGULAR FIRM`): SurfacesFX particles/sound. Without it SurfacesFX auto-gravel needs `DIRT_ADDITIVE >= 0.7` (or >=0.3 with FRICTION<0.9 / grass/gravel/sand wav).
Starting block for rough asphalt (**my values, untested**, `_EXT_` default is up to the CSP user setting so set it explicitly):
```
[SURFACE_0]
KEY=ROAD
FRICTION=0.97
DAMPING=0
WAV=
WAV_PITCH=0
FF_EFFECT=NULL
DIRT_ADDITIVE=0
IS_VALID_TRACK=1
BLACK_FLAG_TIME=0
SIN_HEIGHT=0.004
SIN_LENGTH=0.5
IS_PITLANE=0
VIBRATION_GAIN=0
VIBRATION_LENGTH=0
_EXT_PERLIN_NOISE=1
_EXT_PERLIN_OCTAVES=3
_EXT_PERLIN_PERSISTENCE=0.5
```
Track-level CSP config file = **`<track>\extension\ext_config.ini`** [LOCAL: IriPass, Jested]; sections e.g. `[LIGHTING]`, `[LIGHT_SERIES_n]`, `[GRASS_FX]`, `[TREES]`, `[RAIN_FX]`, `[INCLUDE]`. Physics-related track options ([extended physics page](https://cup.acstuff.club/docs/csp/tracks/general-extended-physics-options)): `[_EXTENSION]` `PIT_ALTITUDE=0`, `ALIGNED_CARS_POSITIONING=1`, `RANDOMIZED_CARS_POSITIONING=0.1,0.1`, `RIGID_FLOOR_COLLISIONS=0` ("may help with cars falling through the ground"), `REQUIRED_VERSION`; `[ALTITUDE] BASE=0`; `[WEATHER_FX] LATITUDE/LONGITUDE/TIMEZONE_ID` (set these to the road's real position and timezone).
Geo/timezone defaults for installed vanilla tracks live in `extension\config\data_track_params.ini` (`[imola] LATITUDE LONGITUDE TIMEZONE NAME`) [LOCAL]: nothing to add there; use ext_config.

---
## 4. AI files

- **Where**: `<track>\ai\fast_lane.ai` (racing line) and `ai\pit_lane.ai` (pit lane line). Single layout: root `ai\`.
- **Required?** No source says it is. Evidence: (a) installed Jested_winter ships an **empty** `ai\` folder and has no cameras; it is a working server/freeroam track [LOCAL], (b) `acs.exe` contains `fast_lane` and `pit_lane` as UTF-16 strings (so it does load them by name) but **no** "damaged" string in ASCII or UTF-16, so "track main layout is damaged" does not come from acs.exe (probably CM or a mod-installer message) [LOCAL]. So Practice/Hotlap with no AI cars most likely load without it. What I believe breaks without it **[UNVERIFIED, test]**: AI opponents (we have none), the in-game AI-spline (`ideal line`) helpers, CM's "AI" pane, and some CSP/apps that read the line (pit-lane detection, some timing apps, CSP "custom AI"). `Track damaged` wording for mods is a Kunos/CM *installation* complaint ([FAQ](https://www.patreon.com/pyyer/posts/faq-installation-101487267)): "usually points to an installation problem".
- **File format, V7** (confirmed by [AssettoServer FastLaneParser](https://github.com/compujuckel/AssettoServer/blob/master/AssettoServer/Server/Ai/Splines/FastLaneParser.cs) and by my own parse of IriPass/Vallelunga files [LOCAL]), little endian:
  1. header: `int32 version=7`, `int32 N`, `int32 lapTime(unused 0)`, `int32 sampleCount(unused 0)` (IriPass: `7, 3186, 0, 0`).
  2. N points x 20 bytes: `float x,y,z, float cumulative_length, int32 id` (IriPass first points: `(212.72,-7.20,99.61, 0.0, 0)`, `(212.72,-7.33,98.10, 1.51, 1)`: spacing ~1.5 m).
  3. `int32 N` again, then N records x 18 floats = 72 bytes: `speed, gas, brake, obsoleteLatG, radius, sideLeft, sideRight, camber(*direction), direction, normal.xyz, length, forward.xyz, tag, grade`. In real files `sideLeft/sideRight` ~4.05/6.2 (metres to road edge), `gas=1`, `radius` 9000 on straights, `speed` m/s.
  4. **tail**: `pit_lane.ai` files end right after block 3 plus 4 bytes (checked Vallelunga club: 69392 = 16+754*20+4+754*72+**4**). **`fast_lane.ai` has a long extra tail** (IriPass: 1,242,400 bytes after block 3, starts with `int 1`, then floats like 1897.69 ...): undocumented, ignored by AssettoServer. **[UNVERIFIED]** whether the game needs it; likely it is the side-line/boundary data the AI app records.
  5. Spline loops if first/last points < 50 m apart else open ([AssettoServer parser](https://github.com/compujuckel/AssettoServer/blob/master/AssettoServer/Server/Ai/Splines/FastLaneParser.cs)): point-to-point line is open, last length forced to 1.
  - A second reduced variant `version=-1`: `N`, then N x (x,y,z,radius,camber) exists in AssettoServer only.
- **Generate from our centerline?** The documented parts (header + points + 72-byte records + trailing `int 0`) are enough to write a *structurally valid* V7 `pit_lane.ai`-style file; whether AC itself accepts a fast_lane without the long tail is untested. Plan: write one with fixed `speed` and compute `radius`, `sideLeft/Right`, `forward`, `normal`, `length`. If AC rejects it, record one in game (below).
- **Record in game** (community recipe, [overtake guide](https://overtake.gg/downloads/ac-fast-ai-line-guide.59546) via search): enable *Developer apps* (CM Settings > Assetto Corsa > Python apps), open the **AI** app, drive a clean lap in Practice/Hotlap, press Start Recording (records the next lap from the start line), **exit the session**, wait for save; result is `ai\fast_lane.ai.candidate`, rename to `fast_lane.ai`. Pit lane: same with `pit_lane.ai.candidate` -> `pit_lane.ai`. Caveats: needs the `ai` folder to exist; one thread: candidate not written on CSP 0.1.80-preview442, fixed by CSP 0.1.79 or disabling CSP ([thread](https://assettocorsamods.net/goto/post?id=22529)). For a P2P track, lap = start to finish gate.
- AI is not needed for "no AI opponents", so **deliver without AI first**, add recorded lines later if anything complains.

---
## 5. map.png + data\map.ini

Fields (all examples [LOCAL]):
```
magione:   WIDTH=342.88  HEIGHT=861.583  MARGIN=20 SCALE_FACTOR=1 MAX_SIZE=1600 X_OFFSET=187.289 Z_OFFSET=444.422 DRAWING_SIZE=10   (png 342x861)
IriPass:   WIDTH=1587.69 HEIGHT=739.536  MARGIN=20 SCALE_FACTOR=1 X_OFFSET=20      Z_OFFSET=619.927 DRAWING_SIZE=10   (png 1587x739)
Jested:    WIDTH=3448 HEIGHT=1632 X_OFFSET=2536.22 Z_OFFSET=852.23 MARGIN=10 SCALE_FACTOR=1 DRAWING_SIZE=10          (png 3448x1632)
```
- `WIDTH`,`HEIGHT`: map.png size in px (== extent + 2*MARGIN at scale 1).
- `MARGIN`: px border around the path. `SCALE_FACTOR`: px per world metre (1). `MAX_SIZE`: cap on png size (magione only). `DRAWING_SIZE`: line width the in-game exporter drew with (10); irrelevant for a hand-made png.
- **Mapping world -> map pixel** (verified): `px = (x + X_OFFSET) * SCALE_FACTOR`, `py = (z + Z_OFFSET) * SCALE_FACTOR` (z down the image). Compute: `X_OFFSET = MARGIN - minX`, `Z_OFFSET = MARGIN - minZ`, `WIDTH = (maxX-minX) + 2*MARGIN`, `HEIGHT = (maxZ-minZ) + 2*MARGIN`.
  Check with IriPass: AI line z range -599.927..99.608, so `Z_OFFSET = 599.927 + 20 = 619.927` ✓, `HEIGHT = 699.535 + 40 = 739.535` ✓; x range 212.7..1547.7 gives `WIDTH = 1547.69 + 40 = 1587.69` ✓ with minX taken as 0 so `X_OFFSET=20` (its author's bounding box included x=0: `MARGIN - 0`). Both conventions work as long as png and fields agree.
- Orientation: image x = world x, image y = world z (positive z downwards on the png, no flip) **[INFER from formula]**; check that the start of the drawn path is where the player icon sits.
- Content: transparent RGBA png, track line white-ish (vanilla maps are the road drawn ~10 px wide, i.e. `DRAWING_SIZE`).
- Without map.png/map.ini: no minimap in-game. Not a crash **[UNVERIFIED]**.
- Coordinate units are metres in kn5 world space (`AC_START_0` (212.7, 99.7) vs map offsets above).

---
## 6. Content Manager

- CM lists a track by folder `content\tracks\<id>` with `ui\ui_track.json` present (layout tracks: `ui\<layout>\ui_track.json`). It reads name/tags/country/city/length/width/pitboxes/run/author/version/year/url/description. `length` is only a string for display; CM does not recompute it.
- `pitboxes` limits how many AI/opponent slots CM lets you pick (hagn99 wiki: "Sets limit for AI selection"). Keep it equal to the number of `AC_PIT_n`.
- `geotags`: placeholders `["lat","lon"]` are normal in vanilla. CM uses real geotags for the world-map/weather location if present (**[UNVERIFIED]**), so we should also set CSP `[WEATHER_FX]` lat/lon in ext_config.ini.
- `run`, `tags`: filter/hover only. `tags` should include `"point to point"`, `"touge"`/`"road"`.
- CM shows a track with no `fast_lane.ai`: **[UNVERIFIED]**; Jested_winter (empty `ai\`) is the only installed precedent. Test.
- CM "Time Attack" game mode and "Hotlap" need AC_PIT_n spawn + start/finish timing; for P2P they use the AB gates. Unclear whether Time Attack counts a P2P run as one lap **[UNVERIFIED]**: test all three modes.

---
## 7. Things that make a self-built track misbehave

- **Spawn below ground / falls through**: spawn dummies (`AC_PIT_n`, `AC_START_n`, `AC_HOTLAP_START_n`) must be ~0.0-0.5 m above the 1ROAD surface directly under them; AC drops the car onto the physics mesh. Dummy at world y below the physics road = car spawns under it forever. Jested description: "If you are falling under texture - try to use CSP 2.4 and disable 'Use Extended Physics'" (installed [LOCAL]). Also: CSP `ALIGNED_CARS_POSITIONING=1` aligns to surface normals; `PIT_ALTITUDE` / `[ALTITUDE] BASE` only shift the displayed altitude.
- **Missing collision**: road mesh must be named `1ROAD...` (not just a material name); a visible mesh without a `<digits><KEY>` name is a ghost. Verify with walls: `1WALL` for guard-rails/side collision.
- **Holes in the road**: keep each physics mesh < ~25k verts / 65535-index limit, no overlapping duplicate road/grass (z-fight in physics), unit scale 1, no degenerate triangles; ground mesh `1GRASS...` slightly **below** the road edges so the two don't overlap (a car on the overlap picks either).
- **Normals / winding**: AC physics is single-sided (triangles facing up); wrong winding = fall through. Road triangles must have up-facing normals.
- **Pit boxes**: `pitboxes` in ui_track.json should equal the number of `AC_PIT_n`; AC_PIT numbering starts at 0, no gaps (IriPass 0..14, Jested 0..11). A `ui_track` that promises more boxes than the kn5 has gives missing-slot errors/ cars stacked at box 0 **[INFER]**.
- **Cars facing backward**: `AC_START/PIT` must have local +Z along travel (section 2); a backward dummy spawns the car facing away from the road.
- **Pit lane speed limiter**: only a surface with `IS_PITLANE=1` (e.g. `PITS`) triggers it; none needed on a road track. If you use a `PITS` key mesh, spawns standing on it get the limiter.
- **Cameras**: `cameras.ini` is optional (Jested_winter has none). If present each `[CAMERA_n]` needs all the keys shown; `IN_POINT/OUT_POINT` are spline fractions 0..1 along the AI line, so with no AI line TV cameras can't trigger. Skip it for v1.
- **Track length via spline**: the track "length"/position fractions (e.g. replay cameras, `IN_POINT`, `FINISH` at "spline position 1.0") are derived from the AI line, so a missing `fast_lane.ai` may degrade lap-fraction apps **[UNVERIFIED]**.
- **Logs**: `Documents\Assetto Corsa\logs\log.txt` lists `ERROR: SURFACE NOT FOUND FOR OBJECT:<name> CAN BE: ...`, missing-dummy and kn5 read errors; read it after the first load.
- **CSP**: Check the CSP version in `extension\installed.log`. Some CSP builds have broken AI recording (0.1.80-preview442, thread above). No problem for loading.

---
## Checklist: minimum files + dummies for our point-to-point track

Files (`content\tracks\<id>\`):
- [ ] `<id>.kn5`: MANDATORY
- [ ] `models.ini`: `[MODEL_0] FILE=<id>.kn5 POSITION=0,0,0 ROTATION=0,0,0`
- [ ] `ui\ui_track.json` (name, description, tags, geotags, country, city, `length`="<metres>", width, `pitboxes`="N", `run`="Point to Point", author/version/year)
- [ ] `ui\preview.png` (1920x1080), `ui\outline.png` (365x192 RGBA)
- [ ] `data\surfaces.ini` with every KEY the meshes use (ROAD with CSP Perlin keys, GRASS, KERB if used, WALL not needed)
- [ ] `map.png` + `data\map.ini` (formulas in section 5)
- [ ] `ai\` empty folder (+ `fast_lane.ai`/`pit_lane.ai` later, optional)
- [ ] optional: `data\cameras.ini`, `groove.ini`(`GROOVES_NUMBER=0`), `lighting.ini`, `extension\ext_config.ini` (`[WEATHER_FX]` lat/lon/TIMEZONE_ID)

Dummies in `<id>.kn5` (root-level, identity parent, local **+Z = driving direction**, +Y up):
- [ ] `AC_AB_START_L`, `AC_AB_START_R`: ~11 m apart across the road, 25 m ahead of `AC_START_0`; R on the driver's right
- [ ] `AC_AB_FINISH_L`, `AC_AB_FINISH_R`: across the road at the end; leave road + line for >=50 m beyond
- [ ] `AC_START_0` (+ more, 6 m apart, behind the start gate); at least 1
- [ ] `AC_PIT_0..N-1` (N == `pitboxes`; 2 minimum is safe, IriPass 15); **practice/hotlap/time-attack spawn here**
- [ ] `AC_HOTLAP_START_0` (near the start gate)
- [ ] optional `AC_TIME_0_L/R`, `AC_TIME_1_L/R` as mid-route splits (never on the start line)
Meshes: `1ROAD_nnn` (road, <=20k verts each), `1GRASS_nnn` (ground), `1WALL_nnn` (rails/bridges' sides), visual-only everything else. Spawns 0-0.5 m above `1ROAD`.
Verification pass in game: Practice -> Hotlap -> Time Attack from CM, then read `logs\log.txt`.

Sources: [hagn99 surfaces.ini](https://www.sites.google.com/site/hagn99/assettocorsa/modding/tracks/data/surfaces-ini) · [hagn99 ui_track.json](https://www.sites.google.com/site/hagn99/assettocorsa/modding/tracks/ui/ui_track-json) · [CSP Surface tweaks](https://github.com/ac-custom-shaders-patch/acc-extension-config/wiki/Tracks-%E2%80%93-Surface-tweaks) · [CSP extended physics options](https://cup.acstuff.club/docs/csp/tracks/general-extended-physics-options) · [AssettoServer FastLaneParser](https://github.com/compujuckel/AssettoServer/blob/master/AssettoServer/Server/Ai/Splines/FastLaneParser.cs) · [assettocorsamods P2P timer thread](https://assettocorsamods.net/goto/post?id=16615) · [assettocorsamods first-track thread (luchian)](https://www.assettocorsamods.net/goto/post?id=7999) · [SIN_HEIGHT thread](https://assettocorsamods.net/goto/post?id=20665) · [AI recording thread](https://assettocorsamods.net/goto/post?id=22529) · [AI line guide](https://overtake.gg/downloads/ac-fast-ai-line-guide.59546)
