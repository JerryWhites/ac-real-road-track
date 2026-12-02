# KN5 format notes

`kn5.py` reads and writes .kn5. "Evidence" below is either a pinned source link or a measurement
on an installed game (read-only). The measuring scripts are not included.

## For the packager: what to use

| Item | Value |
|---|---|
| ENU → AC | `AC = (east, up, -north)`. This is a proper rotation. `(east, up, +north)` mirrors the world. |
| Front face | Counter-clockwise: `cross(p1-p0, p2-p0)` points to the visible side (up for road). No winding flip after the rotation above. |
| Dummy matrix | Rows = local X, Y, Z in parent space, row 3 = translation. **Row 0 = LEFT**, row 1 = up, row 2 = forward. `kn5.dummy_matrix(pos_ac, forward_ac)` builds it: `(-R, U, F)`. With R in row 0 the frame would be left-handed (det -1), which no Kunos dummy has. |
| UV | DirectX: v=0 is the top row of the image and v grows downwards. Kunos asphalt uses u 0..1 across the road and v 0..367 along it (tiled). |
| Version | Write v6 with extra int 0 (what `write_kn5` does). |
| Textures | DDS for production. PNG also works (Kunos ships PNG inside kn5). |
| Vertex limit | 65535 per mesh. `split_mesh()` above that. |

## Sources (format)

