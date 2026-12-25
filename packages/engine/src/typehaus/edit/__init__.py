"""Canvas edits: what a drag, a split or a duplicate changes, as patch operations.

``macros`` is the public door, ``remap`` says how references follow a changed wall, and
``assembly_ops`` / ``detail_ops`` are the library and detail-note edits. Each returns a
``MutationResult`` for ``source``'s coordinator to write.

The package sits above ``source`` and ``resolve`` because an edit reads resolved geometry;
only ``server`` and ``cli`` import it (``tests/test_package_leaves.py``).
"""
