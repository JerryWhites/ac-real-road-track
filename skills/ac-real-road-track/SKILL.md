---
name: ac-real-road-track
description: Build an Assetto Corsa track from a real road - route from map waypoints, real elevation and aerial photos, road and terrain mesh, houses, trees, fences and poles, packaged as a point-to-point track with a pure-Python kn5 writer (no Blender). Use when making, extending, fixing or releasing a track based on a real road.
---

# Real road -> Assetto Corsa track

This process comes from building a real-road point-to-point track in pure Python. Each trap listed here cost at least one rebuild.

Files in this skill:
- `kn5.py` reads and writes .kn5 files. It round-trips every base-game track file byte for byte, and the byte layout is in its docstring.
- `references/kn5-format.md` covers axes, winding, dummies, materials and limits, with the evidence for each.
- `references/track-format.md` covers the track folder: ui_track.json, surfaces.ini, timing dummies, map.ini, AI files, and what breaks a self-built track.

Read both references before writing the packager.

## 0. Ground rules
- AC world = (east, up, -north), right-handed, counter-clockwise front faces. Dummy matrix rows = (left, up, forward). Getting this wrong mirrors the world.
- One script per stage, each ending in a check that prints PASS (section 4). After changing shared code, rebuild end to end.
- Commit after every working step.
- Hand heavy reading (photos, research) to subagents, but check their numbers and a few of their images yourself before trusting them.
- The user's drive is the real test. A visual bug isn't fixed until they've driven it, and before saying a change is in, prove the new file loaded (CSP's log names the files it loads).
- If the user games on the same PC, run long jobs at low priority.

## 1. Route + data
1. Give each road its own folder, `routes/<name>/route.json` (id, name, waypoints, run-off anchor, pads, pits, start position), with its own data/ and build/. Shared code takes the route as input. After changing shared code, rebuild the other routes and diff them against their last build.
2. Take waypoints from Google Maps in driving order and get the centreline from a routing engine (OSRM). Add a run-off point 200+ m past the end. On a motorway, check that the last leg isn't a U-turn through the other carriageway.
3. Data. In Czechia, the ČÚZK sources are free under CC BY 4.0 (credit them in the ui_track.json description; credit OSM too). Elsewhere, look for the national equivalents.
   - ČÚZK DMR 5G elevation (2 m grid, ~0.18 m error) and Ortofoto (0.25 m; 12.5 cm for roof colours, driveways, hedges). The DMP OK surface model minus the terrain gives the height of houses and trees. RÚIAN has parcels and building footprints, ZABAGED has walls.
   - OSM gives roads, lanes, bridges and buildings. Overpass mirrors time out, so read the OSM API map tiles instead and cache them. The API answers 429 after ~40 calls, so back off.
   - The ČÚZK export fails above ~6 Mpx and refuses more than 4100 px on a side. Fetch in strips or tiles.
4. Take the road width per station from OSM lanes. Anything placed "x m from the centreline" must use the real edge at that station, not a fixed width.
5. Pads are the real asphalt off the road: forecourts traced off the ortho, and the first ~30 m of every side street at junction mouths. Park the pits there. Roads crossing OVER yours get no stubs.
6. Keep road edges 0.3 m short of every building footprint, because OSM lines can be metres off in old towns (one house ended up 1.8 m onto the asphalt). Never put a tree trunk on any mapped road.
7. Under a bridge, keep the real valley, because the DEM loses the deck. The routing graph lags OSM, so a bridge way that was split off later isn't flagged. Add bridge ways lying on your line yourself, or you get a 6 m pit in the road.
8. On a motorway, the other carriageway must follow the real ground, not your road plane extended sideways (that made a 1 m step). Place the median barrier from the painted left edge line (ortho) + ~1.15 m, never from OSM's carriageway midpoint, which is ~2 m off. Never bend a rail around a conflict on a straight. Find where the real one stands and fix the line or the object.

## 2. Road profile (how it drives)
- A real road is a designed alignment: smooth vertical curves, a constant ~2.5 % crossfall, banking only in curves. A DEM-smoothed profile with the terrain's cross slope copied in was "way too bumpy" on a wheel, even though it looked fine. Build the designed alignment instead.
- Measure roughness the way road engineers do (IRI over the profile) and compare it with real road classes.
- Never put SIN_HEIGHT or Perlin noise on ROAD (Kunos tarmac uses 0).
- Anything laid on the asphalt (markings, pads, junction stubs) takes the road's height at its own point, never the edge height. One stub mouth stood 28 cm above a banked carriageway and launched the car. Check: list every physics mesh over the lanes with its height difference to the road. Every difference must be 0.
- A bump report on a smooth profile means another physics mesh is poking through. Probe that before touching the profile.

## 3. Seeing the real place (reference only, never shipped)
- Street View, Mapy.cz panoramas and the ortho are reference only. Subagents read them and write notes, and the builders read the notes. Never ship their pixels. The user's own phone footage is the best reference and the only imagery you can ship.
- Through villages, capture both directions plus left and right every ~25 m, because forward-only views miss fences. Capture big: Claude reads images up to ~2576 px on the long edge, so 1280x720 wastes most of it. Aim a narrow view (~45°) at each building.
- With the Google Maps URL API (`map_action=pano`), fov is clamped to 90 and is the VERTICAL fov, so a 1280x720 shot is ~121° across.
- Give readers overlay copies with a column scale, map buildings as lettered bars and distance ticks. They report columns and metres, and code turns those into positions.
- Forward and back views know the distance along the road but guess the sideways offset, which is off by up to ~20 m beyond 25 m. Take positions from side views, join forward/back sightings within 10 m along the road to them, and triangulate poles from 2+ shots.
- Spot-check 3 shots against their notes before trusting a reader.
- Readers call thuja and tree rows "hedge, 3-6 m". Cap those slabs low and let trees do the rest. Readers also write "none" for a fence that stands set back, so give them 2/4/6 m guides and allow setbacks up to 8 m.
- Never invent geometry. Only use footprints that exist in a map.
- If notes are keyed by station and a variant starts later on the road, map them by world position, not station.

