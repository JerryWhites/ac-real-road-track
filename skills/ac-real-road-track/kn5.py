"""Assetto Corsa .kn5 reader/writer (pure Python + numpy).

Layout follows AcTools by gro-ove (Content Manager): AcTools/Kn5File/Kn5Basic.cs (reader) and
Kn5Writer.cs. Conventions and evidence: references/kn5-format.md.

    "sc6969" | int version | [int extra, v6 only]
    int nTextures  { int active(1) | str name | int size | bytes }
    int nMaterials { str name | str shader | u8 blend | u8 alphaTested | int depth |
                     int nProps { str name | f32 A | f32[2] B | f32[3] C | f32[4] D } |
                     int nTex   { str slotName | int slot | str texture } }
    node tree, depth first: int class(1 dummy, 2 mesh, 3 skinned) | str name | int nChildren | u8 active
        dummy: f32[16] matrix
        mesh:  u8 castShadows | u8 visible | u8 transparent | int nVerts | nVerts * f32[11]
               (pos3 normal3 uv2 tangent3) | int nIdx | u16[nIdx] | int materialIndex | int layer |
               f32 lodIn | f32 lodOut | f32[3] sphereCenter | f32 sphereRadius | u8 renderable
    str = int byteLength + UTF-8 bytes; everything little-endian.
"""
from __future__ import annotations

import os
import struct
from dataclasses import dataclass, field, replace

import numpy as np

MAGIC = b"sc6969"
WRITE_VERSION = 6      # every Kunos track kn5 in the install is v6 (references/kn5-format.md)
MAX_VERTS = 65535      # indices are uint16: more than 65535 vertices raises


@dataclass
class Material:
    name: str
    shader: str = "ksPerPixel"
    blend_mode: int = 0          # 0 opaque, 1 alpha blend, 2 alpha to coverage
    alpha_tested: bool = False
    depth_mode: int = 0          # 0 normal, 1 read-only (no write), 2 off
    # name -> float (slot A), 2/3/4-tuple (slot B/C/D), or 10-tuple (raw A,B,C,D as stored)
    props: dict = field(default_factory=dict)
    textures: dict = field(default_factory=dict)  # slot name -> texture name, e.g. {"txDiffuse": "asphalt.png"}
    # slot name -> int written in the file; only needed where it differs from the slot's position in
    # `textures` (Kunos files: always equal except rare cases like txDetailNM=21)
    texture_slots: dict = field(default_factory=dict)


@dataclass
class Mesh:
    name: str
    vertices: np.ndarray          # (N,3) metres, AC axes (Y up, right-handed), local to parent node
    normals: np.ndarray           # (N,3)
    uvs: np.ndarray               # (N,2), DirectX: v grows downwards in the image
    indices: np.ndarray           # (M,) triangle list, counter-clockwise seen from the front
    material: str                 # Material.name
    tangents: np.ndarray | None = None   # None -> computed from uvs (dP/du)
    cast_shadows: bool = True
    visible: bool = True
    transparent: bool = False
    renderable: bool = True       # False on Kunos physics-only meshes (1ROAD etc. hidden copies)
    layer: int = 0
    lod_in: float = 0.0           # metres; lod_out 0 = never culled by distance
    lod_out: float = 0.0
    active: bool = True


@dataclass
class Node:                        # dummy / transform node
    name: str
    # 4x4, file order, row-vector convention (DirectX/System.Numerics): p_parent = [x,y,z,1] @ matrix.
    # Rows 0..2 are the local X, Y, Z axes in parent space, row 3 is the translation; column 3 = (0,0,0,1).
    matrix: np.ndarray = field(default_factory=lambda: np.eye(4, dtype=np.float32))
    children: list = field(default_factory=list)   # Node or Mesh
    active: bool = True


