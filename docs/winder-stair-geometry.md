# Winder stair geometry: worked example

The hand oracle for `layout="right_angle_winder"` (`resolve/stairs/winder*.py`,
`checks/code/mn_residential/stair_winders.py`). The flight is the test house's `ST-W`
(`packages/engine/tests/_winder_house.py`), so it holds whichever stairs a real house has.

## The flight

16 risers at 7 1/2" (121 1/2" to 241 1/2"), 36" clear, three winders then twelve 10" goings on
three 1 3/4" x 11 7/8" LSL stringers. The turn is 48 1/4" square, notched 12 1/4" at the inside
corner. Turn frame: x west from the outer face, y north from the first riser. Riser lines:

| Line | Inner end | Outer end |
| --- | --- | --- |
| R0 | (36, 0) | (0, 0) |
| R1 | (36, 7.3125) | (0, 27.3125) |
| R2 | (40.9375, 12.25) | (20.9375, 48.25) |
| R3 | (48.25, 12.25) | (48.25, 48.25) |

R1 and R2 rise 20 in 36 and 36 in 20: length √(36² + 20²) = 41.183". A 1" nose square to
either moves its line 41.183/36 = 1.144" along an axis, so N1 starts at (36, 6.1685) and N2 at
(39.7935, 12.25). N0 is y = -1 and N3 is x = 47.25.

## Walkline, 10" minimum, 3/8" spread (R311.7.4, R311.7.5.2.1)

R0 and R3 meet at the turn centre C = (48.25, 0). The nearest inside edge is 12.25" off, so the
walkline radius is 12.25 + 12 = 24.25". From C, with u east and v north:

| Nose | Crosses the circle at (u, v) | Chord from the last |
| --- | --- | --- |
| N0 | (24.229, -1) | |
| N1 | (21.463, 11.287) | 12.594 |
| N2 | (13.018, 20.460) | 12.469 |
| N3 | (1, 24.229) | 12.595 |

The spread is 0.126".

## Narrow ends, 6" minimum

Square distance from the tight corner of each clipped tread to the opposite nose:

- W1: 7.1685 x 36/41.183 = **6.266**
- W2: (3.7935 x 36 + 6.0815 x 20)/41.183 = **6.270**
- W3: 7.4565 x 36/41.183 = **6.518**

A 12" notch reaches only 6.15, so three winders at 36" clear do not get meaningfully smaller.

## Oak panels

Each runs from its nose to 3/4" behind the next riser line. Blanks are projected square to and
along the nosing (the grain):

| Winder | Width x length, inches |
| --- | --- |
| W1 | 1 + 27.3125 + 0.858 = 29.17 x 36.00 |
| W2 | 29.89 x 54.02 |
| W3 | 25.53 x 45.65 |

## Boxes

Each tread is a box: a 2x8 frame, a full 3/4" plywood deck, then the oak and the next frame.
Supports are at most 16" apart, with framing under every plywood seam and edge. The first frame
bears on structural subfloor at 120 3/4", not the finished floor, so its rim is ripped to 6 1/2";
the next two are 7 1/2 - 3/4 = 6 3/4". The departing rim has two plies, and the stringers hang
on it with one connector each. The stack carries the turn, so a newel is optional
(`newel_profile=None`). Joists sistered and blocked under the rim take its reactions.

## Opening and headroom

Only the straight flight needs the floor opening; the turn may sit under intact deck. There the
deck's framing is at 240 - 11 7/8 = 228 1/8" and winder 3 at 144", so headroom is at least
84 1/8" (7.01'). The check reads 7.05' at the opening's edge, just short of winder 3's nose,
against 6'-8".
