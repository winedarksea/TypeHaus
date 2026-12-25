"""Per-trade adapters: what a radius means and what may be emitted.

The search does not care which trade is asking — a bend is a bend and an obstacle is an
obstacle. What differs is two things, and each module here answers exactly those:

* **the radius** an obstacle is inflated by, which for a duct is not its diameter;
* **whether the found route is expressible at all** in the element the trade authors —
  a ``ConduitRun`` cannot say what a route in full 3-D found, and ``conduit.legalize``
  splits and *discloses* rather than emitting something that resolves wrong.

Whether a floor's members may be crossed is ``routing/members``'s.
"""
