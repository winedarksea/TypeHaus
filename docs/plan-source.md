# Plan source: ids and the editable dialect

What a plan file may contain, and how an element keeps its identity. For a first house start with
[new-house.md](new-house.md).

## Ids

| Name | Who sets it | May it change? |
|---|---|---|
| `uid` | `haus fmt` or the editor, 10 random characters | Never. It is the element's identity. |
| `tag` | You: `W-101`, `D-103`, `RM-KITCHEN` | Freely. Unique in the plan; it is what findings and schedules print. |
| IFC GlobalId | Derived from the project's uuid and the uid | Only if one of those changes. |

- Never write a uid by hand. Leave it out and run `haus fmt`.
- Renaming an element or moving it to another storey keeps its uid, so `haus diff` still matches it.
- A generated part (a stud, a joist) takes a uid under its parent's, so it is stable too.
- `haus build` never changes source. Only `haus fmt` and the editor do.

## Where things go

| Path | What it is |
|---|---|
| `plan/manifest.py` | Assembles the `PlanModel`. States `format_version` and `requires_engine`, which are read without importing it. |
| `plan/**/*.py` with the marker | Declarations that the editor can change |
| `params/*.py` | Ordinary Python: loops, arithmetic, functions that return elements. The editor shows these read-only. |

## The editable dialect

A file whose header carries `# haus: editable` is linted against a list of what is allowed
(`source/dialect.py`). Everything else is an error with a file and line.

**Allowed**

- Imports from `typehaus` and `library`, as `from … import …`.
- `NAME = <expression>`, and element calls.
- Calls to known constructors with keyword arguments. Quantities may be positional: `ft(12, 6)`.
- Strings, numbers, `True`, `False`, `None`, a minus sign on a number, tuples, lists and sets.
- A name defined or imported in the file, and an enum member: `Occupancy.KITCHEN`.

**Not allowed**

- Any operator: `ft(12) + ft(6)` is an error.
- Loops, conditions, comprehensions, functions, classes, lambdas.
- f-strings, subscripts, starred arguments, `import x`, `from x import *`.
- Two strings side by side joined into one.
- Two easy slips: a tuple of one needs its comma, `(a,)`, and there is no `frozenset`.

Arithmetic belongs in `params/`. The limits are what let the editor rewrite a file safely, and what
make an editable file safe to read from a stranger.
