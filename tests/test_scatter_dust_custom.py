"""Headless test: Scatter's Dust and Custom meshes layers (mayapy).

    mayapy tests/test_scatter_dust_custom.py

The user (2026-12-22): "lets add some dust capability/ presets. Small scale
dust, hairs, fibres, plenty of control" and "the ability to select a bunch
of meshes and either 'add all as separate' or 'add as one mesh' or
something, then scatter from those". UNLOK_OLD_TOOLBOX: an older copy, whose
other layer types must build exactly the same.
"""
import math
import os
import sys
import tempfile
import time
import traceback

from PySide2 import QtWidgets
APP = QtWidgets.QApplication(sys.argv)
import maya.standalone  # noqa: E402
maya.standalone.initialize(name="python")
import maya.cmds as cmds  # noqa: E402
import maya.api.OpenMaya as om  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLBOX = os.environ.get("UNLOK_TOOLBOX") or os.path.join(os.path.dirname(HERE), "UnlokToolbox.py")
OLD = os.environ.get("UNLOK_OLD_TOOLBOX")
RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print("%s  %s  %s" % ("PASS" if cond else "FAIL", name, detail))
    sys.stdout.flush()


def load(path):
    tb = {"__name__": "unlok_test", "__file__": path}
    with open(path) as f:
        exec(compile(f.read(), path, "exec"), tb)
    return tb


def yard():
    """A 4 x 4 m floor (decimetres) with two walls and a crate."""
    cmds.file(new=True, force=True)
    floor = cmds.polyPlane(w=40, h=40, sx=4, sy=4, name="floor", ch=False)[0]
    a = cmds.polyCube(w=40, h=10, d=1, name="wallA", ch=False)[0]
    cmds.move(0, 5, -20.5, a)
    b = cmds.polyCube(w=1, h=10, d=40, name="wallB", ch=False)[0]
    cmds.move(-20.5, 5, 0, b)
    c = cmds.polyCube(w=6, h=4, d=6, name="crate", ch=False)[0]
    cmds.move(6, 2, 5, c)
    return cmds.ls(cmds.group(floor, a, b, c, name="yard_GRP"), long=True)[0]


def fn_of(node):
    return om.MFnMesh(om.MSelectionList().add(node).getDagPath(0))


def pts_of(node):
    return [(p.x, p.y, p.z) for p in fn_of(node).getPoints(om.MSpace.kWorld)]


def parts_of(tb, root, lid):
    return dict((k.split("/")[1], n) for k, n in tb["sc_parts"](root).items() if k.split("/")[0] == lid)


def mat(tb, root, lid, name):
    return [n for n in parts_of(tb, root, lid).values() if n.split("|")[-1].startswith(name)][0]


def group(tb, grp, typ, over, clean=True):
    s = tb["sc_start_settings"](typ)
    s.update(over)
    rep = tb["create_scatter_group"]([grp], typ, s, select=False)
    root = rep["root"]
    return rep, root, tb["sc_data"](root)["layers"][0]["id"]


def unchanged(tb):
    old = load(OLD)
    for typ in [t for t in old["SC_TYPES"] if t != "Custom meshes"]:  # (empty until meshes are picked)
        got = []
        for t in (old, tb):
            grp = yard()
            t["mi_clear_caches"]()
            rep, root, _ = group(t, grp, typ, {"detail": "Proxy"})
            got.append(sorted((k, pts_of(n)) for k, n in t["sc_parts"](root).items()))
        check("%s builds as before" % typ, got[0] == got[1] and got[0], "%d parts" % len(got[0]))


