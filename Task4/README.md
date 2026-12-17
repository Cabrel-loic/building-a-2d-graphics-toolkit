# Task 4 — Transformations and a hierarchical solar system

Task 4 of COME5101 is the transformation half of the 2D graphics toolkit. It has two parts that share one matrix convention.

Task 4A is the 3 × 3 homogeneous matrix library in `transformations.py`, including reflection about an arbitrary line. It does not draw pixels.

The solar-system animation builds on that library. A sun stays at the centre, a planet orbits the sun, and a moon orbits the planet. The moon’s position is the planet matrix times the moon’s own orbit. It is not a second circle drawn around the sun. Bodies are filled and outlined with the group’s Task 2 routines on the Task 1 canvas.

## Requirements

1. **Matrix library.** Translation, rotation, scaling, shearing, multiplication, the inverse of a composite obtained by reversing the individual inverses, and application of a matrix to points.
2. **Reflection about `y = mx + c`.** `reflect_about_line(m, c)` must build `T(0, c) · R(θ) · Ref_x · R(−θ) · T(0, −c)` with `tan θ = m`.
3. **Solar-system animation.** At least 36 frames. The sun is fixed. The planet revolves about the sun. The moon revolves about the planet by inheriting the planet’s matrix. The bodies are drawn with the group’s ellipse and filling algorithms.

## Matrix library

`transformations.py` supplies:

| Function | Role |
|---|---|
| `translation_matrix(tx, ty)` | `T(tx, ty)` |
| `rotation_matrix(angle, degrees=False)` | `R(θ)`, counterclockwise |
| `scaling_matrix(sx, sy)` | `S(sx, sy)` |
| `shearing_matrix(shx, shy)` | `H(shx, shy)` |
| `identity_matrix()` | leaves a point where it is |
| `reflection_x_matrix()` | `Ref_x`, `(x, y)` becomes `(x, −y)` |
| `reflection_y_matrix()` | `Ref_y`, `(x, y)` becomes `(−x, y)` |
| `matrix_multiply(A, B)` | the product `A * B` |
| `matrix_inverse(M)` | inverse of one invertible 3 × 3 matrix |
| `inverse_composite_transform(matrices)` | inverse of a product, factors reversed |
| `apply_transform(matrix, point)` | one Cartesian point |
| `apply_transform_to_points(matrix, points)` | the same matrix on each point, in order |
| `reflect_about_line(m, c)` | reflection in `y = mx + c` |
| `reflect_about_vertical_line(k)` | reflection in the vertical line `x = k` |

## Homogeneous coordinates

A point is a **column** vector. Cartesian `(x, y)` becomes homogeneous `(x, y, 1)`.

```text
P = [[x],
     [y],
     [1]]

P_new = M * P
```

* X increases to the right.
* Y increases upwards. The Task 1 canvas converts that y to an image row. The matrix module never does that conversion.
* A positive angle is counterclockwise from the positive x-axis. `(1, 0)` moves towards `(0, 1)`.
* `rotation_matrix(angle)` reads radians. `rotation_matrix(angle, degrees=True)` converts with `radians = degrees * π / 180` and then uses the same matrix.
* Results of `apply_transform` stay floating-point. They are not rounded inside the matrix module.

The identity is

```text
I = [[1, 0, 0],
     [0, 1, 0],
     [0, 0, 1]]
```

### Translation

```text
T(tx, ty) = [[1, 0, tx],
             [0, 1, ty],
             [0, 0, 1]]
```

### Rotation

```text
R(θ) = [[cos θ, −sin θ, 0],
        [sin θ,  cos θ, 0],
        [0,       0,     1]]
```

### Scaling

```text
S(sx, sy) = [[sx, 0,  0],
             [0,  sy, 0],
             [0,  0,  1]]
```

A negative factor reflects that axis while scaling it. A zero factor is a valid forward transform and makes the matrix singular, so `matrix_inverse` rejects it. The determinant is `sx * sy`.

### Shearing

```text
H(shx, shy) = [[1,   shx, 0],
               [shy, 1,   0],
               [0,   0,   1]]
```

The new x is `x + shx * y`. The new y is `y + shy * x`. The determinant is `1 − shx * shy`. The matrix has no inverse when that value is zero.

## Transformation multiplication order

`matrix_multiply(A, B)` returns `A * B`. For a column point, `(A * B) * P` applies **B first** and **A second**.

