"""CAD -> render mesh helpers.
Solids are modelled with OpenCascade (cadquery); every face is triangulated on its own and takes its
normals from the exact surface, so chamfers stay crisp and curved faces shade smoothly."""
import math
import numpy as np
import cadquery as cq
from OCP.BRep import BRep_Tool
from OCP.BRepGProp import BRepGProp_Face
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopLoc import TopLoc_Location
from OCP.TopAbs import TopAbs_REVERSED
from OCP.gp import gp_Pnt, gp_Vec

TAU = math.pi * 2
DEG = math.pi / 180


class Mesh:
    """Triangles with exact vertex normals; prims: {material: (V, N, T)}"""

    def __init__(self):
        self.prims = {}

    def add(self, mat, v, n, t):
        v = np.asarray(v, float); n = np.asarray(n, float); t = np.asarray(t, int)
        if len(t) == 0:
            return self
        if mat in self.prims:
            V, N, T = self.prims[mat]
            self.prims[mat] = (np.vstack([V, v]), np.vstack([N, n]), np.vstack([T, t + len(V)]))
        else:
            self.prims[mat] = (v, n, t)
        return self

    def merge(self, other):
        for m, (v, n, t) in other.prims.items():
            self.add(m, v, n, t)
        return self

    def moved(self, M):
        """rigid (or mirrored) 4x4 transform"""
        out = Mesh()
        R = M[:3, :3]
        flip = np.linalg.det(R) < 0
        Ni = np.linalg.inv(R).T
        for m, (v, n, t) in self.prims.items():
            nn = n @ Ni.T
            nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-12)
            out.add(m, v @ R.T + M[:3, 3], nn, t[:, ::-1] if flip else t)
        return out

    def map(self, fn):
        """deform: fn(V) -> V', normals through the numeric Jacobian"""
        out = Mesh()
        h = 1e-4
        for m, (v, n, t) in self.prims.items():
            p = fn(v)
            J = np.stack([(fn(v + h * e) - fn(v - h * e)) / (2 * h) for e in np.eye(3)], axis=2)
            Ji = np.linalg.inv(J)
            nn = np.einsum('nji,nj->ni', Ji, n)
            nn *= np.sign(np.linalg.det(J))[:, None]
            nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-12)
            det = np.linalg.det(J).mean()
            out.add(m, p, nn, t[:, ::-1] if det < 0 else t)
        return out

    def rename(self, table):
        out = Mesh()
        for m, (v, n, t) in self.prims.items():
            out.add(table.get(m, m), v, n, t)
        return out

    @property
    def tris(self):
        return sum(len(t) for _, _, t in self.prims.values())

    @property
    def verts(self):
        return sum(len(v) for v, _, _ in self.prims.values())


def rot(axis, a):
    c, s = math.cos(a), math.sin(a)
    M = np.eye(4)
    i, j = {'x': (1, 2), 'y': (2, 0), 'z': (0, 1)}[axis]
    M[i, i] = c; M[i, j] = -s; M[j, i] = s; M[j, j] = c
    return M


def trans(x, y, z):
    M = np.eye(4); M[:3, 3] = (x, y, z); return M


def mirror(axis):
    M = np.eye(4); i = 'xyz'.index(axis); M[i, i] = -1; return M


class FaceInfo:
    """what a material rule can ask about a face"""

    def __init__(self, face, V, N):
        self.type = face.geomType()
        self.c = V.mean(axis=0)
        n = N.mean(axis=0)
        L = np.linalg.norm(n)
        self.n = n / L if L > 1e-9 else n
        self.flat = L  # 1 for a plane, 0 for a full cylinder
        self.lo, self.hi = V.min(axis=0), V.max(axis=0)
        self.area = face.Area()
        r = np.hypot(V[:, 0], V[:, 1])
        self.r0, self.r1 = r.min(), r.max()
        self.nz0, self.nz1 = N[:, 2].min(), N[:, 2].max()


def tess(shape, mat, lin=0.01, ang=0.18):
    """shape: Workplane, Shape or list; mat: name or fn(FaceInfo) -> name (None drops the face)"""
    if isinstance(shape, cq.Workplane):
        shapes = shape.vals()
    elif isinstance(shape, (list, tuple)):
        shapes = shape
    else:
        shapes = [shape]
    out = Mesh()
    for s in shapes:
        BRepMesh_IncrementalMesh(s.wrapped, lin, False, ang, True)
        for f in s.Faces():
            loc = TopLoc_Location()
            tri = BRep_Tool.Triangulation_s(f.wrapped, loc)
            if tri is None:
                continue
            trsf = loc.Transformation()
            prop = BRepGProp_Face(f.wrapped)
            nn = tri.NbNodes()
            V = np.empty((nn, 3)); N = np.empty((nn, 3))
            p, vec = gp_Pnt(), gp_Vec()
            bad = []
            for i in range(1, nn + 1):
                q = tri.Node(i).Transformed(trsf)
                V[i - 1] = (q.X(), q.Y(), q.Z())
                uv = tri.UVNode(i)
                prop.Normal(uv.X(), uv.Y(), p, vec)
                L = vec.Magnitude()
                if L < 1e-9:
                    bad.append(i - 1); N[i - 1] = 0
                else:
                    N[i - 1] = (vec.X() / L, vec.Y() / L, vec.Z() / L)
            rev = f.wrapped.Orientation() == TopAbs_REVERSED
            T = np.array([tri.Triangle(i).Get() for i in range(1, tri.NbTriangles() + 1)], int) - 1
            if rev:
                T = T[:, ::-1]
            # drop slivers, fix winding against the exact normals
            fn_ = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
            keep = np.linalg.norm(fn_, axis=1) > 1e-10
            T, fn_ = T[keep], fn_[keep]
            if len(T) == 0:
                continue
            if bad:  # apex of a cone and the like: average of the triangles around it
                for b in bad:
                    m = (T == b).any(axis=1)
                    v = fn_[m].sum(axis=0) if m.any() else np.array([0, 0, 1.0])
                    N[b] = v / max(np.linalg.norm(v), 1e-12)
            wrong = np.einsum('ij,ij->i', fn_, N[T].sum(axis=1)) < 0
            T[wrong] = T[wrong][:, ::-1]
            name = mat(FaceInfo(f, V, N)) if callable(mat) else mat
            if name:
                out.add(name, V, N, T)
    return out


def clean(mesh, tol=1e-5):
    """weld equal position+normal vertices, drop unused ones"""
    out = Mesh()
    for m, (v, n, t) in mesh.prims.items():
        key = np.round(np.hstack([v / tol, n / 2e-3])).astype(np.int64)
        _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
        inv = inv.reshape(-1)
        t = inv[t]
        ok = (t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])
        out.add(m, v[first], n[first], t[ok])
    return out


# ---------------------------------------------------------------- sketch helpers (cadquery)
def ring(ro, ri, z0, z1):
    return cq.Workplane('XY', origin=(0, 0, z0)).circle(ro).circle(ri).extrude(z1 - z0)


def disc(r, z0, z1, x=0, y=0):
    return cq.Workplane('XY', origin=(x, y, z0)).circle(r).extrude(z1 - z0)


def revolve(profile, close=True):
    """profile: [(r, z)] around the z axis"""
    w = cq.Workplane('XZ').polyline(profile)
    return w.close().revolve(360, (0, 0, 0), (0, 1, 0))


def poly(pts, z0, z1):
    return cq.Workplane('XY', origin=(0, 0, z0)).polyline(pts).close().extrude(z1 - z0)
