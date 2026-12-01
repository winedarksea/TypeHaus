# The bluestem grid and the basin beds — hand-worked counts

**House:** catlin
**Structure:** `PB-S-GRID`, `PB-RG-SLOPE-W`/`-E`, `PB-RG-FLOOR` (`params/landscape_gardens.py`).
**Written:** 2026-09-21, by hand. Rear grid revised 2026-12-01.
**Oracle for:** `resolve/landscape.py::grid_cells` and `accent_type`, and the `planting`
takeoff table; reproduced by `tests/test_catlin_gardens.py`.
**What is asked of the reviewer:** the accent cell list in §2.

> ⚠ 'Moonbeam' is rhizomatous and drifts to about 24" in an 18" cell. Divide it every 3-4
> years or the grid blurs at exactly the accents meant to punctuate it.

---

## 1. Rule

Square grid at spacing s, inset d (default s/2): columns = ⌊(W − 2d)/s⌋ + 1, rows likewise.
The lattice is centred in the bed's bounding box: the slack splits evenly between edges.
Cell (i, j) is an accent when (a·i + b·j) mod `every` = 0; its type is
`type_refs[(i + j) mod n]`.

## 2. PB-S-GRID — south of W-RG-BLOCK

x −6'..42' (W 48'), y −47'-6"..−34'-6" (H 13'), s = 18" = 1.5', ground −3'-4". The bed
stops 1'-0" inside the west, east and rear lot lines.
The grid has ⌊46.5/1.5⌋ + 1 = 32 columns and ⌊11.5/1.5⌋ + 1 = 8 rows, for **256 cells**.

**Landscape choice.** The former 15" grid used 380 plants and intentionally overlapped
mature ‘Jazz’ for faster initial coverage. The 18" grid saves buying and planting **124
plants** in this bed and lets adjacent ‘Jazz’ clumps meet at their nominal mature spread.
[Chicago Botanic Garden’s ‘Jazz’ profile](https://www.chicagobotanic.org/plant-information/plant-finder/schizachyrium-scoparium-jazz-little-bluestem)

Accents satisfy (i + 3j) mod 9 = 0, i in 0..31. Per row the residue −3j mod 9 cycles
0, 6, 3, giving four, three and four accents respectively. Rows j = 0..7 take
4, 3, 4, 4, 3, 4, 4, 3 = **29 accents**.

The type cycle is `(M, M, M, A, M, M, M, C)[(i + j) mod 8]`.

- Angelina (index 3): (27,0), (0,3), (15,4), (30,5) → **4**
- Caramel (index 7): (6,1), (21,2), (9,6), (24,7) → **4**
- Moonbeam: 29 − 8 = **21**
- 'Jazz': 256 − 29 = **227**

## 3. The basin beds (15" grid)

| bed | outline | cols × rows | cells |
|---|---|---|---|
| PB-RG-SLOPE-W | x −6..−4 × y 47..82 | 1 × ⌊33.75/1.25⌋+1 = 28 | 28 'Jazz', row x = −5 |
| PB-RG-SLOPE-E | x −2.75..−0.75 × y 47..82 | 1 × 28 | 28 'Jazz', row x = −1.75 |
| PB-RG-FLOOR | x −4..−2.75 × y 49..80, d = 6" | 1 × ⌊30/1.25⌋+1 = 25 | 25, row x = −3.375 |

Each row sits on its bed's centre line (2026-11-20; before, the lattice struck from the
bbox corner and the 3" widening left the rows 1.5"–4.5" west). PB-RGE-* mirror these
about x = 18'.

Floor accents: (i + 2j) mod 5 = 0 with i = 0 → j = 0, 5, 10, 15, 20; type
`(IRIS, MILKWEED)[j mod 2]` → iris at 0, 10, 20 (**3**), milkweed at 5, 15 (**2**). The
other 20 cells take the field mix `(OCTOBER SKY, NORTHWIND)[j mod 2]`: even j (2, 4, 6, 8,
12, 14, 16, 18, 22, 24) 'October Sky' **10**, odd j 'Northwind' **10**.

## 4. Totals

The rear bed and both basins together have **339 ‘Jazz’** (227 + 4 × 28),
21 Moonbeam, 4 Angelina, 4 Caramel, 20 ‘October Sky’, 20 ‘Northwind’, 6 iris and
4 milkweed. The whole-house count, including pockets, apples and terrace, is
`test_planting_counts`.

## 5. What is NOT graded here

The planting designer judges plant health, spacing against mature spread, and the
zone-1/zone-3 moisture split.