def dummy_matrix(position, forward, up=(0.0, 1.0, 0.0)) -> np.ndarray:
    """Matrix for AC_START_x / AC_PIT_x / AC_TIME_x dummies: local +Z = car forward, +Y = up, +X = left."""
    z = np.asarray(forward, np.float64)
    z = z / np.linalg.norm(z)
    x = np.cross(up, z)
    x /= np.linalg.norm(x)
    m = np.eye(4)
    m[0, :3], m[1, :3], m[2, :3], m[3, :3] = x, np.cross(z, x), z, position
    return m.astype(np.float32)


# ---------------------------------------------------------------------------------------- reading

class _Reader:
    def __init__(self, data: bytes):
        self.d, self.p = data, 0

    def take(self, fmt: str):
        v = struct.unpack_from(fmt, self.d, self.p)
        self.p += struct.calcsize(fmt)
        return v

    def i32(self) -> int:
        return self.take("<i")[0]

    def u8(self) -> int:
        return self.take("<B")[0]

    def str(self) -> str:
        n = self.i32()
        self.p += n
        return self.d[self.p - n:self.p].decode("utf-8", "surrogateescape")

    def arr(self, dtype: str, count: int) -> np.ndarray:
        a = np.frombuffer(self.d, dtype, count, self.p).copy()
        self.p += a.nbytes
        return a


def _prop_value(raw: bytes):
    u = struct.unpack("<10I", raw)          # zero tests on bits so -0.0 survives the round trip
    f = struct.unpack("<10f", raw)
    used = [any(u[a:b]) for a, b in ((0, 1), (1, 3), (3, 6), (6, 10))]
    if not any(used[1:]):
        return f[0]
    if sum(used) == 1:
        return f[1:3] if used[1] else f[3:6] if used[2] else f[6:10]
    return f


def read_kn5(path) -> tuple[list[tuple[str, bytes]], list[Material], Node]:
    with open(path, "rb") as fh:
        r = _Reader(fh.read())
    if r.d[:6] != MAGIC:
        raise ValueError(f"{path}: not a kn5 file")
    r.p = 6
    version = r.i32()
    if version > 5:
        r.i32()     # v6 "extra": 0 on base-game tracks, nonzero on some DLC tracks, meaning unknown

    textures = []
    for _ in range(r.i32()):
        r.i32()     # active flag, always 1
        name = r.str()
        n = r.i32()
        textures.append((name, r.d[r.p:r.p + n]))
        r.p += n

    materials = []
    for _ in range(r.i32()):
        m = Material(name=r.str(), shader=r.str(), blend_mode=r.u8(), alpha_tested=bool(r.u8()),
                     depth_mode=r.i32())
        for _ in range(r.i32()):
            pname = r.str()
            m.props[pname] = _prop_value(r.d[r.p:r.p + 40])
            r.p += 40
        for i in range(r.i32()):
            slot_name, slot, tex = r.str(), r.i32(), r.str()
            m.textures[slot_name] = tex
            if slot != i:
                m.texture_slots[slot_name] = slot
        materials.append(m)

    def node():
        cls, name, n_children, active = r.i32(), r.str(), r.i32(), bool(r.u8())
        if cls == 1:
            nd = Node(name, r.arr("<f4", 16).reshape(4, 4), [], active)
            nd.children = [node() for _ in range(n_children)]
            return nd
        if cls != 2:
            raise ValueError(f"{path}: node {name!r} class {cls} (skinned mesh) not supported; cars only")
        flags = r.take("<3B")
        v = r.arr("<f4", r.i32() * 11).reshape(-1, 11)
        idx = r.arr("<u2", r.i32())
        mat, layer, lod_in, lod_out = r.take("<iiff")
        r.p += 16   # bounding sphere: derived, recomputed on write
        renderable = bool(r.u8())
        if n_children:
            raise ValueError(f"{path}: mesh {name!r} has children")
        return Mesh(name, v[:, 0:3].copy(), v[:, 3:6].copy(), v[:, 6:8].copy(), idx, materials[mat].name,
                    v[:, 8:11].copy(), bool(flags[0]), bool(flags[1]), bool(flags[2]), renderable, layer,
                    lod_in, lod_out, active)

    root = node()
    if r.p != len(r.d):
        raise ValueError(f"{path}: {len(r.d) - r.p} unparsed bytes after node tree")
    return textures, materials, root


