"""Pictures of Scatter's Dust presets and a Custom meshes layer, close up in a room's corner, and the panel (run
inside an interactive Maya).

    maya.exe -script tests/run_gui_dust_custom_pics.mel   (UNLOK_TEST_DIR set to this folder)

Pictures: $UNLOK_TEST_OUT (default tests/_out/dust_custom)."""
import os
import traceback

import maya.cmds as cmds

try:
    from PySide2 import QtWidgets
except ImportError:
    from PySide6 import QtWidgets

HERE = os.environ["UNLOK_TEST_DIR"]
OUT = os.environ.get("UNLOK_TEST_OUT") or os.path.join(HERE, "_out", "dust_custom")
if not os.path.isdir(OUT):
    os.makedirs(OUT)
src = open(os.path.join(HERE, "gui_leaf_pics.py")).read()
exec(compile(src[:src.index("def grow(")], "gui_leaf_pics", "exec"))  # pump, snap, look, shade (its helpers)
OUT = os.environ.get("UNLOK_TEST_OUT") or os.path.join(HERE, "_out", "dust_custom")
RGB = {"dust": (0.85, 0.82, 0.76), "grime": (0.07, 0.06, 0.05), "hairs": (0.05, 0.03, 0.02),
       "hairs_light": (0.9, 0.85, 0.75), "fibres": (0.25, 0.4, 0.75)}


def room():
    cmds.file(new=True, force=True)
    _SG.clear()
    floor = cmds.polyPlane(w=12, h=12, sx=2, sy=2, name="floor", ch=False)[0]
    a = cmds.polyCube(w=12, h=5, d=0.4, name="wallA", ch=False)[0]
    cmds.move(0, 2.5, -6.2, a)
    b = cmds.polyCube(w=0.4, h=5, d=12, name="wallB", ch=False)[0]
    cmds.move(-6.2, 2.5, 0, b)
    shade([floor], "pic_floor", (0.2, 0.17, 0.14))
    shade([a, b], "pic_wall", (0.3, 0.3, 0.28))
    cmds.setAttr("hardwareRenderingGlobals.multiSampleEnable", 1)
    cmds.setAttr("hardwareRenderingGlobals.ssaoEnable", 1)
    cmds.setAttr("persp.nearClipPlane", 0.01)
    cmds.setAttr("persp.focalLength", 50)
    return cmds.ls(cmds.group(floor, a, b, name="room_GRP"), long=True)[0]


def main():
    path = os.environ.get("UNLOK_TOOLBOX") or os.path.join(os.path.dirname(HERE), "UnlokToolbox.py")
    ns = {"__name__": "__main__", "__file__": path}
    with open(path) as f:
        exec(compile(f.read(), path, "exec"), ns)
    pump(10)
    persp = [p for p in cmds.getPanel(type="modelPanel") if cmds.modelPanel(p, q=True, camera=True) == "persp"][0]
    cmds.setFocus(persp)
    cmds.modelEditor(persp, e=True, displayAppearance="smoothShaded", grid=False, headsUpDisplay=False,
                     cameras=False, wireframeOnShaded=False, twoSidedLighting=True, locators=False)
    for name in ns["SC_PRESETS"]["Dust"]:
        grp = room()
        rep = ns["create_scatter_group"]([grp], "Dust", ns["sc_quick_settings"]("Dust", name), select=False)
        for key, node in ns["sc_parts"](rep["root"]).items():
            shade(node, "pic_" + key.split("/")[1], RGB[key.split("/")[1]])
        cmds.hide(ns["sc_box"](rep["root"]))
        look((-5.0, 0.0, -5.0), (-3.4, 1.8, -2.8))
        snap(name.replace(" ", "_") + ".png")

    # custom meshes: pebbles and a brick bit as separate, a twig with its leaves as one; the panel beside it
    grp = room()
    peb = [cmds.polySphere(r=r, sx=7, sy=5, name="stoneGrey_C_pebble000%d_GEP" % i, ch=False)[0]
           for i, r in enumerate((0.16, 0.24), 1)]
    for i, p in enumerate(peb):
        cmds.xform(p, scale=(1.3, 0.6, 1), translation=(12 + i, 0, 0))
    shade(peb, "stoneGrey_MAT", (0.55, 0.54, 0.5))
    brick = cmds.polyCube(w=0.4, h=0.2, d=0.25, name="brickRed_C_bit0001_GEP", ch=False)[0]
    cmds.move(14, 0, 0, brick)
    shade([brick], "brickRed_MAT", (0.6, 0.2, 0.1))
    stem = cmds.polyCylinder(r=0.03, h=1.2, sx=5, sy=1, axis=(1, 0, 0), name="woodBrown_C_twig0001_GEP", ch=False)[0]
    cmds.move(16, 0, 0, stem)
    leaves = [cmds.polyPlane(w=0.3, h=0.14, sx=2, sy=1, name="leafGreen_C_leaf000%d_GEP" % i, ch=False)[0]
              for i in (1, 2)]
    for i, l in enumerate(leaves):
        cmds.xform(l, translation=(15.8 + 0.4 * i, 0.05, 0.12 - 0.24 * i), rotation=(15 - 30 * i, 60, 0))
    shade([stem], "woodBrown_MAT", (0.3, 0.18, 0.08))
    shade(leaves, "leafGreen_MAT", (0.2, 0.5, 0.12))
    import __main__
    ns["show"]()
    pump(20)
    window = getattr(__main__, ns["REGISTRY_KEY"])["window"]
    panel = [p for p in window.panels() if p.TOOL_NAME == "Scatter"][0]
    names = [window.tabs.tabText(i) for i in range(window.tabs.count())]
    window.tabs.setCurrentIndex(names.index("Modeling"))
    [b for b in window.pages[names.index("Modeling")].findChildren(QtWidgets.QPushButton)
     if b.text() == "Scatter"][0].click()
    pump(20)
    s = ns["sc_quick_settings"]("Custom meshes", "Scattered")
    s["meshes"] = 25.0
    root = ns["create_scatter_group"]([grp], "Custom meshes", s, select=True)["root"]
    panel._sync_from_selection()
    cmds.select(peb, brick)
    panel._sync_from_selection()
    panel.add_sources(False)
    cmds.select(stem, leaves)
    panel._sync_from_selection()
    panel.add_sources(True)
    pump(20)
    with open(os.path.join(OUT, "status.txt"), "w") as f:
        f.write(panel.status.text())
    panel.step_look.grab().save(os.path.join(OUT, "panel_custom.png"))
    cmds.hide(ns["sc_box"](root))
    cmds.select(clear=True)
    look((-3.6, 0.0, -3.6), (0.5, 4.2, 1.8))
    snap("custom_meshes.png")


try:
    main()
except Exception:
    traceback.print_exc()
if os.environ.get("UNLOK_TEST_QUIT") == "1":
    cmds.quit(force=True)
