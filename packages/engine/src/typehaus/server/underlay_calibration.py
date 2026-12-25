"""Save a traced drawing's calibration into the house's ``preferences.toml``."""

from __future__ import annotations

import re
import tomllib
from pathlib import Path
from typing import Any

from typehaus.takeoff.atomic import atomic_write_text


def write_underlay_calibration(preferences_path: Path, body: dict[str, Any]) -> None:
    """Set one underlay table's calibration, line by line.

    Every other line of the table stays: its other keys, its comments and its spacing.
    """
    path = str(body["path"])
    storey = str(body["storey"])
    numeric_keys = ("origin_x_m", "origin_y_m", "width_m", "height_m", "rotation_deg", "opacity")
    values = {key: float(body[key]) for key in numeric_keys}
    if values["width_m"] <= 0 or values["height_m"] <= 0 or not 0 < values["opacity"] <= 1:
        raise ValueError("underlay width/height must be positive and opacity must be in (0, 1]")
    lines = preferences_path.read_text().splitlines(keepends=True)
    starts = [index for index, line in enumerate(lines)
              if line.split("#")[0].strip() == "[[underlay]]"]
    for start in starts:
        end = next((index for index in range(start + 1, len(lines))
                    if lines[index].lstrip().startswith("[")), len(lines))
        # TOML's own quoting and comments, as the preferences loader reads them.
        fields = tomllib.loads("".join(lines[start:end]))["underlay"][0]
        if fields.get("path") != path or fields.get("storey") != storey:
            continue
        table = lines[start:end]
        last = max(i for i, line in enumerate(table) if line.split("#")[0].strip())
        table[last] = table[last].rstrip("\r\n") + "\n"  # the file may end on this line
        missing = []
        for key in numeric_keys:
            at = next((i for i, line in enumerate(table)
                       if line.split("#")[0].partition("=")[0].strip() == key), None)
            if at is None:
                missing.append(f"{key} = {values[key]:.8g}\n")
                continue
            # A number holds no "#", so whatever follows one is the line's comment.
            comment = re.search(r"\s*#.*", table[at])
            table[at] = f"{key} = {values[key]:.8g}{comment.group().rstrip() if comment else ''}\n"
        table[last + 1:last + 1] = missing
        lines[start:end] = table
        atomic_write_text(preferences_path, "".join(lines))
        return
    raise ValueError(f"configured underlay not found for {storey}: {path}")
