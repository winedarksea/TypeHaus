"""11x17 field pages (``haus print --paper ledger --field``): the 24x36 sheets re-framed at
their own scale, not shrunk.

``content`` reads a sheet's drawings, tables and notes off its views; ``tiles`` cuts a drawing
too big for a page; ``pages`` lays a sheet out and draws it; ``write`` binds the set. Which
sheets are printed is the caller's: ``write_field_set`` takes the list.
"""
