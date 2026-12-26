"""Material — the numeric substrate of R-value, takeoffs, and building science (#41)."""

from __future__ import annotations

from typing import Literal

from pydantic import AliasChoices, Field, field_validator

from typehaus.model.base import HausModel
from typehaus.model.cladding_trim import TrimCondition
from typehaus.model.paint import PaintSpec
from typehaus.model.published_cladding import PublishedCladdingLoad
from typehaus.model.registry import register_constructor
from typehaus.model.roofing import ShingleSpec
from typehaus.model.surface import MasonrySurface, TileSurface
from typehaus.model.trim_fastening import TrimFastening
from typehaus.quantities import Length


class Material(HausModel):
    """A named material. All numeric fields optional; a calc missing one reports
    UNKNOWN rather than crashing (#32). Provenance is one freeform note (#46)."""

    tag: str
    name: str
    # r_per_inch: US R-value per inch of thickness (drives R-value rollup).
    r_per_inch: float | None = None
    # Water-vapour *permeability* — US perm-inch, i.e. perms for one inch of thickness
    # (grain/(ft²·h·inHg·in)). The Glaser walk divides it by the layer thickness.
    # Author this for bulk materials whose vapour resistance scales with depth (foam,
    # mineral wool, lumber, concrete). Sheet goods use ``vapor_permeance_perms`` instead.
    # ``perm_rating`` is its old name, still read.
    permeability_perm_in: float | None = Field(
        default=None, validation_alias=AliasChoices("permeability_perm_in", "perm_rating"))
    # Water-vapour *permeance* of the product as installed — US perms, thickness-independent.
    # Author this where the published ASTM E96 rating belongs to the finished sheet rather
    # than to a depth of substance (housewrap, metal cladding, foil facers, composite
    # sheathing panels): dividing such a rating by a nominal thickness would invent a number
    # the test never measured. Takes precedence over ``permeability_perm_in`` when both are present.
    # ``0.0`` is meaningful and distinct from ``None``: a true vapour barrier, not missing data.
    vapor_permeance_perms: float | None = None
    density: float | None = None  # kg/m³ (thermal mass / dead load headroom)
    # kg/m² of finished surface, for a layer whose THICKNESS is a profile depth rather than a
    # depth of material. A 7/8" corrugated panel is 7/8" of wall and about 0.018" of steel,
    # so `density × thickness` overstates its weight by roughly fifty times — which nothing
    # noticed until `structural.masonry_guard_bearing` weighed a framed screen guard at
    # 402 plf and sent it looking for a masonry bearing line. Where this is stated it WINS
    # over `density × thickness` for dead load; `density` stays what it is (the material's
    # own, for thermal mass), and nothing else reads this.
    areal_density_kg_m2: float | None = None
    specific_heat: float | None = None  # J/kg·K (dynamic-sim headroom, unused)
    # Fraction of incident solar radiation this surface ABSORBS, 0..1 — i.e.
    # ``1 − solar reflectance``. A published optical property (a metal roofing colour guide
    # states SR; a cool-roof rating council listing states SR and SRI), not a preference and
    # not derivable from ``color``, which is an sRGB presentation triple and says nothing
    # about the near-infrared where most of the energy is.
    #
    # Read by the roof's SOL-AIR term in the cooling load
    # (``checks/building_science/solar.py``): a roof is solar-dominated and nearly
    # ΔT-independent, so charging it the same 15 °F cooling ΔT as a wall understates it
    # several times over. ``None`` means nobody has stated the colour's optics, and the
    # cooling load then carries the roof at the plain air ΔT and says so in the sizing
    # checks' message — an omission a reader can see, rather than an assumed absorptance.
    solar_absorptance: float | None = None
    # Clean aggregate a sub-slab radon system may draw through (its gradation is the code's:
    # ``checks/code/.../radon.py``). False = known not to be; None = not stated.
    gas_permeable: bool | None = None
    # Presentation: hatch/color key into the Nordic palette.
    hatch: str | None = None
    color: str | None = None
    # The colour of the finished face, ``#rrggbb``, where ``color`` is only the drawing's tone
    # (a painted coil hatched as metal). The 3D emitters and the viewer read it first; None
    # leaves them ``color``, or the neutral coil white on a metal panel ``finish``.
    paint_color: str | None = None
    # Presentation: the named 3D finish recipe (coursing module, mortar colour, jitter) this
    # material renders with — "brick", "white-brick", "cmu", "standing-seam". Authoring it is
    # how a material *declares* its appearance; without it the renderers fall back to guessing
    # from substrings in the tag, which cannot tell white brick from red. Recipes are defined
    # once per surface (ui/src/three/materials.ts MASONRY_STYLES, emit/gltf/emitter.py).
    finish: str | None = None
    # The body this material makes: "concrete" is a pour, "masonry" is laid units (block,
    # brick, stone). Bearing, sills, anchors and veneer read it, never the tag, so a
    # house's own mix or brick states it. A finish that only looks like one leaves it unset.
    mineral_body: Literal["concrete", "masonry"] | None = None
    # Who installs it: a trade of ``vocabulary/trades.py``, for a material whose name does not say
    # (``trade_rules.material_trade``). None reads the tag's generic words, then the layer.
    trade: str | None = None
    # How far a laid wall of this unit moves unrestrained, per unit length (moisture, freezing
    # and thermal): 0.0009 for clay brick (BIA Technical Note 18). A veneer's soft joints are
    # sized off it; None is unread, so its joints are UNKNOWN.
    masonry_movement: float | None = None
    # Spacing of the lines the laid product shows on an elevation: seam, batten, side lap or
    # course. None draws ``emit/draw/elevation_finish``'s usual spacing for its finish.
    module_width: Length | None = None
    # The pattern's own parameters, where the look is a product's (``model/surface.py``).
    surface: TileSurface | MasonrySurface | None = None
    # A perforated sheet's published holes: their diameter and the open fraction of the face
    # (0..1). Insect-tightness and a vent's net free area read these, never a constant, so a
    # supplier's different sheet regrades without an engine change. None = unstated.
    perforation_hole_in: float | None = None
    open_area_fraction: float | None = None
    # An asphalt shingle's maker read (``model/roofing.py``); graded by ``code.R905_*``.
    shingle: ShingleSpec | None = None
    # Purchasing metadata for decorative sheet goods; veneer species is not sawn stock.
    panel_face_grade: str | None = None
    panel_core: str | None = None
    panel_veneer_species: str | None = None
    panel_nominal_thickness_in: float | None = None
    # Wood that carries a chemical preservative — KDAT, ACQ/CA-treated stock, treated
    # glulam. **Not decoration, and not the same question as "is it outdoors".** Modern
    # copper-based preservatives corrode plain G90 zinc, so IRC R317.3.1 requires every
    # fastener and connector in CONTACT with treated wood to be hot-dip galvanized (G185 /
    # ZMAX), stainless, silicon bronze or copper — and Simpson publish the same instruction
    # per part. ``takeoff/uplift.py`` reads this off the member a tie lands on to pick the
    # coating, which is why it lives on the material rather than in a house's prose: a roof
    # truss on a dry SPF plate under a vented attic must NOT be swept up by an
    # "exterior/interior" flag, and it is not swept up by this one.
    preservative_treated: bool = False
    # A wood structural panel (OSB, plywood, APA Rated Siding): sheathing that supports the
    # WSP bracing method (``resolve/braced_walls.py``). A house-local panel states it too.
    structural_panel: bool = False
    # A panel with a finished weather face (APA Rated Siding): no R602.3(3) sheathing row.
    siding_panel: bool = False
    # Bought as a 4x8 sheet: a ``panel`` member of it is ripped and ordered by the sheet
    # (``takeoff/sheet_rips.py``). Coil, foam and sticks wear ``panel`` too and stay lineal.
    sheet_stock: bool = False
    # A *coating* rather than a covering: a sealer, stain or paint that adds no measurable
    # thickness to what it is applied over. It still bills — by coverage area, with no waste
    # allowance — but it has no plane of its own, so the renderers must not draw one for it.
    # Drawing one is how a sealed slab reads as two floors: the slab, plus a finish plane
    # sitting on the same face (→ TODO "the garage seems to have two floors").
    coating: bool = False
    # The continuous-skin family this cladding belongs to, where a building wears one skin in
    # more than one specification. ``resolve.roof_edge_geometry.continuous_skin_cladding`` asks
    # "do the walls and the roofing read as one unbroken material over a flush edge?", and it
    # used to answer by comparing material TAGS. That is right until a house splits one skin
    # into several tags for a reason that has nothing to do with appearance — seam profile,
    # gauge, coating — at which point tag equality says "mixed cladding" about panels that a
    # roofer runs unbroken from grade to ridge, and the flush edge silently reverts to a
    # fascia-and-drip-edge detail nobody drew.
    #
    # Two materials sharing a ``skin_family`` are one skin for that purpose and no other: it
    # changes no quantity, no price and no building-science number. Leave it None and the old
    # tag comparison is exactly what happens, so no existing house moves.
    skin_family: str | None = None
    # Catalog profile keys, indexed by the edge condition they terminate.
    trim_kit: dict[TrimCondition, str] = {}
    # Specific ridge profile; the standing-seam finish alone is not a product identity.
    # "IMAGE_II_RIDGE_COVER" closes the ridge (7 in cover, Z-closure); "IMAGE_II_VENTED_PEAK"
    # vents it (the same cover over Profile Vent and its clips, RDM 5/2024 p. 41).
    roof_ridge_trim_profile: str | None = None
    # The catalog eave and rake kit this roof covering takes where its edge is wrapped (no
    # fascia board): "IMAGE_II" puts the Extended Eave and Residential Rake on the edge.
    roof_edge_trim_kit: str | None = None
    # This cladding panel is fixed by screws driven through its FACE into the substrate,
    # rather than by concealed clips or a folded seam. It is what lets ``takeoff.fasteners``
    # bill the panel screws as a counted part: on a clipped or seamed panel the fixings ride
    # inside the $/SF cladding rate and counting them again would double-bill them. So the
    # default is False and only a panel that really is face-fastened opts in — the flag is
    # the double-billing guard, not a description of the profile.
    exposed_fastener: bool = False
    # The panel maker's published allowable-load row (outward and inward, at a fastener
    # spacing), quoted with its drift guards. ``structural.cladding_wind`` grades the C&C
    # wind demand against it as a prescriptive read. A product fact the house declares —
    # the engine ships none.
    published_cladding: PublishedCladdingLoad | None = None
    # What the manufacturer's own literature says about the support this panel may be
    # fastened to, quoted rather than summarised. A panel over open girts is on-label or it
    # is not, and that turns on one sentence in one guide; a boolean would lose which guide
    # and which words. ``structural.cladding_wind`` is UNKNOWN without it: a panel no
    # literature puts on girts is the wrong product, not a table to read.
    open_framing_source: str | None = None
    # The panel fastener, as the order spells it, and the two dimensions a withdrawal
    # calculation needs from it. Prose plus numbers for the same reason: the prose is what
    # gets bought, the numbers are what gets graded, and a diameter parsed out of a
    # description would silently accept "#10-12" as 10 inches.
    #
    # There is no capacity here. Withdrawal is COMPUTED per NDS §12.2 from the diameter,
    # the penetration and the SUPPORT material's specific gravity — no manufacturer
    # publishes a pull-out value for a concealed-leg panel screw into wood, and a rational
    # design from the code's own equation is what IAPMO UES ER-309 expressly authorises.
    panel_fastener: str | None = None
    panel_fastener_diameter_in: float | None = None
    panel_fastener_length_in: float | None = None
    # The fastener HEAD's bearing diameter, d'w — the third dimension, and it grades a
    # different failure mode from the other two. IRC R703.1.2 names head pull-through
    # alongside bending and withdrawal, and pull-through is the head pulling through the
    # PANEL, so it reads the head and the sheet, not the shank and the wood. A pancake
    # head is the whole point of a concealed-leg screw (it has to sit under the batten),
    # and it is also the smallest head in the catalogue — which is exactly why the mode is
    # graded rather than assumed. Absent, ``structural.cladding_fastener`` omits the
    # state rather than guessing a head size.
    panel_fastener_head_dia_in: float | None = None
    # Net coverage of one panel, in inches — the width one run of fasteners is responsible
    # for. It is the tributary width in the withdrawal demand, so it moves the answer
    # directly, and it is a product fact (11", 12", 16") that no dimension in the assembly
    # implies.
    fastener_coverage_in: float | None = None
    # The CONCEALED panel screw as a counted part (decision #105): the catalog model to bill
    # and the spacing along the fastened edge. ``ceil(area / (coverage x pitch))``. Set only
    # where ``exposed_fastener`` is False, or the screws bill twice. No pitch: one screw per
    # support crossing, at the host wall's girt spacing (``takeoff/panel_fasteners.py``).
    panel_fastener_part: str | None = None
    panel_fastener_pitch_in: float | None = None
    # Vinyl siding's published allowable negative wind load (ASD psf) as nailed to studs: the
    # rating IRC R703.11.2 compares to Table R703.11.2 over foam (``structural.siding_attachment``).
    siding_wind_rating_psf: float | None = None
    # Trim fixed to wood (fascia coil, soffit channel, PVC base): counted per billed run
    # (``takeoff/trim_fasteners.py``, decision #147).
    trim_fastening: TrimFastening | None = None
    # Specific gravity, G, of a WOOD material, oven-dry — NDS 2018 Table 12.3.3A. It is a
    # species fact, not a section fact, so it belongs on the material and not on a framing
    # spec. The one consumer is fastener withdrawal, where W = 2850 G^2 D and the answer
    # goes as the SQUARE of it: reading SPF (0.42) as southern pine (0.55) is a 1.7x error
    # in a capacity, which is why nothing here defaults it.
    specific_gravity: float | None = None
    # Sawn framing's species and grade as the NDS Supplement names its row ("Southern Pine No.
    # 2"): what picks its design values. Not ``species``, which admits a finish wood to a takeoff.
    stress_grade: str | None = None
    # Gypsum board grade, where the material *is* gypsum board. Not a general fire-rating
    # field: residential construction has exactly two rated assemblies (the garage/dwelling
    # separation and a dwelling-unit separation), and putting a fire-resistance rating on
    # every assembly would mean authoring a number for hundreds of walls that nobody tested.
    # The grade of the board, on the other hand, is printed on the board.
    #
    # ``code.R302_5_garage_separation`` reads it for R302.6's 5/8" Type X requirement where
    # habitable space sits above a garage; without it that sub-rule can only report UNKNOWN.
    gypsum_type: Literal["regular", "type-x", "type-c"] | None = None
    # The board's facer: paper fails a WET/HUMID room (R702.3.7 asks for a water-resistant
    # backer), glass-mat does not. None on anything that is not gypsum.
    gypsum_facer: Literal["paper", "glass-mat"] | None = None
    # Performance upgrades printed on the board, beyond the fire grade above.
    gypsum_upgrades: tuple[Literal["abuse-resistant", "mold-resistant"], ...] = ()
    # This material is a FOAM PLASTIC in the sense of IRC R316 — a cellular plastic
    # insulation, whether rigid board, spray-applied or a stay-in-place form. Authored, for
    # the same reason ``gypsum_type`` is: ``code.R316_4`` has to know which layers the
    # thermal-barrier rule is about, and the alternatives are guessing from substrings in
    # the tag ("eps", "iso", "foam") or from ``hatch``. Both are exactly the mistake
    # ``checks/code/residential/fire_separation.py`` warns against — they work for a
    # library that spells it "polyiso" and fail silently for one that spells it "CI-board",
    # and a fire rule that silently stops applying is worse than no rule.
    #
    # It is a property of the substance and nothing else: it changes no R-value, no
    # quantity, no price. Mineral wool and fiberglass are not foam plastics and must stay
    # False — R316 does not reach them, and marking them would demand a thermal barrier
    # over every batt in the house.
    foam_plastic: bool = False
    # Foam the factory bonds to its sheathing panel (ZIP-R). The two go up as one nailed
    # sheet, so nothing outboard is screwed through it (``takeoff/fasteners.py``).
    bonded_to_sheathing: bool = False
    # The R316.6 specific approval that lets THIS foam product stand without the R316.4
    # thermal barrier: report number, section and its limits, quoted (e.g. "Intertek
    # CCRR-0435 §5.5 ... max 4 in."). ``code.R316_4`` passes the layer and prints it. A
    # product fact: set only on a named-product entry (house-local, or a library row that
    # names one product, e.g. polyiso-tsx-8500), never on a generic one.
    thermal_barrier_listing: str | None = None
    # That approval's own limit where it waives R316.4 on walls only and only up to a
    # thickness (DrJ TER 1309-03 §6.6.2.1: 4 1/2" on walls). Set, ``code.R316_4`` passes the
    # foam only on a wall at or under it; unset keeps the listing's waiver unconditional.
    exposed_ok_walls_max: Length | None = None
    # ASTM E84 (flame-spread, smoke-developed) indices the product's report holds at or under
    # ``e84_max_thickness``: R316.5.11 item 3 (rim foam) asks <= 25 / 450. Product facts.
    e84_indices: tuple[float, float] | None = None
    e84_max_thickness: Length | None = None
    # "Air-impermeable insulation" as IRC R806.5 / R202 uses the phrase: an insulation
    # tested at <= 0.02 L/s.m2 at 75 Pa by ASTM E2178 or E283. Closed-cell spray foam and
    # rigid board qualify; every fibre insulation does not, at any density. It is authored
    # rather than inferred because no other number in this file implies it — vapour
    # permeance is a different transport property, and a 0.3-perm fibreglass batt does not
    # exist while a 116-perm one that is also air-impermeable would not either. The one
    # consumer is ``code.R806_5_unvented_roof``, where the phrase decides whether a fill may
    # be the condensation control against a sealed deck.
    air_impermeable: bool = False
    # This material is ENGINEERED STONE — a quartz/resin slab, as distinct from natural
    # granite, from sintered porcelain and from anything a mill cuts. Authored for the same
    # reason ``foam_plastic`` and ``air_impermeable`` are: the one consumer
    # (``advisory.countertop_overhang``) has to know which countertops the fabricators'
    # cantilever limit reaches, and the alternatives are guessing from a tag substring
    # ("quartz", "silestone", "caesarstone") or from ``hatch``, which says "masonry" about
    # brick and tile too. A limit that silently stops applying is worse than no limit.
    #
    # It is a property of the substance and nothing else: no R-value, no quantity, no price.
    engineered_stone: bool = False
    # Wood species ("basswood", "oak", "walnut", "elm", ...) where the material *is* a wood
    # product an estimator orders by species. Authoring it is what admits the material into
    # the species-split ``wood_surfaces`` takeoff; a wood-ish tag without it stays out —
    # species by tag-substring guessing is exactly what this field retires.
    species: str | None = None
    # Presentation only; independent of the board profile and the construction finish spec.
    wood_surface: Literal["natural-clear", "unfinished", "painted"] | None = None
    # True only when this material is supplied as rough stock for a custom mill to run.
    # Species says what a wood product IS; it must not also imply how it is procured.  A
    # factory-made oak floor remains species="oak" while staying out of ``haus millwork``.
    requires_custom_milling: bool = False
    # Board feet ordered per square foot of coverage, on nominal stock thickness: 1.0 for
    # 4/4 stock, 1.25 for 5/4. None means "no board-feet figure" — the takeoff omits the
    # column rather than inventing a thickness (#32).
    stock_bf_per_sqft: float | None = None
    # Nominal rough thickness in quarters: 4 for 4/4, 8 for 8/4. ``stock_bf_per_sqft``
    # answers "how many board feet per square foot of coverage", which is what a *sheet*
    # or *liner* material is ordered by; it cannot express the thickness of a discrete
    # board a mill cuts one at a time. A shelf, a stool and a tread are ordered by naming
    # the stock, and 4/4 and 8/4 at the same coverage are two different orders.
    nominal_quarters: int | None = None
    # What the mill runs on the piece: "S4S", "T&G", "shiplap", "bullnose", "eased".
    # It is a property of the product — the column a milling schedule actually needs, and
    # the one thing about a board a coverage factor cannot carry (a T&G board's face width
    # exceeds its coverage width by the tongue; a shiplap's by the lap).
    milling_profile: str | None = None
    # How far this finish stands PROUD of what it is laid over, in inches — the number a
    # walking-surface calculation needs and the one thing a `floor_finish` tag could not
    # say. A storey datum is the top of joists, a deck's ``deck_z1_m`` is the top of the
    # subfloor, and the plane a foot actually lands on is this much above that.
    #
    # ** IT IS THE WHOLE BUILD-UP, COMPANION LAYERS INCLUDED. ** A room names one finish,
    # not a stack, so a number that omitted the pad under the carpet or the membrane under
    # the tile would not answer the only question it is asked. The companion materials
    # (``carpet-pad``, ``lvp-underlayment``, ``tile-uncoupling-membrane``) therefore leave
    # this unset: their depth is already inside the finish they are ordered with, and
    # authoring it twice would count it twice.
    #
    # ``None`` is "not authored" and callers must report UNKNOWN rather than assume zero
    # (#32) — a covering whose depth nobody stated is not a covering with no depth. The
    # honest zero is ``coating=True``, which says outright that a sealer or a polish adds
    # no plane of its own; readers must treat a coating as 0.0 without needing a number
    # here.
    finish_thickness_in: float | None = None
    # The widest board this stock comes in, in inches: an owner-supply fact about one
    # species' logs. ``takeoff/hardwood.py`` reads it ahead of
    # ``MillworkStandard.max_board_width`` for the layup column. ``None`` is the standard's.
    max_board_width_in: float | None = None
    # The stone/solid-surface analogue: the slab or sheet this material is cut from, in
    # inches (length, width). ``advisory.countertop_fabrication`` fits each piece to it.
    slab_size_in: tuple[float, float] | None = None
    # Inside-corner radius a fabricated piece needs, inches (a solid-surface bulletin's
    # minimum). None = the stone yards' 3/8" (``resolve/countertop_edges.py``).
    inside_corner_radius_in: float | None = None
    # Extra materials ordered over the same floor area. The installed height above already
    # includes these layers; this tuple exists only for the priced takeoff.
    floor_companion_refs: tuple[str, ...] = ()
    # Ordering waste as a fraction of the net floor area; None is ``takeoff/finishes.py``'s
    # default for goods cut to a room. A coating measured by coverage rate says 0.
    floor_waste_fraction: float | None = None
    # A floating floor (click-lock plank): it must not be pinned, so fixed casework with a
    # ``toe_kick_depth`` stands on the subfloor and the covering runs under its kick only
    # (``resolve/fixture_floor_finish.py``). Other coverings run under casework as before.
    floating: bool = False
    # What a FLOOR finish wants at the wall (``resolve/interior_trim.py``): "trim" is the
    # wood base board, "tile" a cut-tile base, "integral_cove" sheet flooring flashed up the
    # wall, "resilient_base" a set-on rubber or vinyl cove base, "none" nothing. ``None``
    # means "trim". Authored on the floor, not on the room or an engine table, because the
    # base is a fact about the floor (decision #57).
    base_detail: Literal["trim", "tile", "integral_cove", "resilient_base", "none"] | None = None
    # The base's own height where it is a bought profile (a 4" rubber cove), from the
    # product's sheet; ``None`` takes ``TrimStandard.base_height``.
    base_height: Length | None = None
    # The sealant along the base's toe where it meets this floor (the floor's perimeter
    # movement joint), billed by the LF of base. Authored on the floor (decision #57).
    base_joint_ref: str | None = None
    # A paint coating's system: sheen, colour, primer, mark (``model/paint.py``, #113).
    paint: PaintSpec | None = None
    # The chosen product this material *is*, by ``Product.tag`` (model/product.py).
    # ``None`` is the ordinary case: "5/8\" type X gypsum board" is a specification, and a
    # specification is what most of a house is bought against. Naming a product narrows it
    # to one manufacturer's item, which is worth doing exactly where the choice has been
    # made and matters — a cladding coil colour, a floor finish. Identity only: it moves no
    # quantity and carries no price (#28).
    product_ref: str | None = None
    # Optional freeform provenance (URL, standard, or "generic assumption") (#46).
    source: str | None = None

    @field_validator("module_width")
    @classmethod
    def _module_is_positive(cls, value: Length | None) -> Length | None:
        if value is not None and value.meters <= 0.0:
            raise ValueError("module_width must be greater than zero")
        return value

    def vapor_permeance_at(self, thickness_inches: float) -> float | None:
        """Permeance in US perms for ``thickness_inches`` of this material, or None.

        None means "not authored" — the caller must report UNKNOWN naming this material
        rather than substitute a default (#32). A returned ``0.0`` is a sourced vapour
        barrier: no vapour crosses it.
        """
        if self.vapor_permeance_perms is not None:
            return self.vapor_permeance_perms
        permeability = self.permeability_perm_in
        if permeability is None or permeability <= 0.0 or thickness_inches <= 0.0:
            return None
        return permeability / thickness_inches


register_constructor("Material", Material)
