# Unlok Toolbox: quickstart

For artists picking up any scenes using scatters, roofs or other procedurals
from the Unlok Toolbox plugin for Maya.

![Palapa roof built with the Roof tool](images/roof_palapa.png)

## 1. Open the toolbox

1. Get [`UnlokToolbox.py`](https://github.com/UnlokMedia/UnlokMayaToolbox/blob/main/UnlokToolbox.py).
2. In Maya, open **Windows > General Editors > Script Editor** and a **Python** tab.
3. Paste the whole file and run it with Ctrl+Enter. The **Unlok Toolbox** window opens.
4. **Optional shelf button:** paste the file into the Python tab again, press **Ctrl+A** to select it all, then **middle-mouse-drag** it onto a shelf. To give the button an icon, download [UnlokToolbox_32.png](https://raw.githubusercontent.com/UnlokMedia/UnlokMayaToolbox/main/shelf/UnlokToolbox_32.png) (or the [64 px version](https://raw.githubusercontent.com/UnlokMedia/UnlokMayaToolbox/main/shelf/UnlokToolbox_64.png)). Then right-click the button > **Edit**, and pick the image under **Icon Name**.

More detail, including shelf buttons and scene scale, is in [Getting started](Getting-Started.md).

## 2. What you'll see in the scene

**`scatteredObjects####_GRP` and `scatterControl####_GRP`**

You'll probably see a lot of these. They come in matching pairs: `scatteredObjects0003_GRP` goes with `scatterControl0003_GRP`.

- **`scatteredObjects####_GRP`** holds the output geometry: the moss, grass, leaves and so on.
- **`scatterControl####_GRP`** holds what drives it.

The two are connected, but they can sit in different places in the Outliner. The scattered objects can go inside a published group while the controls stay outside it. Moving either one doesn't break the link.

**`_CTL` bounding boxes**

There will probably also be quite a few wireframe `_CTL` boxes (`scatteredObjects####_CTL`). Each one belongs to the scatter group with the same number. Select a `_CTL` box to select and control its scatter group without having to pick the output geometry.

![A scene with several scatter groups, each with its _CTL box](images/scene_ctl_boxes.png)

*The Maya viewport with three scatter groups, each in its own `_CTL` box (thin blue lines):*
- *Moss, grass and leaves on four ground tiles that were selected together, so one big box holds all four. It's selected here, so it shows green.*
- *Ivy on the columns.*
- *Moss on the wall.*

*Boxes can overlap. Click a box's edge to select that group.*

## 3. Editing a scatter

1. Select a `_CTL` box, or the scatter group itself.
2. In the toolbox, go to **Modeling > Scatter**. You'll see that group's **layers**, e.g. Moss, Grass, Leaves.
3. Click between the layers to edit each one on its own. Changes show straight away.
   - Tick a layer to turn it on or off.
   - Use **Pause** to make several changes before it regrows.
   - **Regrow** grows it again on the meshes as they are now, e.g. after the ground was edited.

**Layers stack up.** One scatter group can hold several layers, each grown on top of the ones below. The ground tiles' group above has three: moss, then grass on the moss, then leaves over both.

Each layer is its own mesh. Click a layer in the panel's **Layers** list, or click its mesh in the viewport, and the other one follows: the mesh is highlighted and the list shows the layer you're editing.

![Moss layer selected](images/stack_1_moss.png)

![Grass layer selected: the grass blades highlight, and Grass is picked in the Layers list](images/stack_2_grass.png)

![Leaves layer selected](images/stack_3_leaves.png)

**If a scatter doesn't respond**, check that it hasn't been **baked**. Baking turns a scatter group into plain meshes. That is sometimes needed for more manual edits, and once baked it no longer has layers to edit.

## 4. Adding dust, or scattering your own meshes

Both are layer types in **Modeling > Scatter**, and work like any other layer.

![Dust, hairs and fibres on a cassette recorder](images/dust_hero.jpg)

*Dust on a prop and the table around it. All the specks, hairs and fibres come from the tool. Rendered outside the toolbox, in Blender Cycles, with the hairs smoothed at render time.*

**Dust, hairs and fibres**

1. Select the mesh to put dust on.
2. Set **First layer** to **Dust** and press **New Scatter Group from Selected**. For a scatter group you already have, use **Add Layer** and pick one of the **Dust** entries.
3. Pick a preset: **Light dust** or **Dusty floor** for rooms, **Close-up: settled dust (small props)** for a hero prop like the one above.

The [Dust page](Dust.md#example-a-dusty-prop-in-close-up) has the full recipe for this shot.

**Your own meshes**

Scatter anything you've modelled: stones, screws, litter, twigs.

1. Select the surface, set **First layer** to **Custom meshes** and press **New Scatter Group from Selected**. Or use **Add Layer > Custom meshes (your own)** on a group you already have.
2. The layer starts empty. Select your meshes and press **Add as Separate** (each one scatters on its own) or **Add as One** (they're copied together as one clump).
3. Set how many with **Copies / m2**, then **Scale**, **Spin** and **Tilt** for variety.

Your UVs and shaders are kept. Keep the original meshes in the scene (hidden is fine) until you **Bake**, and press **Regrow** if you edit them. More in [Scatter your own meshes](Dust.md#scatter-your-own-meshes).

## 5. Guides for each tool

- [Getting started](Getting-Started.md)
  - [Run it](Getting-Started.md#run-it-any-machine)
  - [Shelf buttons](Getting-Started.md#make-a-shelf-button)
  - [The window](Getting-Started.md#the-window)
  - [Scale: decimetres](Getting-Started.md#scale-decimetres)
- [Scatter](Scatter.md): moss, grass, leaves, debris, ivy
  - [Basic flow](Scatter.md#basic-flow)
  - [Work light, then add detail](Scatter.md#work-light-then-add-detail)
  - [Controlling where it grows](Scatter.md#controlling-where-it-grows): blockers, slope limit, wall tops, patches
- [Dust, hairs and your own meshes](Dust.md): a close-up example, room presets, custom meshes
- [Roof](Roof.md): palm, thatch and other roofs
  - [Basic flow](Roof.md#basic-flow)
  - [Presets and Reset](Roof.md#presets)
  - [Settings artists use most](Roof.md#settings-artists-use-most): fringe, wind, ridge, tufts
- [Other tools](Other-Tools.md): Path Scatter, Bevel Resolver, Log Noise, Rope Lashing, Quad Fill, Smart UDIM, Renamer, Reframe
- [Tips and troubleshooting](Tips.md)
- [Full reference for every setting (README)](../../README.md)

**Scale:** scenes are in decimetres. They're set to "cm" in Maya, but the toolbox reads them as 1 unit = 10 cm. Don't change the scene unit.
