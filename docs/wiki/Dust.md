# Dust, hairs and your own meshes (Modeling > Scatter)

[Back to Scatter](Scatter.md) | Full reference: [README, Scatter](../../README.md#modeling--scatter)

Two Scatter layer types for set dressing: **Dust** (fine dust, loose hairs and fibres) and **Custom meshes** (scatter anything you've modelled).

![Dust on a cassette recorder](images/dust_hero.jpg)

*Dust layer, preset "Close-up: settled dust (small props)", with depth of field. Every speck and fibre is geometry from the tool. Exported from Maya as Alembic and rendered in Blender Cycles, with the hairs and fibres smoothed at render time; the shaders and lights are not part of the toolbox.*

## Example: a dusty prop in close-up

![Macro shot of the same prop](images/dust_macro.jpg)

![The same shot without and with the dust layers](images/dust_before_after.jpg)

*Left: the prop as it was. Right: with two Dust layers, one on the prop and one on the table.*

1. Select the prop's mesh.
2. In **Modeling > Scatter**, set the **First layer** type to **Dust** and press **New Scatter Group from Selected**.
3. Pick the preset **Close-up: settled dust (small props)**.
4. Lower **Slope limit** to about 45, so dust settles on top and not down the sides.
5. Select the table top around the prop and make a second scatter group with a thinner dust (here 220,000 specks, 7,000 fibres and 400 hairs per m2).
6. Assign your shaders to the parts (table below) and render. For extreme close-ups, smooth the hair and fibre meshes at render time (subdivision, 2 or 3 steps): the tool keeps them light, so tight curls can show slight corners. Smoothing also thins them by about a third, so raise **Hair width** and **Fibre width** a little if you need to.

What makes the shot work:

- **Light:** a low sun from behind the prop, so the grains catch it and throw shadows. Dust nearly disappears under flat front light.
- **Something blocking part of the sun:** the shadow's edge shows the same dust lit and unlit.
- **Shallow focus:** turn on depth of field on the camera and focus on a line across the top of the prop.

| Setting | Close-up value | What it does |
| --- | --- | --- |
| **Dust / m2** | 900,000 | About 18,000 specks on this recorder |
| **Speck size** | 0.00022 m | About a fifth of a millimetre |
| **Fibres / m2** | 22,000 | The short curled lint |
| **Hairs / m2** | 1,500 | The few long strands |
| **Grain thickness** | 0.7 | Solid grains, not flat crumbs |
| **Round hairs** | on | Thin tubes, not flat ribbons |
| **Lift** | 0.5 | Some fibres arch off the surface |

**The close-up preset is for small props only.** On a whole room it would be millions of specks, so the tool pauses with a message. For rooms, use the presets below.

### What it costs

| Surface | Specks | Hairs | Fibres | Time to grow |
| --- | --- | --- | --- | --- |
| The recorder (24 x 13 cm) | 17,831 | 36 | 475 | 2.8 s |
| Table patch (50 x 50 cm) | 42,743 | 88 | 1,405 | 6.4 s |

Measured in Maya 2024 on a Threadripper 7960X, detail High.

## Presets for rooms and sets

| Preset | Good for | Specks | Hairs | Fibres | Time to grow |
| --- | --- | --- | --- | --- | --- |
| **Light dust** | A lived-in room | 3,252 | 52 | 167 | 3.6 s |
| **Dusty floor** | An unswept room | 28,782 | 199 | 1,208 | 6.6 s |
| **Corners and skirting** | Dust where a broom misses | 9,674 | 107 | 540 | 5.4 s |
| **Dust bunnies** | Clumps under furniture | 14,444 | 795 | 3,261 | 7.0 s |
| **Stray hairs** | Bathrooms, sofas | 0 | 405 | 0 | 3.6 s |
| **Pet hair** | Rugs, beds | 0 | 1,172 | 0 | 3.9 s |
| **Lint and fibres** | Cloth, carpets | 1,333 | 0 | 1,802 | 4.1 s |
| **Fine grime** | Workshops, shelves | 35,087 | 0 | 0 | 5.8 s |

Same machine, on a small test room.

Start light: dust is hard to see from a few metres away, so only add more where the camera gets close.

## Settings artists use most

| Want | Use |
| --- | --- |
| More or less of each | **Dust / m2**, **Hairs / m2**, **Fibres / m2** |
| Dust bunnies | **Clumping** up, **Clump spacing** for how far apart |
| Dust along skirting and in corners | **Where it gathers**: **Walls**, **Corners** |
| Darker grime | **Dark specks** |
| Pale or dark hair | **Light hairs** |
| Hairs as curves for a hair shader | **Curves** |

Each colour is its own mesh, so each can have its own shader:

| Part | What it is |
| --- | --- |
| `dustLight`, `dustDark` | Pale dust and dark grime |
| `hairLight`, `hairDark` | Pale and dark hairs |
| `fibreCloth` | Lint and fibres |

## Scatter your own meshes

![Custom meshes scattered on a floor](images/custom_meshes.png)

1. Add a **Custom meshes** layer. It stays empty until you add something.
2. Select your meshes and press one of these:
   - **Add as Separate**: each mesh scatters on its own.
   - **Add as One**: they scatter together as one clump.
3. Set **Copies / m2**, **Scale**, **Spin**, **Tilt**, **Sink** and **Spacing**.

![Custom meshes panel](images/custom_panel.png)

- Copies become one plain mesh per material, with your UVs, shaders and hard edges.
- Edited one of your meshes? Press **Regrow**.
- Keep the originals in the scene until you **Bake**. Hidden is fine.

## Credits

The example uses free CC0 assets from [Poly Haven](https://polyhaven.com): [Cassette Player](https://polyhaven.com/a/cassette_player), [Wood Table 001](https://polyhaven.com/a/wood_table_001) and the [Lythwood Room](https://polyhaven.com/a/lythwood_room) HDRI.