The first motion in time is the rightmost factor. Three motions A, then B, then C are the matrix

```text
M = C * B * A
```

Starting from `(1, 0)`:

| Product | First motion | Result |
|---|---|---|
| `R(90°) * T(1, 0)` | translate to `(2, 0)` | `(0, 2)` |
| `T(1, 0) * R(90°)` | rotate to `(0, 1)` | `(1, 1)` |

The planet and moon matrices in `solar_system.py` follow this same rule. Swapping a factor changes the path.

```text
function matrix_multiply(A, B):
    copy A and B into new numeric tables
    if columns(A) != rows(B):
        raise an error naming both sizes
    product is a new matrix with rows(A) rows and columns(B) columns
    for each row i of A:
        for each column j of B:
            product[i][j] = sum over k of A[i][k] * B[k][j]
    return product
```

## Matrix inversion

`matrix_inverse(M)` returns `(1 / det) * adjugate(M)`. The adjugate is the transpose of the cofactor matrix. A determinant within `1e-12` of zero raises `ValueError`. The function does not invent a substitute matrix.

| Matrix | Inverse |
|---|---|
| `T(tx, ty)` | `T(−tx, −ty)` |
| `R(θ)` | `R(−θ)` |
| `S(sx, sy)` with both factors nonzero | `S(1/sx, 1/sy)` |
| `H(shx, shy)` with `det = 1 − shx·shy ≠ 0` | `[[1, −shx, 0], [−shy, 1, 0], [0, 0, det]] / det` |

`inverse_composite_transform([A, B, C])` is the inverse of `M = A * B * C`. The inverse reverses the factors:

```text
M⁻¹ = C⁻¹ * B⁻¹ * A⁻¹
```

Inverting each factor and multiplying in the original order is a different matrix. The tests check both the reversed product and a point that travels forward and back.

```text
function matrix_inverse(M):
    copy M and require a 3 x 3 numeric matrix
    det = a(ei − fh) − b(di − fg) + c(dh − eg)
    if abs(det) <= 1e-12:
        raise "singular, no inverse"
    build the cofactor matrix
    adjugate = transpose of the cofactor matrix
    return adjugate / det as a new matrix

function inverse_composite_transform(matrices):
    if matrices is empty:
        raise an error
    result = I
    for each matrix from the last factor back to the first:
        result = result * inverse(matrix)
    return result
```

`apply_transform` appends the homogeneous 1, multiplies, and divides by `w`. If `w` is within `1e-12` of zero, the result is not a Cartesian point and the function raises `ValueError`.

## Arbitrary-line reflection

`reflect_about_line(m, c)` reflects in the line `y = mx + c`.

Let `θ = atan(m)`. The lecturer’s product is

```text
M = T(0, c) * R(θ) * Ref_x * R(−θ) * T(0, −c)
```

`Ref_x` is `reflection_x_matrix()`. A column vector meets the factors from right to left:

1. Translate by `(0, −c)` so the line passes through the origin.
2. Rotate by `−θ` so the line lies on the x-axis.
3. Reflect across the x-axis.
4. Rotate by `+θ` to restore the line.
5. Translate by `(0, c)` to restore the intercept.

The function multiplies those factors. It does not store the sample matrix as a constant. Applying the result twice restores the original point, apart from floating-point error.

A vertical line has no finite slope. `reflect_about_line` rejects it. `reflect_about_vertical_line(k)` reflects in `x = k` with `T(k, 0) * Ref_y * T(−k, 0)`.

```text
function reflect_about_line(m, c):
    if m is not a finite number:
        raise an error and point the caller to reflect_about_vertical_line
    theta = atan(m)
    product = T(0, −c)
    product = R(−theta) * product
    product = Ref_x * product
    product = R(theta) * product
    product = T(0, c) * product
    return product
```

## Reflection test case

Reflect `(4, 1)` about `y = x + 1`, which is `m = 1` and `c = 1`.

```python
M = reflect_about_line(1, 1)
```

The composite agrees with

```text
[[0, 1, −1],
 [1, 0,  1],
 [0, 0,  1]]
```

`apply_transform(M, (4, 1))` is `(0, 5)`. Applying `M` again returns `(4, 1)`.