def dust(tb):
    check("every quick pick names a preset", all(q is None or (q[2] in tb["SC_PRESETS"][q[1]] and
          q[3] in tb["SC_PRESETS"][q[1]]) for q in tb["SC_QUICK"]))
    for name in tb["SC_PRESETS"]["Dust"]:
        if name.startswith("Close-up"):
            continue  # (for a small prop: closeup())
        grp = yard()
        tb["mi_clear_caches"]()
        t0 = time.time()
        rep = tb["create_scatter_group"]([grp], "Dust", tb["sc_quick_settings"]("Dust", name), select=False)
        took = time.time() - t0
        ps = tb["sc_parts"](rep["root"])
        nv = sum(cmds.polyEvaluate(n, vertex=True) for n in ps.values())
        far = 0.0
        surf = tb["_MiSurface"](tb["sc_surfaces"](tb["sc_data"](rep["root"])))
        off = 0
        for n in ps.values():
            for p in pts_of(n)[::7]:
                d = surf.closest(p)[0]
                far = max(far, d)
                off += d > 0.02
        check("Dust preset %s lies on the surface" % name, ps and
              far < (0.2 if tb["SC_PRESETS"]["Dust"][name].get("dust_clump", 0) > 0.5 else 0.05) and not rep["capped"],
              "%.2f s, %d verts, %d nodes, dust %d hairs %d fibres %d, furthest %.2f mm off" % (
                  took, nv, len(ps), rep["dust"], rep["hairs"], rep["fibres"], far * 100))
        if name == "Light dust":
            check("Light dust is light", nv < 40000 and took < 6.0, "%d verts, %.2f s" % (nv, took))

    # facing up off the floor, whole range of colour mix, clumping, amounts
    grp = yard()
    rep, root, lid = group(tb, grp, "Dust", {"hair_light": 0.0, "dust_dark": 0.0, "slope": 20.0})
    ps = parts_of(tb, root, lid)
    check("colour mix 0: only light dust and dark hairs", set(ps) == {"dust", "hairs", "fibres"}, sorted(ps))
    down = sum(1 for n in ps.values() for f in range(0, fn_of(n).numPolygons, 5)
               if fn_of(n).getPolygonNormal(f, om.MSpace.kWorld).y < 0.5)
    check("everything faces up", down == 0, down)
    check("nothing stands up", sum(min(abs(p[1] - y) for y in (0, 4, 10)) > 0.05 for n in ps.values() for p in pts_of(n)) <
          0.02 * sum(len(pts_of(n)) for n in ps.values()))
    names = [n.split("|")[-1] for n in ps.values()]
    check("named by material", any(n.startswith("dustLight_C_scatteredObjects") for n in names), names)
    base = rep["dust"]
    rep = tb["sc_update"](root, lid, {"dust_dark": 1.0, "hair_light": 1.0})
    check("colour mix 1", set(parts_of(tb, root, lid)) == {"grime", "hairs_light", "fibres"},
          sorted(parts_of(tb, root, lid)))
    check("colour mix keeps the amount", rep["dust"] == base, (rep["dust"], base))

    def tight(root, lid):
        """Mean distance from a hair / speck to its 5th nearest speck."""
        pts = pts_of(parts_of(tb, root, lid)["grime"])[::17][:900]
        return sum(sorted(math.dist(p, q) for q in pts)[5] for p in pts[::5]) / len(pts[::5])
    even = tight(root, lid)
    rep = tb["sc_update"](root, lid, {"dust_clump": 1.0, "dust_clump_size": 0.4})
    check("Clumping draws it together", tight(root, lid) < 0.75 * even, "%.2f -> %.2f" % (even, tight(root, lid)))
    check("Clumping keeps the amount", rep["dust"] > 0.9 * base, (rep["dust"], base))
    tb["sc_update"](root, lid, {"dust_clump": 0.0, "to_walls": 1.0, "to_walls_reach": 0.3})
    P = pts_of(parts_of(tb, root, lid)["grime"])
    near = sum(1 for x, y, z in P if min(x + 20, z + 20) < 3.5 or (-0.5 < x < 12.5 and -1.5 < z < 11.5)) / float(len(P))
    check("Walls 1 sends it along the walls", near > 0.97, "%.3f" % near)
    lens = {}
    for L in (0.02, 0.08):
        tb["sc_update"](root, lid, {"hair_length": L, "hair_curl": 0.0, "hair_kink": 0.0, "to_walls": 0.0,
                                    "size_var": 0.0})
        sp = tb["strand_spines"](tb["_sc_read_part"](parts_of(tb, root, lid)["hairs_light"]))
        lens[L] = sorted(sum(math.dist(a, b) for a, b in zip(s[0], s[0][1:])) for s in sp)[len(sp) // 2]
    check("Hair length is metres", abs(lens[0.02] - 0.2) < 0.03 and abs(lens[0.08] - 0.8) < 0.08, lens)
    hairs = tb["sc_update"](root, lid, {})["hairs"]
    tb["sc_update"](root, lid, {"curves": True})
    crv = [n for n in cmds.listRelatives(root, allDescendents=True, fullPath=True, type="nurbsCurve") or []
           if "hairLight" in n]
    check("Curves writes hairs as curves", len(crv) == hairs, (len(crv), hairs))
    check("Curves leaves the specks a mesh", "grime" in parts_of(tb, root, lid)
          and "hairs_light" not in parts_of(tb, root, lid))
    tb["bake_scatter"]([root])
    check("bakes", not tb["is_scatter"](root))


def closeup(tb):
    """The macro look: solid grains, round hairs, some arching up; on a small
    prop, and stopped on a room."""
    def prop():
        cmds.file(new=True, force=True)
        return cmds.ls(cmds.polyCube(w=1.3, h=0.5, d=2.4, sx=2, sz=4, name="prop", ch=False)[0], long=True)[0]
    name = [n for n in tb["SC_PRESETS"]["Dust"] if n.startswith("Close-up")][0]
    s = tb["sc_quick_settings"]("Dust", name)
    tb["mi_clear_caches"]()
    t0 = time.time()
    rep = tb["create_scatter_group"]([prop()], "Dust", s, select=False)
    took, root = time.time() - t0, rep["root"]
    lid = tb["sc_data"](root)["layers"][0]["id"]
    ps = parts_of(tb, root, lid)
    check("Close-up on a small prop", rep["dust"] > 3000 and rep["fibres"] > 80 and not rep["capped"] and took < 10.0,
          "%.2f s, dust %d hairs %d fibres %d, %d verts" % (
              took, rep["dust"], rep["hairs"], rep["fibres"], sum(cmds.polyEvaluate(n, vertex=True) for n in ps.values())))
    hs = [p[1] - 0.25 for p in pts_of(ps["dust"])]
    cells = {}
    for p in pts_of(ps["dust"])[::15]:  # the prop's top in 2 cm squares
        if p[1] > 0.24:
            k = (max(0, min(5, int((p[0] + 0.65) / 0.2166))), max(0, min(11, int((p[2] + 1.2) / 0.2))))
            cells[k] = cells.get(k, 0) + 1
    lo, mean = min(cells.values()), sum(cells.values()) / 72.0
    check("even cover, no bare squares", len(cells) == 72 and lo > 0.3 * mean, (len(cells), lo, round(mean, 1)))
    check("grains are solid and sit on it", 0.001 < max(hs) < 0.02 and -0.002 < min(hs) < 0.0005, (min(hs), max(hs)))
    fn = fn_of(ps["dust"])
    caps = [f for f in range(fn.numPolygons) if fn.polygonVertexCount(f) > 4]  # (all wound alike)
    down = sum(1 for f in caps if fn.getPolygonNormal(f, om.MSpace.kWorld).y < 0.5)
    check("grains face out", caps and down == 0, (down, len(caps)))
    fn = fn_of(ps["fibres"])
    P, bad = fn.getPoints(om.MSpace.kWorld), 0
    for f in range(0, fn.numPolygons, 7):  # a tube's face points away from the middle of its segment
        v = fn.getPolygonVertices(f)
        a = min(v) // 4 * 4
        mid = sum((om.MVector(P[i]) for i in range(a, a + 8)), om.MVector()) / 8.0
        fc = sum((om.MVector(P[i]) for i in v), om.MVector()) / 4.0
        bad += (fc - mid) * om.MVector(fn.getPolygonNormal(f, om.MSpace.kWorld)) <= 0
    check("round hairs face out", bad < 0.01 * fn.numPolygons, (bad, fn.numPolygons))
    up = max(p[1] - 0.25 for p in pts_of(ps["fibres"]))
    n = rep["fibres"] + rep["hairs"]
    rep = tb["sc_update"](root, lid, {"hair_lift": 0.0})
    flat = max(p[1] - 0.25 for p in pts_of(parts_of(tb, root, lid)["fibres"]))
    check("Lift arches fibres up, 0 lies flat", up > 0.01 and flat < 0.003, (up, flat))
    check("Lift keeps the amount", rep["fibres"] + rep["hairs"] == n)
    tb["sc_update"](root, lid, {"curves": True})
    crv = cmds.listRelatives(root, allDescendents=True, type="nurbsCurve") or []
    check("Curves reads round hairs too", len(crv) == n, (len(crv), n))
    grp = yard()
    _, root, lid = group(tb, grp, "Dust", {})
    t0 = time.time()
    rep = tb["sc_update"](root, lid, dict(tb["SC_PRESETS"]["Dust"][name]))
    check("on a whole room it stops instead of hanging", rep.get("stopped") and time.time() - t0 < 10.0,
          "%.1f s, %s" % (time.time() - t0, rep.get("stopped")))
    tb["_SC_HOLD"]["on"] = False


def picks():
    """A soft pebble, a hard cube with a shader, a two-mesh twig, away from the yard."""
    peb = cmds.polySphere(r=0.4, sx=8, sy=6, name="stoneGrey_C_pebble0001_GEP", ch=False)[0]
    cmds.move(60, 3, 0, peb)
    cube = cmds.polyCube(w=0.6, h=0.3, d=0.4, name="brickBit", ch=False)[0]
    cmds.move(63, 0, 0, cube)
    cmds.polySoftEdge(cube, angle=0, ch=False)
    mat = cmds.shadingNode("lambert", asShader=True, name="brickRed_MAT")
    sg = cmds.sets(renderable=True, noSurfaceShader=True, empty=True, name="brickRed_SG")
    cmds.connectAttr(mat + ".outColor", sg + ".surfaceShader")
    cmds.sets(cube, edit=True, forceElement=sg)
    return [cmds.ls(n, long=True)[0] for n in (peb, cube)], sg


def custom(tb):
    grp = yard()
    (peb, cube), sg = picks()
    rep, root, lid = group(tb, grp, "Custom meshes", {"meshes": 6.0})
    check("no picks: grows nothing, no error", rep["copies"] == 0 and not tb["sc_parts"](root))
    before = len(cmds.ls(dag=True))
    t0 = time.time()
    rep = tb["sc_set_sources"](root, lid, add=[peb, cube])
    n = rep["copies"]
    ps = parts_of(tb, root, lid)
    check("Add as Separate: two variants", len(tb["sc_sources"](tb["sc_data"](root)["layers"][0])) == 2 and n > 20,
          "%d copies in %.2f s" % (n, time.time() - t0))
    check("one mesh per material, no node per copy", len(ps) == 2 and len(cmds.ls(dag=True)) - before <= 4)
    by = dict((p.split("|")[-1].split("_")[0], p) for p in ps.values())
    check("parts named by the picks' materials", set(by) == {"stoneGrey", "brickRed"}, sorted(by))
    a, b = cmds.polyEvaluate(by["stoneGrey"], v=True), cmds.polyEvaluate(by["brickRed"], v=True)
    np_ = cmds.polyEvaluate(peb, v=True)
    check("whole copies", a % np_ == 0 and b % 8 == 0 and a // np_ + b // 8 == n, (a // np_, b // 8, n))
    check("keeps the pick's shader", tb["_sc_sg"](by["brickRed"]) == sg)
    f = fn_of(by["brickRed"])
    check("keeps hard edges", not any(f.isEdgeSmooth(e) for e in range(f.numEdges)))
    f = fn_of(by["stoneGrey"])
    g = fn_of(peb)
    k = f.numEdges // g.numEdges
    check("keeps the pebble's edges as they were", sum(not f.isEdgeSmooth(e) for e in range(f.numEdges)) ==
          k * sum(not g.isEdgeSmooth(e) for e in range(g.numEdges)))
    check("keeps the pick's UVs", set((round(u, 4), round(v, 4)) for u, v in zip(*f.getUVs())) ==
          set((round(u, 4), round(v, 4)) for u, v in zip(*fn_of(peb).getUVs())))
    P = pts_of(by["brickRed"])
    f = fn_of(by["brickRed"])
    out = 0
    for i in range(0, len(P), 8):
        c = [sum(p[k] for p in P[i:i + 8]) / 8.0 for k in range(3)]
        for q in range(i // 8 * 6, i // 8 * 6 + 6):
            v = P[f.getPolygonVertices(q)[0]]
            nn = f.getPolygonNormal(q, om.MSpace.kWorld)
            out += (v[0] - c[0]) * nn.x + (v[1] - c[1]) * nn.y + (v[2] - c[2]) * nn.z <= 0
    check("not mirrored (faces point out)", out == 0, out)

    def sizes():
        P = pts_of(mat(tb, root, lid, "brickRed"))
        return [math.dist(P[i], P[i + 1]) for i in range(0, len(P), 8)]
    tb["sc_update"](root, lid, {"mesh_scale": 2.0, "mesh_scale_var": 0.0})
    z = sizes()
    check("Scale", max(abs(v - 1.2) for v in z) < 1e-3, (min(z), max(z)))
    tb["sc_update"](root, lid, {"mesh_scale": 1.0, "mesh_scale_var": 1.0})
    z = sizes()
    check("Scale variation", max(z) / min(z) > 2.0, (min(z), max(z)))
    tb["sc_update"](root, lid, {"mesh_scale_var": 0.0, "mesh_spin": 0.0, "mesh_tilt": 0.0, "mesh_align": 0.0,
                                "mesh_sink": 0.0})
    P = pts_of(mat(tb, root, lid, "brickRed"))
    C0 = pts_of(cube)
    check("no randomness: copies as modelled", all(math.dist([P[i + k][j] - P[i][j] for j in range(3)],
          [C0[k][j] - C0[0][j] for j in range(3)]) < 1e-3 for i in range(0, len(P), 8) for k in range(8)))
    feet = [min(p[1] for p in P[i:i + 8]) for i in range(0, len(P), 8)]
    check("they stand on the ground", all(min(abs(y), abs(y - 4), abs(y - 10)) < 1e-3 for y in feet))
    rep = tb["sc_update"](root, lid, {"meshes": 80.0, "mesh_gap": 1.0, "coverage": 1.0})
    tight = rep["copies"]
    rows = [(P2[i:i + 8]) for P2 in [pts_of(mat(tb, root, lid, "brickRed"))] for i in range(0, len(P2), 8)]
    mid = [[sum(p[k] for p in r) / 8.0 for k in range(3)] for r in rows]
    close = min(math.dist(a, b) for i, a in enumerate(mid) for b in mid[:i])
    free = tb["sc_update"](root, lid, {"mesh_gap": 0.0})["copies"]
    check("Spacing 1 never overlaps", close >= math.hypot(0.6, 0.4) - 1e-3 and tight < free,
          "closest %.3f, %d copies vs %d" % (close, tight, free))

    # editing a picked mesh, one Ctrl+Z, remove, duplicate
    tb["sc_update"](root, lid, {"meshes": 6.0})
    cmds.setAttr(cube + ".scaleX", 3)
    tb["sc_regrow"](root)
    check("a picked mesh scaled: copies follow", abs(sizes()[0] - 1.8) < 1e-3, sizes()[0])
    cmds.undoInfo(state=True)
    tb["sc_set_sources"](root, lid, remove=[0])
    check("Remove drops the variant and its mesh", list(parts_of(tb, root, lid).values())[0].split("|")[-1]
          .startswith("brickRed") and len(parts_of(tb, root, lid)) == 1, parts_of(tb, root, lid))
    cmds.undo()
    tb["sc_sync"]()
    check("Ctrl+Z brings it back", len(parts_of(tb, root, lid)) == 2)
    rep = tb["sc_set_sources"](root, lid, add=[peb, cube], as_one=True, clear=True)
    layer = tb["sc_data"](root)["layers"][0]
    ps = parts_of(tb, root, lid)
    cnt = [cmds.polyEvaluate(mat(tb, root, lid, "stoneGrey"), v=True) // np_, cmds.polyEvaluate(mat(tb, root, lid, "brickRed"), v=True) // 8]
    check("Add as One: one variant, both meshes in every copy", len(tb["sc_sources"](layer)) == 1 and
          cnt == [rep["copies"]] * 2, cnt)
    rep2, lid2 = tb["sc_add_layer"](root, None, copy_of=lid)
    check("Duplicate keeps the picks", len(parts_of(tb, root, lid2)) == 2)

    # a pick with two materials: a mesh for each
    two = cmds.ls(cmds.polyCube(w=0.5, h=0.5, d=0.5, name="twoMats", ch=False)[0], long=True)[0]
    cmds.move(66, 0, 0, two)
    m2 = cmds.shadingNode("lambert", asShader=True, name="paintBlue_MAT")
    sg2 = cmds.sets(renderable=True, noSurfaceShader=True, empty=True, name="paintBlue_SG")
    cmds.connectAttr(m2 + ".outColor", sg2 + ".surfaceShader")
    cmds.sets(two + ".f[0:3]", edit=True, forceElement=sg)
    cmds.sets(two + ".f[4:5]", edit=True, forceElement=sg2)
    rep, root3, lid3 = group(tb, grp, "Custom meshes", {})
    rep = tb["sc_set_sources"](root3, lid3, add=[two])
    faces = [cmds.polyEvaluate(mat(tb, root3, lid3, x), face=True) for x in ("brickRed", "paintBlue")]
    check("two materials on a pick: split, both shaders kept", faces == [4 * rep["copies"], 2 * rep["copies"]] and
          tb["_sc_sg"](mat(tb, root3, lid3, "paintBlue")) == sg2, faces)
    tb["bake_scatter"]([root3])

    # picks inside the surface group are never grown on
    cmds.parent(peb, grp)
    peb = cmds.ls("*pebble*", long=True, type="transform")[0]
    check("a pick inside the surface group isn't a surface", peb not in tb["sc_surfaces"](tb["sc_data"](root)))

    # open again: read back, then an edit; bake
    tb["sc_regrow"](root)
    path = os.path.join(tempfile.mkdtemp(), "custom.ma").replace("\\", "/")
    cmds.file(rename=path)
    cmds.file(save=True, type="mayaAscii")
    cmds.file(path, open=True, force=True)
    for c in ("_SC_LAST", "_SC_SURF", "_SC_WROTE", "_SC_BUILT", "_SC_PREV"):
        tb[c].clear()
    root = tb["sc_groups"]()[0]
    rep = tb["sc_update"](root, lid2, {"meshes": 3.0})
    check("opened again: the other layer is read back", rep["read"] == 1 and len(tb["sc_parts"](root)) == 4,
          (rep["read"], len(tb["sc_parts"](root))))
    peb, cube = cmds.ls("*pebble*", long=True, type="transform")[0], cmds.ls("brickBit", long=True)[0]
    cmds.delete(peb, cube)
    n0 = len(tb["sc_parts"](root))
    tb["bake_scatter"]([root])
    meshes = cmds.listRelatives(root, children=True, fullPath=True)
    check("Bake keeps plain meshes (picks deleted)", n0 == len(meshes) and not tb["is_scatter"](root)
          and all(cmds.polyEvaluate(m, v=True) for m in meshes), len(meshes))


def panel(tb):
    grp = yard()
    (peb, cube), sg = picks()
    w = tb["ScatterPanel"]()
    w.show()
    cmds.select(grp)
    w._sync_from_selection()
    w.new_group()
    w.add_layer("Dust")
    check("panel: Dust layer", w._type() == "Dust" and w.preset_combo.currentText() == "Light dust",
          w.preset_combo.currentText())
    w.add_layer("Custom meshes")
    check("panel: Custom meshes layer asks for picks", w._type() == "Custom meshes" and
          "Add as" in w.next_banner.findChild(QtWidgets.QLabel).parent().findChildren(QtWidgets.QLabel)[-1].text()
          or "PICK MESHES" in " ".join(l.text() for l in w.next_banner.findChildren(QtWidgets.QLabel)))
    cmds.select(peb, cube)
    w._sync_from_selection()
    check("panel: picking meshes to add doesn't lock it", w.step_look.isEnabled())
    w.add_sources(False)
    check("panel: Add as Separate lists two", w.src_list.count() == 2, w.status.text())
    w.add_sources(True)
    check("panel: Add as One adds a row", w.src_list.count() == 3 and "As one" in w.src_list.item(2).text())
    w.src_list.item(0).setSelected(True)
    w.remove_sources()
    check("panel: Remove", w.src_list.count() == 2)
    w.preset_combo.setCurrentIndex(w.preset_combo.findText("Tumbled"))
    w.load_preset()
    check("panel: a preset keeps the picks", w.src_list.count() == 2 and w.f["Custom meshes"]["mesh_tilt"].value() == 60)
    # other layers still lock
    w._lid = [l["id"] for l in tb["sc_data"](w._root)["layers"] if l["type"] == "Dust"][0]
    w._unlocked = False
    w._refresh()
    check("panel: other layers still lock on other meshes", not w.step_look.isEnabled())
    w.shutdown()


try:
    TB = load(TOOLBOX)
    only = [x for x in os.environ.get("UNLOK_ONLY", "").split(",") if x]
    for fn in ([unchanged] if OLD else []) + [dust, closeup, custom, panel]:
        if only and fn.__name__ not in only:
            continue
        try:
            fn(TB)
        except Exception:
            traceback.print_exc()
            check("%s ran" % fn.__name__, False)
finally:
    bad = [n for n, ok in RESULTS if not ok]
    print("%d checks, %d failed %s" % (len(RESULTS), len(bad), bad))
    sys.stdout.flush()
    cmds.file(new=True, force=True)
    maya.standalone.uninitialize()
    os._exit(1 if bad else 0)
