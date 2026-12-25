"""Drawings of purchased products, one module each, keyed by the name a type draws with.

Each builder registers itself with the facts its drawing carries (``register_symbol``). Generic
shapes stay in ``model/placeable_symbols``. To add a product, write its module here.
"""

from importlib import import_module
from pkgutil import iter_modules

for _module in iter_modules(__path__):
    import_module(f"{__name__}.{_module.name}")