`test_lecturer_composite_matrix`, `test_lecturer_point` and `test_reflecting_the_lecturer_point_again` cover this case. They passed again with the rest of the Task 4 suite. The matrix implementation was not modified.

## Hierarchical transformation

Each body has a local origin at `(0, 0)`. Its world position is that origin after its matrix is applied:

```text
world = apply_transform(M, (0, 0))
```

The sun has no motion matrix. It is drawn at the configured centre `(cx, cy)`, which defaults to `(0, 0)`.

The planet’s matrix takes a point from the planet’s local frame into the world. The moon’s local frame sits on the planet, not on the sun. The moon matrix is therefore the planet matrix with the moon’s own orbit multiplied on the right. The right-hand factors run first, while the moon is still beside the planet. The planet matrix then carries that whole local orbit around the sun.

That is why the moon matrix is `M_planet` times the moon factors, and not a translation measured from the sun. Adding a sun-centred planet offset to a sun-centred moon offset leaves the moon’s offset unrotated when the planet moves. At a planet angle of 90° and a moon angle of 0° those two calculations disagree: the hierarchy places the moon further along positive y, while the unrotated sum places it off to the side. `test_moon_is_not_placed_independently_of_the_planet` checks that difference.

A circle is unchanged by rotation about its own centre, so once the hierarchical matrix has located a body’s centre it is enough to draw a circle there. The drawing step does not replace the matrix step.

## Planet transformation

```text
M_planet = T(cx, cy) * R(planet_angle) * T(planet_orbit_radius, 0)
```

`planet_transform` builds that product with `translation_matrix`, `rotation_matrix` and `matrix_multiply`.

On the local origin the motions are:

1. `T(planet_orbit_radius, 0)` moves `(0, 0)` to `(orbit, 0)`.
2. `R(planet_angle)` swings that point about the origin.
3. `T(cx, cy)` places the orbit on the sun.

So the planet is at

```text
(cx + orbit * cos θ, cy + orbit * sin θ)
```

with θ the planet angle in radians. Measured from the sun, that is the positive x-axis at 0°, the positive y-axis at 90°, the negative x-axis at 180°, and the negative y-axis at 270°. The distance from the sun is the orbital radius at every angle.

## Moon transformation

```text
M_moon = M_planet * R(moon_angle) * T(moon_orbit_radius, 0)
```

`moon_transform` multiplies in that order. `position_of_body` applies the matrix to `(0, 0)`.

1. `T(moon_orbit_radius, 0)` puts the moon on the planet’s local positive x-axis, one moon-orbit away from the planet’s origin.
2. `R(moon_angle)` rotates that offset around the planet.
3. `M_planet` applies the planet’s revolution, so the moon moves with the planet.

The distance from the moon to the planet stays equal to `moon_orbit_radius`. Changing either angle moves the moon. The code never adds a moon vector that was computed from the sun alone.

Expanded by hand, with φ the moon angle, the world position is the planet rotation of the point `(planet_orbit + moon_orbit * cos φ, moon_orbit * sin φ)`, then translated by `(cx, cy)`. The tests compare `position_of_body` with that expansion. The expansion is only in the tests. The implementation uses the matrices.

## Animation generation

`SolarSystemConfig` holds the canvas size, the sun centre, the three radii, both orbital radii, both angular speeds in radians per frame, the frame count, and the colours.

Defaults:

| Setting | Value |
|---|---|
| Canvas | 480 × 480 |
| Sun centre | `(0, 0)` |
| Sun radius | 32 |
| Planet orbital radius | 150 |
| Planet radius | 16 |
| Moon orbital radius | 40 |
| Moon radius | 7 |
| Frames | 36 |
| Planet speed | `2π / 36` radians per frame (one revolution) |
| Moon speed | `8π / 36` radians per frame (four revolutions) |
| Background | `(8, 10, 28)` |
| Sun | fill `(255, 196, 40)`, outline `(186, 78, 12)` |
| Planet | fill `(64, 140, 220)`, outline `(18, 52, 120)` |
| Moon | fill `(236, 236, 242)`, outline `(90, 90, 110)` |

Frame 0 is `frame_001.png` and uses angle 0, so the planet starts on the positive x-axis and the moon starts further along that axis. Each later frame adds one step of each speed. Over 36 frames the planet’s angles are 0°, 10°, …, 350°. The moon’s step is 40°, so it laps the planet four times and the two motions are easy to tell apart. Equal speeds are rejected.

