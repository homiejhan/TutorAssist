# 3-D graphs, shapes and Calculus volumes (TutorAssist)

Three additions to the Worksheet Studio format, drawn by the app:

| You need | Write |
|---|---|
| The shaded region R between curves, with a representative rectangle (area problems) | `region ...` and `slice at ...` lines in an ordinary `[graph]` |
| A solid of revolution (disks, washers, shells) or a solid with known cross sections | a `[solid] ... [/solid]` block |
| A surface z = f(x, y), a space curve, points or vectors in space, planes, or see-through shapes (box, sphere, cylinder, cone, frustum, washer) | a `[graph3d] ... [/graph3d]` block (short form `[3d] ... [/3d]`) |

All three follow the `[graph]` placement rules: a block goes inside a problem, a
sub-part, a `[box]` or an answer-key entry, with its tags on their own lines, and
consecutive blocks separated only by blank lines sit side by side. Options go in a bracket
at the end of a line. Colors are `navy blue red green orange purple gold gray black`.

**Expressions** are the `[graph]` ones (implicit multiplication, `^`, `|x|`, `sqrt`,
`sin`, `ln`, `pi`, `\frac`, ...) plus `min(a, b)` and `max(a, b)`. The variables are
`x` (and `y`) for curves and surfaces, `t` for space curves, and `u`, `v` for parametric
surfaces.

**Before you write a region**, work out its interval from the problem (intersection
points, the given lines) and check the answer with the Verification Standard, exactly
as for any other problem. The picture shows the region you describe, so if your
interval is wrong the picture is wrong too.

---

## 1. Region R in a 2-D `[graph]`

```
[graph]
x: -1 to 5
y: -1 to 3
y = sqrt(x) [label: $y=\sqrt{x}$]
x = 4 [dashed, gray]
region under y = sqrt(x) for 0 <= x <= 4 [label: $R$]
slice at x = 2.5 [label: $\Delta x$]
[/graph]
```

- `region between y = f(x) and y = g(x) for a <= x <= b`: the area between two curves.
  Either curve may be on top, and they may cross inside the interval.
- `region under y = f(x) for a <= x <= b`: between the curve and the x-axis (also for a
  curve below the axis).
- `region between x = f(y) and x = g(y) for c <= y <= d`: a region of y, sliced
  horizontally.
- `the x-axis` / `the y-axis` can stand in for a curve: `region between y = 4 - x^2 and
  the x-axis for -2 <= x <= 2`.
- A curve made of two pieces is one expression with `min`/`max`:
  `region under y = min(sqrt(x), 6 - x) for 0 <= x <= 6`.
- The region is a light fill and draws no curves. Draw the curves and any boundary lines
  as ordinary items so they can carry labels. Its options: a color and `label: $R$`, which
  goes inside the region.
- `slice at x = c` (or `slice at y = c` for a region of y) draws a representative
  rectangle across the region above it, in the region's color. Add `width 0.3` to set its
  width (default 3% of the window). A `label:` goes under it (or to its right).
- The axis of rotation for a volume question is just a dashed line:
  `y = -1 [dashed, gray, label: $y=-1$]`.

## 2. Volumes: `[solid] ... [/solid]`

```
[solid]
region between y = x and y = x^2 for 0 <= x <= 1 [label: $R$]
revolve about y = -1
slice at x = 0.5
[/solid]
```

**Lines** (one region, then either a revolution or cross sections):

- `region ...`: exactly the `[graph]` forms above. If the region is written as `y = (x)`
  functions, its slices are at fixed x. If it is written as `x = (y)` functions, they are
  at fixed y.
- `revolve about the x-axis` / `the y-axis` / `y = k` / `x = h`, which draws a solid of
  revolution. The axis is drawn dashed and labeled with its equation; a `label:` on this
  line replaces that. The region must not cross the axis. If it does, split it into two
  solids.
- `cross sections: squares`. The other shapes are `semicircles`, `equilateral triangles`,
  `isosceles right triangles` (one leg on the base), `isosceles right triangles with
  hypotenuse on the base`, `rectangles height H` and `triangles height H`. H is a number,
  or an expression in `s`, the length across the base: `rectangles height s/2`. You may
  add `perpendicular to the x-axis` (or y-axis) to say which way the slices go. It must
  match the way the region is written. For slices perpendicular to the y-axis, write the
  region as `x = (y)` functions.
- `slice at x = c` draws one representative slice. Add more lines for more slices.
- Settings: `slices: 4` (evenly spaced slices), `solid: off` (slices and region only, no
  see-through solid), `thickness: 0.2` (slice thickness, default 1/22 of the interval),
  `view: turn, tilt`, `size: small | medium | large | 3in` (default 3.2 in), `title: A)`,
  `axes: off`, `numbers: on | off` (default off for revolutions, on for cross sections),
  `x: -1 to 5` and `y: ...` (axis lengths), `step: 1`, `xlabel:` / `ylabel:`.

**Which slice you get** is decided by how the slices meet the axis, the same way a student
decides between methods:

| Region written as | Axis of rotation | Representative slice |
|---|---|---|
| `y = f(x)` (slices at x) | horizontal: the x-axis or `y = k` | disk, or washer when the region doesn't touch the axis |
| `y = f(x)` | vertical: the y-axis or `x = h` | cylindrical shell |
| `x = g(y)` (slices at y) | vertical | disk or washer |
| `x = g(y)` | horizontal | cylindrical shell |

So for shells about the y-axis, write the region as `y = f(x)`. For washers about the
y-axis, write it as `x = g(y)`.