# ---------------------------------------------------------------------------------------- writing

def _s(text: str) -> bytes:
    b = text.encode("utf-8", "surrogateescape")
    return struct.pack("<i", len(b)) + b


def _prop_bytes(name: str, v) -> bytes:
    if isinstance(v, (int, float, np.floating, np.integer)):
        f = (v,) + (0.0,) * 9
    else:
        v = tuple(v)
        pad = {2: (1, 7), 3: (3, 4), 4: (6, 0), 10: (0, 0)}.get(len(v))
        if pad is None:
            raise ValueError(f"material prop {name!r}: need a float or 2/3/4 floats, got {v!r}")
        f = (0.0,) * pad[0] + v + (0.0,) * pad[1]
    return _s(name) + struct.pack("<10f", *f)


def compute_tangents(vertices, normals, uvs, indices) -> np.ndarray:
    """Kunos convention (fitted on magione, references/kn5-format.md): per-triangle e1*dv2 - e2*dv1, i.e. dP/du
    scaled by the uv determinant WITHOUT dividing by it (so it flips on mirrored uvs), summed per vertex,
    Gram-Schmidt against the normal, unit length."""
    p = np.asarray(vertices, np.float64)
    n = np.asarray(normals, np.float64)
    uv = np.asarray(uvs, np.float64)
    tri = np.asarray(indices, np.int64).reshape(-1, 3)
    e1, e2 = p[tri[:, 1]] - p[tri[:, 0]], p[tri[:, 2]] - p[tri[:, 0]]
    d1, d2 = uv[tri[:, 1]] - uv[tri[:, 0]], uv[tri[:, 2]] - uv[tri[:, 0]]
    t = e1 * d2[:, 1:2] - e2 * d1[:, 1:2]
    acc = np.zeros_like(p)
    for k in range(3):
        np.add.at(acc, tri[:, k], t)
    acc -= n * (acc * n).sum(1, keepdims=True)
    ln = np.linalg.norm(acc, axis=1)
    bad = ln < 1e-12          # no usable uv gradient: any vector perpendicular to the normal
    if bad.any():
        alt = np.cross(n[bad], [0.0, 0.0, 1.0])
        alt[np.linalg.norm(alt, axis=1) < 1e-6] = (1.0, 0.0, 0.0)
        acc[bad] = alt - n[bad] * (alt * n[bad]).sum(1, keepdims=True)
        ln[bad] = np.linalg.norm(acc[bad], axis=1)
    return (acc / np.maximum(ln, 1e-30)[:, None]).astype(np.float32)


def _bounding_sphere(p: np.ndarray):
    """Kunos' own sphere, bit-exact on all 959 magione meshes: center = float32 running sum of the
    positions * float32(1/n), radius = float32 max distance from that center."""
    if not len(p):
        return np.zeros(3, np.float32), np.float32(0)
    c = np.add.accumulate(p, axis=0, dtype=np.float32)[-1] * (np.float32(1) / np.float32(len(p)))
    return c, np.sqrt(((p - c) ** 2).sum(1)).max()


def _mesh_bytes(m: Mesh, mat_index: dict) -> bytes:
    v = np.asarray(m.vertices, np.float32)
    n_v = len(v)
    if n_v > MAX_VERTS:
        raise ValueError(f"mesh {m.name!r}: {n_v} vertices, kn5 indices are uint16 so max is {MAX_VERTS}; "
                         f"use split_mesh()")
    idx = np.asarray(m.indices).ravel()
    if len(idx) % 3:
        raise ValueError(f"mesh {m.name!r}: {len(idx)} indices is not a triangle list")
    if len(idx) and (idx.min() < 0 or idx.max() >= n_v):
        raise ValueError(f"mesh {m.name!r}: index out of range 0..{n_v - 1}")
    if m.material not in mat_index:
        raise ValueError(f"mesh {m.name!r}: unknown material {m.material!r}")
    tan = m.tangents if m.tangents is not None else compute_tangents(v, m.normals, m.uvs, idx)
    vb = np.empty((n_v, 11), "<f4")
    vb[:, 0:3], vb[:, 3:6], vb[:, 6:8], vb[:, 8:11] = v, m.normals, m.uvs, tan
    center, radius = _bounding_sphere(v)
    return b"".join((
        struct.pack("<3Bi", m.cast_shadows, m.visible, m.transparent, n_v), vb.tobytes(),
        struct.pack("<i", len(idx)), idx.astype("<u2").tobytes(),
        struct.pack("<iiff", mat_index[m.material], m.layer, m.lod_in, m.lod_out),
        np.asarray(center, "<f4").tobytes(), struct.pack("<f?", radius, m.renderable)))