The canvas origin is the centre of the image (`width // 2`, `height // 2`). Mathematical y still increases upwards, through the Task 1 conversion. The default sun at `(0, 0)` is the centre pixel of that grid.

`generate_animation(total_frames=36)` writes the frames. Passing a new frame count rescales the stored speeds so the same number of revolutions is kept.

### Pseudocode

```text
function generate_animation(config):
    for frame_index from 0 to total_frames - 1:
        canvas = new Task 1 canvas
            width, height, background
            mathematical origin at the canvas centre

        planet_angle = planet_angular_speed * frame_index
        moon_angle = moon_angular_speed * frame_index

        M_planet = T(cx, cy) * R(planet_angle) * T(planet_orbit_radius, 0)
        M_moon = M_planet * R(moon_angle) * T(moon_orbit_radius, 0)

        sun = (cx, cy)
        planet = apply_transform(M_planet, (0, 0))
        moon = apply_transform(M_moon, (0, 0))

        draw the planet orbit with midpoint_ellipse centred on the sun
        draw the moon orbit with midpoint_ellipse centred on the planet
        fill_circle and midpoint_ellipse for the sun at sun
        fill_circle and midpoint_ellipse for the planet at planet
        fill_circle and midpoint_ellipse for the moon at moon

        save frame_(frame_index + 1) as a PNG

    pack the saved PNG files into solar_system.gif
```

## Frame-generation procedure

`animation.generate_animation` does the following.

1. Resolve the config. The default is `SolarSystemConfig` with 36 frames.
2. Create `Task4/outputs/solar_system/` and remove any previous `frame_*.png` files there.
3. For each frame index, create a canvas, call `render_frame`, and save `frame_001.png`, `frame_002.png`, and so on.
4. If a GIF was requested, open those PNG files and write `Task4/outputs/solar_system/solar_system.gif`. The same file is also copied to `Task4/outputs/solar_system.gif`. Pillow only packages the finished frames. It does not draw the bodies.

`render_frame` rounds each centre to the nearest integer, with ties away from zero, then calls Task 2. `fill_circle` paints the disk. `midpoint_ellipse` with equal radii traces the boundary afterwards, so the outline remains visible. The planet’s orbital path is a midpoint ellipse centred on the sun. The moon’s orbital path is a midpoint ellipse centred on the current planet, so the small circle travels with the planet.

A rotation plus a translation maps a circle to a circle of the same radius. Drawing at the transformed centre is the image of the local circle, up to the integer rounding Task 2 requires.

## Dependencies on Task 1 and Task 2

Task 1, `Task1/shared_canvas.py`:

* `Canvas(width, height, background, origin_x, origin_y)` stores an RGB image.
* Mathematical y increases upwards. `set_pixel(x, y, colour)` converts to an image pixel and returns false when the point is outside the canvas.
* `get_pixel`, `clear_canvas`, `save_canvas` and `image_coordinates` are the rest of the surface used here.
* Pillow creates the image buffer, writes single pixels, and saves the file. The canvas does not use a shape primitive, and neither does Task 4.

Task 2 is present and is called directly:

* `Task2.atom.fill_circle(canvas, cx, cy, radius, colour)` fills a disk with the integer circle equation and `set_pixel`.
* `Task2.ellipse.midpoint_ellipse(canvas, xc, yc, rx, ry, colour)` draws the midpoint ellipse. Circles and both orbits use `rx = ry`.

`renderer.py` imports those two functions and `Canvas`. It does not reimplement either algorithm. `solar_system.py` imports only the Task 4A matrix functions. Task 1 and Task 2 were not modified.

No celestial body is drawn with `ImageDraw`, OpenCV, Matplotlib, or a Pillow ellipse, circle, or transform. The only Pillow call outside the shared canvas is the GIF writer, and it opens the PNG frames that the canvas already saved.

## File structure

```text
Task4/
├── __init__.py                 matrix exports only; does not load the canvas
├── transformations.py          Task 4A matrix library (unchanged)
├── solar_system.py             config and hierarchical matrices
├── renderer.py                 Task 1 canvas + Task 2 fill and ellipse
├── animation.py                frame files and GIF packaging
├── demo.py                     one-command generation
├── README.md
├── tests/
│   ├── __init__.py
│   ├── test_transformations.py original 59 matrix tests
│   ├── test_solar_system.py    planet, moon and hierarchy
│   └── test_animation.py       pixels, files and integration
└── outputs/
    ├── solar_system.gif
    └── solar_system/
        ├── frame_001.png
        ├── ...
        ├── frame_036.png
        └── solar_system.gif
```