**What it looks like.** In a revolution, the region lies in the page (x across, y up), the
solid is see-through around it, and the slice is solid orange, with dashed back edges. In a
cross-section solid, the region lies on the floor and the cross sections stand up from it.
`slice at` lines can carry `[red]`, `[opacity: 0.5]` or `[label: $\Delta x$]`, and the
region line a color.

More examples:

```
[solid]
region between y = 2x - x^2 and y = 0 for 0 <= x <= 2 [label: $R$]
revolve about the y-axis
slice at x = 1.3
[/solid]

[solid]
region between x = y^2 and x = 4 for 0 <= y <= 2 [label: $R$]
revolve about the y-axis
slice at y = 1
[/solid]

[solid]
region between y = 4 - x^2 and y = 0 for -2 <= x <= 2 [label: $R$]
cross sections: squares perpendicular to the x-axis
slice at x = 0.7
[/solid]

[solid]
region under y = sqrt(x) for 0 <= x <= 4
cross sections: semicircles
slices: 4
solid: off
[/solid]
```

## 3. 3-D graphs: `[graph3d] ... [/graph3d]` (or `[3d] ... [/3d]`)

```
[graph3d]
x: -2 to 2
y: -2 to 2
z = x^2 - y^2
[/graph3d]

[3d]
x: 0 to 4
y: 0 to 4
z: 0 to 4
point P (2, 3, 4) [guides]
vector (1, 2, 2) [red, label: $\vec v$]
[/3d]
```

**Settings** (`key: value`):

- `x: -3 to 3`, `y: ...`, `z: ...`: the window. x and y default to -3 to 3. z fits the
  surfaces, or is -3 to 3 when there are none.
- `view: 35, 25`: turn (degrees around the z-axis) and tilt (degrees above the floor).
  The default shows x coming toward you at the lower left and y to the right. A bigger
  turn swings toward the y-axis, and tilt 80 looks almost straight down.
- `axes: box | center | off`. `box` (the default when there's a surface) is a frame with
  numbered edges and light grid walls behind. `center` (the default otherwise) is three
  arrowed axes through the origin.
- `numbers: off`, `step: 1` (or `xstep:` / `ystep:` / `zstep:`), `xlabel: Time` /
  `ylabel:` / `zlabel:` (`none` hides).
- `size: small | medium | large` (1.9 / 3.0 / 4.2 in wide) or e.g. `3.5in`, plus `title: A)`.
- `aspect: equal | auto`. The default is equal (true proportions, so a sphere is round)
  unless one window is far longer than another. `auto` squares up the box.
- `samples: 24` sets the surface mesh density, from 4 to 60.

**Items** (one per line):

- `z = x^2 + y^2`: a surface over the whole x-y window, colored by height with mesh lines.
  It's clipped to the z window.
  - `... for 0 <= x <= 2, 0 <= y <= x`: over a region. The y bounds may use x.
  - `... for r <= 2` or `for 1 <= r <= 2, 0 <= theta <= pi`: over a disk, ring or sector.
    Use this for round surfaces, e.g. `z = sqrt(4 - x^2 - y^2) for r <= 2` for a
    hemisphere, since a square window would leave a ragged edge.
- `surface (cos(u) sin(v), sin(u) sin(v), cos(v)) for 0 <= u <= 2pi, 0 <= v <= pi`: a
  parametric surface in u, v.
- `curve (cos t, sin t, t/4) for 0 <= t <= 4pi`: a space curve.
- `plane z = 2`, `plane x = 1`, `plane y = -1`: a see-through sheet across the window.
  For a slanted plane, use `z = 4 - x - y` (a surface) or a `polygon`.
- `point A (1, 2, 3)`, `open point (0, 0, 1)`, `points (1, 0, 0) (0, 1, 0)`. Add
  `[guides]` to draw the dashed box lines from the point down to the floor and the axes.
- `segment P(0, 0, 0) to Q(1, 2, 3)`, `vector (1, 2, 3)` (from the origin), and
  `vector A(1, 0, 0) to B(1, 2, 3)`.
- `polygon A(2, 0, 0) B(0, 2, 0) C(0, 0, 3)`: a see-through flat face.
- `text (-2, -2, 3) Some words`
- See-through shapes, with hidden edges dashed:
  - `box (0, 0, 0) to (2, 3, 1)`
  - `sphere (0, 0, 0) radius 2`
  - `cylinder (0, 0, 0) to (0, 0, 3) radius 1`. Give the two end centers; `disk` is the same.
  - `cone (0, 0, 0) to (0, 0, 2) radius 1`: base center, then apex.
  - `frustum (0, 0, 0) to (0, 0, 2) radii 1.5, 0.7`
  - `washer (0, 0, 0) to (0, 0, 0.3) radii 1, 2`: inner radius, then outer. It's a
    hollow cylinder; `shell`, `ring` and `tube` are the same.

**Options**: a color, `label: ...`, `opacity: 0.5`, `opaque` (a solid shape, hidden
edges not drawn), `nohidden` (keep it see-through but skip the dashed hidden edges),
`dashed` / `dotted` / `thick` / `thin` (curves, segments, vectors), `nomesh` (a smooth
surface), `wire` (a wireframe surface), and `guides` (points). A colored surface is
shaded in that color instead of by height. Add `colormap` to keep the height colors.

## Checking the result

A source with `[graph3d]` or `[solid]` blocks gets page previews in its build report,
like `[figure]` blocks. Look at them: is the solid the one the problem describes (the
right axis, disk vs. shell, the interval), and are labels clear of each other? If the
view hides something, change `view:`. Use a bigger tilt to look down on a floor region,
or a bigger turn to see the circles of a revolution more openly.
