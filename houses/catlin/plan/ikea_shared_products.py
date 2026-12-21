"""IKEA stock three runs share: the SEKTION top frame and the matte white FÖRBÄTTRA panels.

Bought for the Study 2 window seat first (retired 2026-12-21 with the winder it stood under).
"""

from __future__ import annotations

from typehaus.model import Product, inch

SEKTION_TOP_FRAME_24_15 = Product(
    tag="PROD-IKEA-SEKTION-TOP-24-24-15", brand="IKEA", model="SEKTION 24x24x15 top",
    sku="904.997.35", name='SEKTION white top cabinet with ventilation, 24 x 24 x 15"',
    url="https://www.ikea.com/us/en/p/sektion-top-cabinet-with-ventilation-white-90499735/",
    source=("IKEA US listing, read 2026-10-02: $88; 23 5/8\" without rail, 24\" with rail; "
            "15\" frame, 3/4\" panels, vent cut-outs in top and bottom panels. IKEA's "
            "configuration pairs it with a 24x15 front on UTRUSTA 804.654.15 horizontal "
            "hinges ($52/2-pack)."),
)
FORBATTRA_MATTE_WHITE_80 = Product(
    tag="PROD-IKEA-FORBATTRA-MATTE-25-80", brand="IKEA", model="FÖRBÄTTRA matte white 25x80",
    sku="205.678.36", name='FÖRBÄTTRA matte white cover panel, 25 x 80"',
    url="https://www.ikea.com/us/en/p/foerbaettra-cover-panel-matte-white-20567836/",
    source='IKEA US listing, read 2026-10-02: $127; 24 5/8" x 80", 1/2" thick.',
    stock_width=inch(24.625), stock_length=inch(80),
)
FORBATTRA_MATTE_WHITE_30 = Product(
    tag="PROD-IKEA-FORBATTRA-MATTE-25-30", brand="IKEA", model="FÖRBÄTTRA matte white 25x30",
    sku="405.678.35", name='FÖRBÄTTRA matte white cover panel, 25 x 30"',
    url="https://www.ikea.com/us/en/p/foerbaettra-cover-panel-matte-white-40567835/",
    source='IKEA US listing, read 2026-10-02: $53; 24 5/8" x 30", 1/2" thick, site-cuttable.',
    stock_width=inch(24.625), stock_length=inch(30),
)
IKEA_SHARED_PRODUCTS = (SEKTION_TOP_FRAME_24_15, FORBATTRA_MATTE_WHITE_80, FORBATTRA_MATTE_WHITE_30)
