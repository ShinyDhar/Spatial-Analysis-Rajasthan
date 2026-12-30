"""Derive reviewable village and block tables from the original CAN assignment file."""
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


HEALTH = {
    "number_of_tb_cases": "tb",
    "number_of_heart_disease_cases": "heart_disease",
    "number_of_cancer_cases": "cancer",
    "number_of_maternal_anemia_cases": "maternal_anemia",
    "number_of_smoker_cases": "smokers",
    "number_of_lung_problem_cases": "lung_problems",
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
            **{name: props[key] for key, name in {**FIELDS, **HEALTH}.items()},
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
    # Shuffle the rows before numbering, omitting the source key and village coordinates.
    release = villages.drop(columns=["lon", "lat", "village"]).sample(
        frac=1, random_state=2024, ignore_index=True
    )
    release.insert(0, "row_id", [f"V{i:05d}" for i in range(1, len(release) + 1)])
    return release, blocks.join(counts).reset_index()


if __name__ == "__main__":
    release, blocks = extract(sys.argv[1])
    release.to_csv("villages.csv", index=False, lineterminator="\n")
    blocks.to_csv("data/blocks.csv", index=False, lineterminator="\n")