## Installation and execution

Python 3.8 or newer is enough. The matrix tests need no third-party packages. Frame generation needs Pillow, already listed for the shared canvas:

```bash
pip install -r Task1/requirements.txt
```

From the repository root:

```bash
python -m Task4.demo
```

### Generate all Task 4 output images and animation

This one command is the simplest way to get all Task 4 outputs:

```bash
python -m Task4.demo
```

Run it from the repository root. It writes 36 PNG frames and both GIF paths.
The demo does not open a viewer window. All generated files are saved under
`Task4/outputs/` and are intentionally excluded from Git.

```python
from Task4.animation import generate_animation

generate_animation(total_frames=36)
```

A different solar system is a `SolarSystemConfig` passed to `generate_animation`. Radii are positive integers because Task 2 requires integer centres and radii. The planet orbit must clear the sun, the moon orbit must clear the planet, the speeds must differ, and every body must remain inside the canvas.

## Automated test commands

From the repository root:

```bash
python -m unittest discover -s Task4/tests -v
```

`python Task4/tests/test_transformations.py` still runs the matrix tests on their own. The tests add the repository root to the import path.

The new tests check coordinates, not only that the functions return. They include:

* Planet on the positive x-axis at 0°, positive y at 90°, negative x at 180°, and negative y at 270°, at a constant distance from the sun.
* Moon at a constant distance from the planet, moving when either angle changes, and disagreeing with a sun-centred or unrotated placement.
* `M_moon` equal to `M_planet * R(moon_angle) * T(moon_orbit_radius, 0)`, checked against hand-expanded coordinates.
* 36 PNG files, matching dimensions, a stationary sun pixel, a moving planet pixel, a moving moon pixel, and a GIF that opens with 36 frames.
* The renderer’s `Canvas`, `fill_circle` and `midpoint_ellipse` are the Task 1 and Task 2 functions.
* Task 4 does not define a second ellipse, fill, or matrix routine, and the implementation files do not mention `ImageDraw`, OpenCV or Matplotlib.

## Test results

Command:

```bash
python -m unittest discover -s Task4/tests -v
```

Result on this machine:

```text
Ran 86 tests in 1.687s

OK
```

All 59 existing transformation tests passed, including `test_lecturer_composite_matrix`, `test_lecturer_point` and `test_reflecting_the_lecturer_point_again`. The 27 solar-system and animation tests passed as well. Nothing in Task 4A was edited to obtain that result.

## Generated output images

`python -m Task4.demo` wrote:

* `Task4/outputs/solar_system/frame_001.png` through `frame_036.png` (36 files, each 480 × 480 RGB).
* `Task4/outputs/solar_system/solar_system.gif` (36 frames).
* `Task4/outputs/solar_system.gif` (the same animation).

Frame 1 places the planet on the right of the sun and the moon further right. Frame 10 is a quarter turn: the planet is above the sun and the moon is further above it. Frame 5, part way through the moon’s faster orbit, places the moon on the inner side of the planet rather than straight out along the radius. The sun occupies the same centre pixel in every frame.

## Limitations

* `reflect_about_line` accepts a finite slope only. Vertical lines use `reflect_about_vertical_line(k)`.
* Angles passed to `rotation_matrix` are radians unless `degrees=True`. The solar-system speeds are stored in radians per frame.
* A determinant or a homogeneous `w` within `1e-12` of zero is rejected by the matrix module.
* Task 2 requires integer centres and radii. The renderer rounds matrix coordinates to the nearest pixel, with ties away from zero, so a drawn centre can be up to half a pixel from the exact transform.
* The moon’s orbit circle is centred on that rounded planet pixel. For a rigid motion this is the correct circle, up to the same rounding.
* Orbital paths are single-pixel midpoint ellipses, so the rings are not anti-aliased. That is the group’s ellipse algorithm.
* The GIF is a viewing aid assembled from the PNG frames. The individual frames are the required output.
* The matrix package entry point, `Task4/__init__.py`, still exports only the matrix functions, so importing them does not load the canvas.
