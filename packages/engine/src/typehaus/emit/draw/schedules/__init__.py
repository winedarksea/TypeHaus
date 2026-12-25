"""Table pages of the permit set, one module per trade.

``sheets.py`` owns the sheet *index* — what pages exist, in what order, at what size.
This package owns what goes on the table pages themselves, which is where nearly all of
that module's length was. The split is by trade because that is how the sheets are
numbered (A-6xx, S-1xx, E-6xx) and how a reader looks for them. Import from the module itself.
"""
