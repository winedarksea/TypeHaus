# Catlin's closed-cell spray foam: Enverge OnePass HFO, the owner's pick for every ccSPF line
# (DESIGN-LOG 2026-10-21). Figures from its own report so R316.5.11 reads the product, not a
# generic midpoint.

from typehaus import Material, inch

SPRAY_FOAM_MATERIALS = (
    Material(
        tag="enverge-onepass-hfo",
        name="Enverge OnePass HFO closed-cell spray foam (2.0 pcf)",
        r_per_inch=7.0,
        density=2.0 * 16.0185,
        permeability_perm_in=1.0 * 1.625,
        hatch="batt",
        color="#e8d9b5",
        finish="spray-foam",
        foam_plastic=True,
        air_impermeable=True,
        e84_indices=(25.0, 450.0),
        e84_max_thickness=inch(4.0),
        source=(
            "IAPMO UES ER-859 (rev. 2026-01-21, valid through 2027-02-28): §3.2.3 FSI <=25 / "
            "SDI <=450 (ASTM E84) at max 4 in. and nominal 2.0 pcf; §4.0 2.0 pcf in place; "
            "Table 1 R-14 at 2 in., R-21 at 3 in. (R-7.0/in.); §3.2.4 air-impermeable at "
            ">=1 in.; §3.2.5 <1.0 perm at 1 5/8 in. (ASTM E96 A), carried as 1.625 perm-in. "
            "https://forms.iapmo.org/ues_reports/reports/ER_0859.pdf"),
    ),
)
