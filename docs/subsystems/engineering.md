# Engineering and the two gates

Some requirements fall outside the prescriptive tables — a 10' cantilever retaining wall, a
round column with no IRC R507.4 row, a trussed roof. Those are not UNKNOWNs. A finding
carries an `Authority` (PRESCRIPTIVE or ENGINEERED) *orthogonal to* its `Result`, and names
an item id `<kind>/<element-tag>` that a professional seal can cover (decision #65).

```
.venv/bin/haus engineering houses/catlin                  # what needs a seal, and what governs
.venv/bin/haus engineering houses/catlin --item retaining_wall/W-SG-E2   # term by term
.venv/bin/haus engineering houses/catlin --fingerprint retaining_wall/W-SG-E2
.venv/bin/haus calcs houses/catlin                        # the calc package a PE marks up
.venv/bin/haus handoff houses/catlin --zip                # the whole bundle a PE gets
.venv/bin/haus print houses/catlin --sealed               # the submittal gate
.venv/bin/haus analysis houses/catlin                     # the engineered frame: IFC SAM, RISA DXF, CSV, PyNite script
.venv/bin/haus analysis houses/catlin --solve             # solve it in PyNite; reactions beside the records' demands
```

- `typehaus/engineering/` is a **leaf package**: it imports `model`/`resolve`/`quantities`/
  `wind` and **never `checks`**. Its output is an `EngineeringRecord` (demand, capacity,
  ratio, governing limit state, citation), not a `Finding` — `Finding` has nowhere to hold
  numbers. `checks/_authoring.engineered()` is the one bridge between them.
- **Inside it, imports run one way** (`test_package_leaves.py` fails on a ring). Lowest first:
  1. leaves: `item`, `memo`, `context` (`EngineeringContext`), and tables of values (`nds`,
     `glulam_values`, `soil`);
  2. readers, which return dataclasses or plain numbers and register nothing: `pier_basis` (the
     cast columns), `deck_tributary`, `balcony_loads`, `deck_bracing` (what ties a deck, and its
     wind), `roof_lateral`, `roof_moment`, `frame_cases`, `diaphragm_shares`, `head_restraint`,
     `column_head_uplift`, `post_readings`, `column_cage`, `round_column_flexure`, and a
     `<kind>_basis` for what other modules need of one calculation;
  3. calculations, which register a record with `@calc`. One reads another only where it consumes
     that one's record or key list, and its docstring says so ("Reads ..., one way");
  4. `registry`, which holds what registered and imports no calculation, then `__init__`, whose
     `_discover` loads every module, which is what registers them.
  A number two calculations need belongs in a reader, not in the first one that wrote it.
- **A published manufacturer table is a prescriptive read, not engineering.** A reviewer
  opens the document, finds the row, and the question is closed — nothing a seal adds to.
  Author a `PublishedSpan` on the element (source, the row in its own words, the member, the
  span, and the conditions the row assumes) and grade it with
  `checks/structural/published.py`, which refuses the row when the model drifts away from
  what it was read at (`carried_span`, `structure_width_ft`: increase-only guards). PBR cladding is the precedent: it stays out of the register on the
  strength of three published wall span tables. `engineered()` is for what no table
  publishes.
- **Every calculation is oracled against an independently hand-worked note** in
  `houses/<name>/notes/`, the way `typehaus/wind.py` is oracled against
  `catlin_truss_engineering.md`. A calc that only agrees with itself is not verified.
- **The analytical model is one graph, four readers** (decision #73). `typehaus/analytical/` is a leaf
  like `engineering/`; it builds the engineered items *and their load path* as nodes, members,
  supports and load cases, and the IFC4 structural analysis view (SAP2000/ETABS/Bonsai), the
  centreline DXF (RISA), `members.csv` and the PyNite script all read it. Fixity and releases are
  **derived and claimed**, each with a `basis`; the underivable goes in `gaps`. Loads are the ones
  the records consumed. PyNite (`dev`/`fea` extra) is the oracle: `tests/test_analytical_oracle.py`
  solves the exported graph against `notes/analytical_model_basis.md`.
- **draft** = this engine computed it and it checks out; `haus print` gates here, because
  draft approval is exactly what a permit-ready printoff is for. **sealed** = a licensed PE
  stamped it *and* the pinned fingerprint still matches the model. `haus print --sealed` is
  the second gate and it really does refuse.
- `typehaus/handover/` prints the records (calc package, PDF, handoff bundle). It sits above `checks`
  and `emit`; only `cli/` and `server/` import it.
- `haus calcs` writes `out/calcs/` — cover, derived design criteria, item register, gap
  register, collapsed assumptions, one calculation per design FAMILY, and an appendix:
  `appendix/<kind>.md` (the per-member data as a table) over one nine-section sheet per
  item. **`haus calcs --pdf` prints the calculations, not the appendix** — `--appendix`
  prints it, and the divider page says where it is; `haus handoff` prints it by default
  (`--no-appendix` drops it), because a seal binds to that PDF.
  Byte-deterministic and regenerated rather than maintained
  (`docs/calc-package-format.md`). Each kind declares its oracle note with
  `oracled_by(KIND, Oracle(...))`, and a test lints that every kind names one that exists.
- **`haus handoff` is the whole handover in one command**: `out/handoff/` carries the calc
  package, its PDF, only the notes those records cite, the models, a manifest of sha256s and
  `engineering.toml.draft` — the seal register as a FORM, fingerprints filled in and every
  human field a visible `<<blank>>`. The loader **refuses** a register still holding one, so
  the engine can scaffold without ever writing a seal. The bundle is byte-deterministic, or
  the manifest would prove nothing (`docs/handoff-bundle-format.md`).
- The seal lives in `houses/<name>/engineering.toml` (`docs/engineering-toml-format.md`),
  never on the elements: those are `# haus: editable` and undoable, and a stamp in plan
  source would be read back by the very records it is a statement about. **The engine reads
  that file and never writes it.** (It is *not* true that `_content_hash` pins a seal — a
  seal pins `engineering/fingerprint.fingerprint(record)`, which hashes the record's inputs
  and ratio and never the model's bytes. `_content_hash` reaches printed prose and the UI's
  concurrency revision only. What stales a seal is moving geometry or elevations.)
- `Result.NOT_APPLICABLE` is a fourth verdict — "the condition this rule governs does not
  exist in this building" — and must be **earned** from positive evidence of absence. "No
  masonry guard anywhere in the plan" is N/A. "No dryer modeled" in a house with a laundry
  is a real gap, and stays UNKNOWN.
