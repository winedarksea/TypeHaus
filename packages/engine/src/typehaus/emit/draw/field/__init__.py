"""11x17 field pages (``haus print --paper ledger --field``): the 24x36 sheets re-framed at
their own scale, not shrunk.

``content`` reads a sheet's drawings, tables and notes off its views; ``tiles`` cuts a drawing
too big for a page; ``pages`` lays a sheet out, ``draw`` draws it; ``write`` binds the set and
``packet`` one crew's part of it. Which sheets are printed is the caller's.
"""