## 4. Build order
mesh (road ribbon, terrain, physics names) -> buildings -> building looks (from the notes) -> trees -> ground texture (ortho) -> UI images -> tree models -> package (kn5 + track folder) -> verify -> frame budget -> release zip.

Checks that must print PASS: road faces up and terrain sits below the road; houses; props (nothing on asphalt); tree trunks; verify (meshes, trees, spawns, timing gates); the kn5 round trip after any kn5.py change.

## 5. Look + placement (do these from the start)
- Placement beats realism. Rails, edge posts and fences go where the reference shows them, with road norms only as a fallback. Norm tables put far more edge posts on a road than it really has.
- Fences:
  - Only along the street line: within 14 m of the road, within 15° of its direction, on the plot edges nearest the road.
  - Every driveway gets a closed gate. No fence goes through a house, and none has holes (join short gaps).
  - Village fences stand 2-6 m behind the plot line.
  - Never cut plot edges at a fixed distance from your centreline, because your ribbon is wider than narrow village streets. Push fences out until they clear the road.
- Poles and props never stand on ANY asphalt, junction mouths included. Check against the rendered road, not a centreline offset.
- Overhead wires:
  - A 70-125 m gap on one side means a missed pole, so fill it evenly.
  - A line that ends on one side crosses to the next pole opposite (15-70 m away).
  - Never run a line past a lone pole within 12 m of the road.
- Houses:
  - Walls go on the footprint's oriented bounding box (no slits under the roof), with the base on the rendered ground.
  - Use a few muted wall tints weighted by the notes, plaster window surrounds, a splash band on every ground-floor tile (plain ones too, or you get a seam) and a dark base course.
  - Flat green hedge slabs look terrible, so skip them. Walls built from reader notes come out too tall and too clean.
- Signs placed from guesses looked worse than none, so we took them all out.
- Keep brightness in the Kunos range: material ksAmbient/ksDiffuse ~0.30-0.35, screen albedo 0.05-0.2 for walls and 0.04-0.1 for grass. Measure against Kunos tracks, never against your own preview renderer.
- CSP GrassFX:
  - The default colour mask spawns grass only on green, mid-dark ground, so a dull ortho gets none. Use a loose mask (0.05 / 0.15 / 0 / 0.8), SHAPE_SIZE 2.6, TRIM 365 and CSP's grass_fx/highlands.dds.
  - Blades take the ground photo's colour. Only make green-led pixels greener, and never recolour grey or brown ones (roads, gravel, soil).
  - The atlas's opaque share is the cost. At 0.38 it took FPS from 88 down to ~52, so keep it at or below 0.22.
- Trees:
  - Leaf luminance ~60 (a Kunos beech is 58), CSP BRIGHTNESS 0.5, SUBSCATTERING 0.3.
  - Build a branch skeleton with small leaf cards, and build LOD1 from LOD0's own cards and texture, or trees visibly swap while driving.
  - Switch LODs no closer than 150 m. Bushes reach the ground, and crowns stay 3.4 m clear of the asphalt.
  - Leave CACHE_RESOLUTION out of tree.ini, because it gives low-res billboards.
  - Give model files a unique prefix. CSP caches billboards by bare file name, so your bush.bin collides with another track's Bush.bin on Windows.
- Alpha-tested textures (fences): mips must keep coverage AND stay binary (0/255), because scaled alpha turns see-through under MSAA.
- If the same bug is reported twice, find the exact spot in the data and trace every stage (candidate, crop, reading, builder filter) before fixing. A fix made downstream of the real cause brings the bug back on the next drive.

## 6. Frame budget
- Aim to stay above ~65-70 FPS on the user's PC. From every road point, count the render meshes inside their lod_out and the tree triangles within their LOD ranges.
- Build props in 100 m chunks, with lod_out 250 for posts, 400 for fences and 600 for rails, and no shadows. Houses get one texture atlas per 512 m cell. Tree load was ~230k triangles at the median, capped at ~1M.
- Knobs: turn off shadows on near terrain, use a coarser terrain grid beyond 20 m, tune tree LODs, and cull far terrain chunks. A longer route adds chunks that are visible from every point: the median went from 82 to 119 meshes until chunks past 3 km were culled.
- If FPS drops after a change, log GPU clocks first (`nvidia-smi -l 1`). Once the cause was a GPU capped at half its clock outside the game, not the track.

## 7. Extending a route
- Caches named by grid position go stale when the bounding box changes, so delete them before rebuilding. Caches keyed by something stable (panorama id) can stay.
- Pin the elevation grid origin to the old one. Otherwise the box moves by a fraction of a pixel and old streets tilt (one tilted 27 cm).
- Check that the new centreline matches the old one over the old length (position, height and edges must all differ by 0.000), and don't regenerate any ids that notes are keyed to.
- When taking the OSM tile box from the projected bounding box, use all 4 corners. Using 2 cut a town off.

## 8. Ship
1. Get an independent review from a subagent with no stake in the work, with a number behind every claim.
2. The look check is the user's drive plus their screenshots. A preview renderer is only good for checking placement.
3. Scan every file in the release zip, names included, for the author's real name, e-mail domain and local paths. The author field gets the handle they chose. Reference imagery and other people's mod assets never go in.