def write_kn5(path, textures: list[tuple[str, bytes]], materials: list[Material], root: Node) -> None:
    """Writes v6. Goes through path + ".tmp" so a ValueError (too many vertices, bad index, unknown
    material) never leaves a broken kn5 behind."""
    path = os.fspath(path)
    try:
        _write(path + ".tmp", textures, materials, root)
        os.replace(path + ".tmp", path)
    finally:
        if os.path.exists(path + ".tmp"):
            os.remove(path + ".tmp")


def _write(path, textures, materials, root):
    mat_index = {}
    for i, m in enumerate(materials):
        mat_index.setdefault(m.name, i)
    with open(path, "wb") as f:
        f.write(MAGIC + struct.pack("<ii", WRITE_VERSION, 0))
        f.write(struct.pack("<i", len(textures)))
        for name, data in textures:
            f.write(struct.pack("<i", 1) + _s(name) + struct.pack("<i", len(data)))
            f.write(data)
        f.write(struct.pack("<i", len(materials)))
        for m in materials:
            f.write(_s(m.name) + _s(m.shader) + struct.pack("<B?i", m.blend_mode, m.alpha_tested, m.depth_mode))
            f.write(struct.pack("<i", len(m.props)) + b"".join(_prop_bytes(k, v) for k, v in m.props.items()))
            f.write(struct.pack("<i", len(m.textures)))
            for i, (slot_name, tex) in enumerate(m.textures.items()):
                f.write(_s(slot_name) + struct.pack("<i", m.texture_slots.get(slot_name, i)) + _s(tex))

        def node(nd):
            if isinstance(nd, Mesh):
                f.write(struct.pack("<i", 2) + _s(nd.name) + struct.pack("<i?", 0, nd.active))
                f.write(_mesh_bytes(nd, mat_index))
                return
            f.write(struct.pack("<i", 1) + _s(nd.name) + struct.pack("<i?", len(nd.children), nd.active))
            f.write(np.asarray(nd.matrix, "<f4").reshape(16).tobytes())
            for c in nd.children:
                node(c)

        node(root)


def split_mesh(mesh: Mesh, max_verts: int = 65000) -> list[Mesh]:
    """Split by triangle order into meshes of <= max_verts vertices, named f"{name}_{i}".
    A mesh that already fits is returned unchanged (name kept)."""
    if len(mesh.vertices) <= max_verts:
        return [mesh]
    if not 3 <= max_verts <= MAX_VERTS:
        raise ValueError(f"max_verts must be 3..{MAX_VERTS}")
    tris = np.asarray(mesh.indices, np.int64).reshape(-1, 3)
    out, start = [], 0
    while start < len(tris):
        flat = tris[start:start + 4 * max_verts].ravel()   # window; a chunk never needs more
        first = np.unique(flat, return_index=True)[1]
        new = np.zeros(len(flat), bool)
        new[first] = True
        fits = int(np.searchsorted(np.cumsum(new)[2::3], max_verts, side="right"))
        used, inv = np.unique(flat[:3 * fits], return_inverse=True)
        per_vertex = {k: (None if getattr(mesh, k) is None else np.asarray(getattr(mesh, k))[used])
                      for k in ("vertices", "normals", "uvs", "tangents")}
        out.append(replace(mesh, name=f"{mesh.name}_{len(out)}", indices=inv.astype(np.uint16), **per_vertex))
        start += fits
    return out
