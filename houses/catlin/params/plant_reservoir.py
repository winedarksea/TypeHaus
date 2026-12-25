"""Plant reservoir water budget; notes/plant_reservoir.md explains each allowance.

Fill and cutoff marks must be established with measured water before this budget is
commissioned: the tank's outside profile is a drawing envelope, not a capacity curve.
"""

from dataclasses import dataclass

from typehaus.quantities import M_PER_IN

US_GALLON_M3 = 0.003785411784


@dataclass(frozen=True)
class ReservoirWaterBudget:
    nominal_gallons: float = 10.0
    normal_fill_gallons: float = 9.0
    unusable_gallons: float = 1.0
    reserve_gallons: float = 1.0
    vacation_days: int = 10
    plants_per_zone: int = 12
    zone_count: int = 2
    emitter_gallons_per_hour: float = 0.5
    # Includes both full 50-ft 0.600-inch-ID headers, 100 ft of 0.170-inch-ID outlet
    # tube, suction legs and filter bodies; remeasure if installed lengths increase.
    retained_line_gallons: float = 1.75
    displaced_floor_area_m2: float = 36 * 12 * M_PER_IN**2

    @property
    def watering_gallons(self) -> float:
        return self.normal_fill_gallons - self.unusable_gallons - self.reserve_gallons

    @property
    def maximum_daily_gallons(self) -> float:
        return self.watering_gallons / self.vacation_days

    @property
    def daily_zone_runtime_seconds(self) -> float:
        return (
            self.maximum_daily_gallons
            / self.zone_count
            / (self.plants_per_zone * self.emitter_gallons_per_hour)
            * 3600
        )

    @property
    def fault_release_gallons(self) -> float:
        return self.nominal_gallons + self.retained_line_gallons

    def spill_depth_m(self, floor_area_m2: float, tank_footprint_m2: float) -> float:
        available = floor_area_m2 - tank_footprint_m2 - self.displaced_floor_area_m2
        if available <= 0:
            raise ValueError("reservoir containment requires positive unobstructed floor area")
        return self.fault_release_gallons * US_GALLON_M3 / available


WATER_BUDGET = ReservoirWaterBudget()