- AcTools by gro-ove (Content Manager), commit `e5e5c94`:
  - reader [Kn5Basic.cs#L1244-L1420](https://github.com/gro-ove/actools/blob/e5e5c94b8dee7511def0b670bfd5dbb233831c11/AcTools/Kn5File/Kn5Basic.cs#L1244-L1420)
  - write order [Kn5Basic.cs#L1098](https://github.com/gro-ove/actools/blob/e5e5c94b8dee7511def0b670bfd5dbb233831c11/AcTools/Kn5File/Kn5Basic.cs#L1098)
  - [Kn5Writer.cs](https://github.com/gro-ove/actools/blob/e5e5c94b8dee7511def0b670bfd5dbb233831c11/AcTools/Kn5File/Kn5Writer.cs)
  - string = int32 byte length + UTF-8, matrix = M11..M44: [ExtendedBinaryWriter.cs#L42-L70](https://github.com/gro-ove/actools/blob/e5e5c94b8dee7511def0b670bfd5dbb233831c11/AcTools/ExtendedBinaryWriter.cs#L42-L70)
  - enums: [Kn5MaterialBlendMode.cs](https://github.com/gro-ove/actools/blob/e5e5c94b8dee7511def0b670bfd5dbb233831c11/AcTools/Kn5File/Kn5MaterialBlendMode.cs), [Kn5MaterialDepthMode.cs](https://github.com/gro-ove/actools/blob/e5e5c94b8dee7511def0b670bfd5dbb233831c11/AcTools/Kn5File/Kn5MaterialDepthMode.cs), node class in [Kn5Node.cs](https://github.com/gro-ove/actools/blob/e5e5c94b8dee7511def0b670bfd5dbb233831c11/AcTools/Kn5File/Kn5Node.cs)
- Cross-checks. All agree on the layout and on the extra int that only v6 has:
  - Blender exporter [moppius/blender-assetto-corsa-tools](https://github.com/moppius/blender-assetto-corsa-tools/tree/5f0c163cd75f071b21b7f8f98651d50870cf8e85/exporter) (writes v5)
  - [Noesis fmt_kn5.py#L20](https://github.com/Durik256/Noesis-Plugins/blob/62f052895bbddba980e215e1a9b20052f6821ce7/fmt_kn5.py#L20)
  - [quickbms assetto_corsa.bms#L6](https://github.com/anderlli0053/quickbms_scripts/blob/4b1dc12d721a98fcb284de98d91d651795c6daad/1/assetto_corsa.bms#L6)
  - [ac-pro-engineer model.rs#L107](https://github.com/Rgosh/ac-pro-engineer/blob/78e06f11d099b321c154db79bb36c4dd660e5ea0/kn5/src/model.rs#L107)
  - [rerbr kn5.rs](https://github.com/JodusNodus/rerbr/blob/4349660b232d8d3924bda11b2be739e4d48cb825/crates/rbr-ac-tracks/src/assetto/kn5.rs)
- The byte layout is in the `kn5.py` docstring.

## Round trip results (evidence that the reader is complete)

- Test 1: `magione.kn5` (312,761,729 bytes, 84 textures, 47 materials, 1147 nodes, 959 meshes) is
  **byte-identical** after read → write. Bounding spheres are recomputed by the writer, not copied.
- Sweep of every installed track `.kn5` (base game, DLC and mods):
  - Every base-game track and most mods: byte-identical.
  - DLC files differ only in the 4-byte header "extra". The writer always writes 0.
  - v5 mod files: the body is byte-identical. The writer emits v6, so the header grows by 4 bytes.
  - 1 mod file is refused: `brezanytouge\trees.kn5` has meshes with 70,944 and 71,304 vertices. See the vertex limit section.

## Which version to write: v6

- Every Kunos track kn5 is version 6. Most have extra = 0; DLC tracks have a nonzero constant per track, with no known meaning.
- v5 appears only in mods (IriPass, Jested_winter, topspeedarea). v5 and v6 differ only in that extra int32, as the sweep above shows.
- AcTools writes v5 ([CommonAcConsts.cs#L5](https://github.com/gro-ove/actools/blob/e5e5c94b8dee7511def0b670bfd5dbb233831c11/AcTools/CommonAcConsts.cs#L5)), so the game loads both versions.
- `write_kn5` writes v6 with extra 0, the same header as magione. `read_kn5` reads both versions.

## Axis convention and handedness: Y up, right-handed, metres

- Kunos dummies are right-handed frames. On every spawn dummy of 5 Kunos tracks, row 1 = (0,1,0) and det = +1.000.
- `AC_TIME_0_L` on magione is on the left of travel when "left" is computed with a right-handed cross product. In a left-handed world the L gate would land on the right.
- The moppius exporter maps Blender's right-handed Z-up frame with `(x, y, z) -> (x, z, -y)` ([exporter_utils.py#L36](https://github.com/moppius/blender-assetto-corsa-tools/blob/5f0c163cd75f071b21b7f8f98651d50870cf8e85/exporter/exporter_utils.py#L36)). That mapping has det +1, so it keeps handedness.
- So for our ENU data: `AC = (E, U, -N)`. Any further rotation about Y is fine for driving.
- Not established: whether AC or CSP (sun position, geotags) expects geographic north on a particular axis.

## Triangle winding: counter-clockwise front faces

- Rule: `cross(p1 - p0, p2 - p0)` points out of the visible side.
- magione meshes: in 861 of 959, the geometric normal agrees with the stored vertex normals on more than 90% of triangles. The other 98 are mixed (foliage and other double-sided parts).
- Every visible asphalt mesh (`asphalt-shad`, `asph-graph*`) and every physics mesh (`01TARMACA*`) has `cross(...).y > 0` on 100% of triangles.
- The moppius exporter keeps Blender's counter-clockwise order (it only rotates it to (1,2,0)): [node_writer.py#L273](https://github.com/moppius/blender-assetto-corsa-tools/blob/5f0c163cd75f071b21b7f8f98651d50870cf8e85/exporter/node_writer.py#L273).

## Node matrix layout

- In the file: 16 float32 in M11..M44 order, which is System.Numerics row-vector style (see the ExtendedBinaryWriter link).
- `Node.matrix` is exactly that, reshaped (4,4) in C order:
  - `p_parent = [x, y, z, 1] @ matrix`
  - translation = `matrix[3, :3]`
  - rows 0..2 = local X, Y, Z axes
  - column 3 = (0,0,0,1)
- To get world space, chain `local @ parent_world`.
- Evidence: magione `AC_START_0` = `[[-0.8541,0,0.5201,0],[0,1,0,0],[-0.5201,0,-0.8541,0],[-66.0121,5.4524,-97.6953,1]]`.
- Mesh vertices are in their parent dummy's space. A mesh node never has children (AcTools, magione).

## Spawn dummies: local +Z = car forward, +Y = up, +X = left

- Comparing each dummy's rows with the `fast_lane.ai` travel direction at the nearest AI point. That file is v7: 4 int32, then per point pos3, length, id ([AiSpline.cs](https://github.com/gro-ove/actools/blob/e5e5c94b8dee7511def0b670bfd5dbb233831c11/AcTools/AiFile/AiSpline.cs)). Results for AC_START_n / AC_PIT_n / AC_HOTLAP_START_n:
  - magione: +Z·travel ≥ 0.97 (the HOTLAP start sits in a bend), +X·left ≥ 0.97
  - spa, imola: +Z·travel ≥ 0.99
  - mugello, zandvoort: +Z·travel = 1.00
- Grid order agrees: on magione, AC_START_0 is the front slot, and START_2 is 14.4 m behind it along -Z.
- AC_TIME_n_L / _R: only the positions matter. Their rotation is arbitrary on mugello and zandvoort (Z perpendicular to travel). L is the left-hand end of the line.
- Kunos A-to-B layout: `ks_nordschleife\5.kn5`, used only by `models_touristenfahrten.ini`, checked against `touristenfahrten\ai\fast_lane.ai`:
  - It holds AC_AB_START_L/R, AC_AB_FINISH_L/R, AC_HOTLAP_START_0 and AC_PIT_0..31.
  - AC_HOTLAP_START_0: +Z·travel = +1.000.
  - Both AB gates have `_L` on the left of travel (gate widths 29.6 m and 26.8 m). Their rotation is arbitrary, so only the positions matter.
  - The AC_PIT_n are parking-lot spots, 16-70 m off the line and facing all directions.
  - Every dummy has det +1.
- trento-bondone (a mod hillclimb) has scaled dummy matrices (det 0.3), but forward is still +Z.

## Textures inside a kn5

- Nearly all textures in installed tracks are DDS; PNG and JPG are rare.
- The format is detected from the content, so the name is free text:
  - DDS: `DDS ` magic. magione has 84 DDS: 55 DXT5, 21 DXT1, 8 uncompressed, all with mipmaps.
  - PNG inside Kunos files: `lights1.png` in `monza.kn5`, `monza\100.kn5` and `ks_laguna_seca\10.kn5` (256x1024 RGBA, ksPerPixel and ksPerPixelAT txDiffuse).
  - PNG in mods: rt_autodrom_most, trento-bondone, brezanytouge.
  - JPG: mods only (Jested_winter 23, mulholland_v1 1). Treat it as works but unofficial.
- Recommendation: DDS with mipmaps for road and ground, otherwise a tiled road texture shimmers at distance.
- Pillow 12.2 writes DDS in DXT1, DXT5 or uncompressed, but with mipmap count 0.
- Not established: whether AC builds mipmaps for PNG or DDS textures that have none.

## Materials

- `blend_mode`: 0 opaque, 1 alpha blend, 2 alpha to coverage.
- `depth_mode`: 0 normal, 1 read-only, 2 off ([enums](https://github.com/gro-ove/actools/blob/e5e5c94b8dee7511def0b670bfd5dbb233831c11/AcTools/Kn5File/Kn5MaterialDepthMode.cs)).
- Each property stores 10 floats, in four slots: A (float), B (vec2), C (vec3), D (vec4).
- AcTools reads ksAmbient, ksDiffuse, ksSpecular and ksSpecularEXP from A, and ksEmissive from C: [Kn5MaterialSimple.cs#L30-L34](https://github.com/gro-ove/actools/blob/e5e5c94b8dee7511def0b670bfd5dbb233831c11/AcTools.Render/Kn5SpecificForward/Materials/Kn5MaterialSimple.cs#L30-L34).
- In magione every property uses at most one slot.
- How `props` maps onto the slots:
  - float → A
  - 2-, 3- or 4-tuple → B, C or D
  - 10-tuple → raw A, B, C, D (for odd files)
  - An all-zero vector reads back as `0.0`.
- Texture slot ints equal the position in `textures` everywhere except `txDetailNM` = 21 (in a list of 7). `Material.texture_slots` keeps such exceptions. Not established: whether AC reads this int at all.

### ksPerPixel, from all 11 ksPerPixel materials in magione

All 11 have exactly these 6 props, in this order, and one texture, `txDiffuse` (slot 0):

| prop | slot | range in magione | typical |
|---|---|---|---|
| ksAmbient | A | 0.25 – 0.5 | 0.4 |
| ksDiffuse | A | 0.25 – 0.6 | 0.35 – 0.6 |
| ksSpecular | A | 0 – 0.2 | 0.05 (asphalt decal 0.2) |
| ksSpecularEXP | A | 1 – 20 | 10 (asphalt decal 8) |
| ksEmissive | C (vec3) | all 0 | 0 |
| ksAlphaRef | A | 0 – 0.3 | 0. Use 0.3 with blend 1. |

Examples:
- `asphalt-start-shad` (asphalt decal): ksPerPixel, blend 1, depth 1, ksAmbient 0.35, ksDiffuse 0.5, ksSpecular 0.2, ksSpecularEXP 8.
- The main asphalt (`asphalt-shad`) uses `ksMultilayer_fresnel_nm`: the same 6 props plus multR 0.8, multG 0.8, multB 1, multA 0, magicMult 1.2, fresnelC 0, fresnelEXP 4, fresnelMaxLevel 1.8, tarmacSpecularMultiplier 2, detailNMMult (40, 20) in B.
- Its textures are txDiffuse, txMask, txDetailR, txDetailG, txDetailB, txDetailA and txDetailNM.

## Mesh fields

These are not derived, so the builder sets them (defaults in `Mesh`):
- `cast_shadows`, `visible`, `transparent`, `renderable`, `layer`, `lod_in`, `lod_out`, `active`.

magione patterns:
- Physics meshes `01TARMACA*`: `renderable=False` (hidden collision copy), `visible=True`, `lod 0/0`.
- Visible asphalt: `cast_shadows=False`, `lod_out=500`.
- `lod_in = lod_out = 0` on 499 of 959 meshes, including every physics mesh. This is presumably "no distance limit" (not verified in game).
- `layer` is 0 on 876 meshes (3, 4 and 5 on the rest; meaning not established).
- `transparent` is set on 27 meshes.

## Derived fields (computed by the writer)

**Bounding sphere.** Center = float32 running sum of the positions × float32(1/n). Radius = float32 max distance from the center.
- Found by testing variants against magione: this one matched 130 of 130 sampled meshes bit-exactly.
- The byte-identical round trip proves it on every file in the sweep.

**Tangents, when `Mesh.tangents is None`.** Per triangle `e1*dv2 - e2*dv1`, which is dP/du multiplied by the UV determinant, *not* divided by it. Sum per vertex, Gram-Schmidt against the normal, normalize.
- Measured against magione's stored tangents. Stored tangents are unit length and perpendicular to N.
- This formula matched 85% of vertices within 2.6° and 90% within 26°, with 1.2% opposite.
- True dP/du splits 47% / 50% between the two signs.
- For a normally mapped surface seen from the front (u right, v down) this gives T = -dP/du, so the test quad's tangent is (-1, 0, 0).
- Not established: how the shader builds the bitangent, and the exact rule at UV seams (the remaining ~10%).

## Vertex limit: 65535 per mesh

Indices are uint16 (AcTools reads `ushort`, moppius refuses more than 2^16 at [node_writer.py#L165](https://github.com/moppius/blender-assetto-corsa-tools/blob/5f0c163cd75f071b21b7f8f98651d50870cf8e85/exporter/node_writer.py#L165)). The writer raises above 65535 vertices. A real file shows why:
- In the mod file `brezanytouge\trees.kn5`, mesh B has 70,944 vertices but no index above 65535.
- 5,408 of its vertices can never be drawn, and triangles that needed them point at the wrong ones.

What `write_kn5` checks before replacing the target:
- vertex count, a triangle-list length, index range, and that every mesh's material name exists.
- It writes `path.tmp`, then renames it. A ValueError leaves no file behind.

`split_mesh(mesh, 65000)` cuts by triangle order into parts named `name_0`, `name_1`, … so `1ROAD` → `1ROAD_0` and the surface prefix survives. A mesh that already fits is returned unchanged, with its name kept.

## Smaller conventions

- Node names repeat in Kunos files (the `AC_CREW_*_LOD*` variants), so never key a tree by name. Material names were unique in magione. `Mesh.material` resolves to the first material with that name.
- Texture "active" flag: written as 1 and not exposed. It must be 1 in every file that round-tripped, otherwise their bytes would differ.
- Names are decoded as UTF-8 with surrogateescape, so odd bytes still round-trip.
- Skinned meshes (node class 3) raise ValueError. Only cars use them; no track kn5 in the sweep has one.

## Tests (the test script is not included; these were its results)

```
PASS synthetic: quad + AC_START_0 + PNG material round trip (v6 write, v5 and v6 read)
PASS vertex limit: 80000 verts -> ValueError, no file; split_mesh -> [65000, 15002] written and read back
PASS real round trip: magione.kn5 312,761,729 bytes byte-identical (84 textures, 47 materials, 1147 nodes, 959 meshes)
```
