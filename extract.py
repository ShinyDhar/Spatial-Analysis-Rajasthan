"""Derive the small, auditable block table from the original CAN assignment file."""
from hashlib import sha256
import json
from pathlib import Path
import sys

import pandas as pd

SOURCE_SHA256 = "9c0d38472e9cb95d601f246cd544f71d958772645512ce9ce613a9a5a7b76f19"
FIELDS = {
    "pm_2.5": "pm25", "population_density": "density", "rain": "rain",
    "land_surface_temperature_during_day": "day_temperature",
    "land_surface_temperature_during_night": "night_temperature",
    "ultraviolet_index": "uv", "rural_facilities": "facilities",
}


def records(features):
    for feature in features:
        props, geom = feature["properties"], feature["geometry"]
        if geom["type"] != "Polygon":
            raise ValueError("Expected village polygons")
        lon, lat = zip(*geom["coordinates"][0])
        yield {
            "block": props["block_code_census"], "village": props["rajas_id"],
            "cases": props["number_of_child_malnutrition_cases"],
            "lon": (min(lon) + max(lon)) / 2, "lat": (min(lat) + max(lat)) / 2,
            **{name: props[key] for key, name in FIELDS.items()},
        }


def extract(path):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != SOURCE_SHA256:
        raise ValueError("Source differs from the documented assignment file")
    geo = json.loads(raw)
    assert geo["crs"]["properties"]["name"].endswith("CRS84")
    villages = pd.DataFrame.from_records(records(geo["features"]))
    assert len(villages) == 45040 and villages.village.is_unique
    assert not villages.isna().any().any()
    assert villages.cases.isin(range(14)).all()
    groups = villages.groupby("block")
    covariates = list(FIELDS.values())
    assert groups.ngroups == 245 and groups[covariates].nunique().eq(1).all().all()
    blocks = groups[covariates].first()
    blocks[["lon", "lat"]] = groups[["lon", "lat"]].mean().round(2)
    counts = pd.crosstab(villages.block, villages.cases).add_prefix("n_")
    return blocks.join(counts).reset_index()


if __name__ == "__main__":
    extract(sys.argv[1]).to_csv("data/blocks.csv", index=False, lineterminator="\n")
