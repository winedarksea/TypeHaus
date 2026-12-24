# Catlin and Starter permit prints

24 December 2026  ·  Third review

[Five illustrated studies, 11×17](permit-print-studies-2026-12-24.pdf)   ·   [Starter A-601 layout proof, 24×36](starter-A601-layout-study-2026-12-24.pdf)

**Keep the drawing system.** The street elevations, dark wall cuts, light furniture, restrained material colors and large sheet numbers give the sets a consistent identity. Catlin’s hidden façades under the main elevations on A-201 and the small garage inset on M-102 are especially useful. Both solve a local problem without asking the reader to turn another page. Keep the individual detail links from the window schedule, too.

The best next investments are accurate field summaries, visible exceptions at the point of use and complete references. For a quick visual improvement, give the reading route the strongest type in the directory. Leave the full index and the drawing scales alone.

## Fix these before the next field export

### 1. Use the same open-item count on both covers

The discrepancy is on G-001, **page 2 of the field PDFs**. The registers inside those same PDFs support the large-sheet totals. The two formats have matching issue IDs for each house.

| House | Field cover now | Register and 24×36 cover | Due before permit | Field register |
|---|---|---|---:|---|
| Catlin | 14 engineering + 6 other | 14 + 52 = **66** | 33 | G-006, pp. 75–77 |
| Starter | 2 engineering + 9 other | 2 + 45 = **47** | 18 | G-002, pp. 40–41 |

Keep the short list, title it **Selected open items**, and use its register numbers. Print the total, due count and register sheet immediately below. For example, “66 open items · 33 due before permit · See G-006.” The figures describe this issue only.

In [cover.py](../packages/engine/src/typehaus/emit/draw/schedules/cover.py), `_seal_lines` can count just the highlighted entries when the register is unavailable. Supply [the field front matter](../packages/engine/src/typehaus/emit/draw/field/front.py) with the same register summary as the large sheet. Test equality against the register for both formats, including when only a few items are highlighted.

### 2. Give window exceptions the same prominence as dimensions

**Catlin TASK-6, p. 8.** For the north wall, the reader sees W3 and W7 in plan, then a 2 15/16″ W14 frame dimension on both the head and sill. Note 5 is correct. It takes a trip back up the page to discover the ¾″ difference for W7. Across the field set, 14 task pages have a frame-depth exception.

Move the existing exception beside the pair of views. Lead with **W3 2 15/16″ · W7 3 11/16″** and identify the W14 profile as the illustrated example in secondary type. Preserve the drawn dimension. An applicability note alone cannot establish whether two installation details are interchangeable. The data already exists in [DetailBook.frames](../packages/engine/src/typehaus/emit/draw/field/tasks/details.py).

**Starter TASK-1, p. 3.** On the W7 head, “Sunken patio, open above its slab” prints over the 11/16″ air space and ZIP sheathing labels. The sill beside it already carries that note clearly. Keep the note there once, or give the head a separate leader. Check the final field rendering for collisions after resizing. This one is visible in the PDF and absent from the export diagnostics.

### 3. Generate each foundation task once

**Starter TASK-16 through TASK-18, pp. 18–20, repeat as TASK-19 through TASK-21, pp. 21–23.** Pairwise comparison shows the same drawings and working information. Only headings, task IDs and source references change. The second group even attributes the plan crop to S-100.1, which contains schedules.

Use the same continuation grouping for [task generation](../packages/engine/src/typehaus/emit/draw/field/tasks/joint_pages.py) that [the field book](../packages/engine/src/typehaus/emit/draw/field/write.py) uses for numbered sheets. Keep all applicable rows and cite S-100 for the plan, S-100.1 for schedules and A-520 for the details. Rebuild page numbers and links. Check the distinct Catlin garage foundation still has its own task.

## Refine the permit sheets

### 4. Finish the related-sheet rows

**Twenty of 53 Catlin sheets** end a reference row in an unlinked count. Nineteen show “+1” and A-520 shows “+2”. On A-102 it hides A-605, the stair section and schedule. The stair reference is still available inside the plan.

Wrap complete numbers onto a second line above the description. For A-102 a balanced break puts A-301 through A-304 on the first line, then A-330 and A-605 on the second. Use the same measurement in [related_height and draw_related](../packages/engine/src/typehaus/emit/draw/title_cells.py). Retain each PDF link and the seal and revision clearances. Keep the present one-line treatment wherever it fits.

### 5. Complete the Starter patio lookup

On A-101, the W7 cut leads directly to 1/A-301.1. **UP 5 R** beside it has no equivalent cut marker for 1/A-301.2. The latter is listed in Related Sheets. Its section gives the building levels but leaves the stair unlabeled. A-605 calls it “Court steps”, while the plan calls it a sunken patio.

Place a short offset section flag beside the stair, away from the window string. Identify the gate and W7 beyond on A-301.2. Show the five 7½″ risers and four 10¼″ goings from A-605, with the schedule reference. Name the row **Sunken patio steps** everywhere, keeping the front stoop separate. The two cuts already exist in [court.py](../houses/starter/plan/court.py). Keep both large sections.

### 6. Give G-001 one clear starting point

The 12-stop route and directory currently use the same 12 pt rows. The ordinals resemble PDF page numbers, although the second stop is page 8 for Catlin and page 7 for Starter. The first study fits a 17 pt heading, 14 pt sheet numbers and 13 pt titles in the existing 3½″ column. Group by site and plans, elevations and sections, structure, then openings. Keep the current order, linked rows and bookmarks. On Starter, use Catlin’s subtitle position for **Template · Placeholder lot · No survey** while that status applies.

### 7. Bring Starter’s window elevations back to A-601

The [one-sheet proof](starter-A601-layout-study-2026-12-24.pdf) places the four unmarked passages beside the door table, brings D8a/D8b up beside D7, and arranges the seven window types in rows of four and three beside the window table. It retains 9.5 pt table text and the ¼″ door and ¾″ window graphic scales. A PDF text comparison retained every schedule entry and note. The continuation notice is gone.

This would bring this issue from 39 to 38 permit sheets. Allow overflow for larger schedules. The proof is a static layout study using the source PDF artwork. A production export would need to rebuild links, index, pagination and issue metadata. Keep the sparse electrical and structural schedules separate where a trade benefits from printing just that sheet.

## Review basis and plot check

I reviewed the saved December 24 permit PDFs at contact-sheet scale across all 92 sheets, inspected selected drawings in detail and checked text, references and manifests for the corresponding field books. I did not rebuild the drawings, perform a code or engineering review, or physically plot the studies.

| House | Issue ID | 24×36 permit | 11×17 field |
|---|---|---:|---:|
| Catlin | C461-CBBC | [53 sheets](../houses/catlin/out/permit_set_24x36.pdf) | [326 pages](../houses/catlin/out/permit_set_field.pdf) |
| Starter | 2D22-C4C7 | [39 sheets](../houses/starter/out/permit_set_24x36.pdf) | [190 pages](../houses/starter/out/permit_set_field.pdf) |

For a physical check, plot G-001, Catlin A-102 and the Starter schedule study at actual size. Print the two window tasks at 11×17 and photocopy once in gray. From the paper alone, find the main floor, name the stair sheet, read W7’s applicable depth on Catlin and identify the air space on Starter. These tests should settle the remaining questions about weight and type size before any global pen changes.
