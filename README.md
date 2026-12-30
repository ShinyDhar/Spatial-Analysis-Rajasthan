# PM₂.₅ and recorded child malnutrition in Rajasthan

[Read the executed notebook](CAN_V3.ipynb) · [45,040 village rows](villages.csv) · [Data dictionary](DATA_DICTIONARY.md) · [Block data](data/blocks.csv) · [Model estimates](results/estimates.csv) · [Spatial diagnostics](results/spatial.csv)

**Do villages in blocks with higher PM₂.₅ record more child malnutrition cases?** The estimated difference is small and uncertain. Across 244 blocks, a ten-unit increase in the supplied PM₂.₅ measure corresponds to **0.038 additional cases per village** on average (95% HC3 interval −0.005 to 0.080). The available data cannot support geographic targeting of nutrition interventions.

This is a reanalysis of my 2024 J-PAL CAN fellowship recruitment exercise. It revisits how the unit of observation changes the inference. The findings describe an anonymised assignment dataset only.

![PM2.5 is geographically clustered while average village case counts show little spatial structure across the 244 blocks.](results/geography.png)

*Each dot represents one coded block. Locations are approximate. The two panels use different colour scales.*

## Why 45,040 rows became 244 observations

The assignment provides village polygons and health counts. PM₂.₅, rainfall, density, temperature, ultraviolet index and facility counts repeat unchanged within each census block. A village-level scatterplot therefore repeats the same exposure for as many as 523 villages. Another 262 rows have blank block codes. Treating those rows as one place would create a fictitious block.

I retained the 44,778 villages with codes, calculated each block’s average village count and gave each block equal weight. The original village rank correlation (0.00593) is reproducible from the frequency table. Correlating block means instead gives 0.08516. Aggregation changes both the ranking and the influence of larger blocks.

![Estimated differences and robust intervals for four specifications. All four intervals cross zero.](results/slopes.png)

*The interaction row shows the PM₂.₅ slope at mean daytime temperature. Each slope describes a difference in the number of recorded cases per village.*

## What survives the checks?

- **Weighting and adjustment.** Weighting by village count gives a slope of 0.037. Adjusting for density and daytime temperature gives 0.038. Each interval includes zero. I retired the earlier health-based subgroup analysis because defining groups using outcomes can distort comparisons within those groups.
- **Spatial dependence.** At eight nearest neighbours, Moran’s I is 0.695 for exposure and −0.003 for the primary residuals. The pattern persists at four and twelve neighbours. Residual permutations are diagnostic. HC3 permits unequal variance but assumes independence across blocks.
- **Measurement.** Village counts cover 0–13 almost uniformly. The effect of anonymisation is unknown. Dates, physical exposure units, the number of eligible children and screening coverage are unavailable. A follow-up study needs these before estimating prevalence or interpreting an exposure contrast as a health effect.

## What happens when we predict in another region?

A useful exposure-based rule would have to outperform a simple alternative in unseen blocks. I held out one of five longitude bands at a time, then repeated the test by latitude. The baseline gives every held-out block the mean of the training blocks.

| Held-out bands | Training mean | Linear PM₂.₅ model | Quadratic PM₂.₅ model |
|---|---:|---:|---:|
| West to east | 0.24376 | 0.24553 | 0.24614 |
| South to north | 0.24505 | 0.24501 | 0.24587 |

Values are mean absolute errors in cases per village, pooled across all 244 held-out predictions per orientation. Lower is better. The linear model gains only 0.00004 in one direction and loses 0.00177 in the other. Neither specification consistently improves on the baseline.

![Changes in held-out mean absolute error relative to the mean baseline](transfer.png)

*Bars below zero indicate lower error than the baseline. [Inspect errors by band](geographic_errors.csv).*

## How to audit the findings

The notebook answers eight questions, starting with missing block codes and ending with predictions in unseen areas. The most consequential check concerns the level at which variation occurs. All PM₂.₅ variation is between blocks, while only 0.466% of village malnutrition count variation is between blocks. Removing one block at a time leaves the fitted slope positive across all 244 refits, but the full-sample interval still includes zero.

The [village data](villages.csv) include all observed counts. For a quick check, filter to rows with a block code, then group by `cases`. The 14 categories range from 3,077 to 3,303 villages each. This near-uniform distribution also appears in other outcomes. It raises questions about how the data were generated and anonymised.

![Near-uniform frequencies across malnutrition and cancer counts](frequency.png)

## Reproduce

Run from the repository root in a clean Python 3.10 environment. The analysis uses the two included data files and needs no Google Drive account, live map service or individual records.

~~~sh
python -m pip install -r requirements.txt
python reproduce.py
~~~

The script executes every code cell, validates the notebook and recreates three results tables and four figures. The notebook checks sample sizes, frequency integrity and agreement with the original rank correlation. Each spatial diagnostic uses 999 permutations seeded at 2024.

## Data provenance

The assignment file was named `climate_health_anonymized_dataset.geojson`. [extract.py](extract.py) validates its SHA-256 digest, verifies unique village IDs and within-block constancy, then builds the village and block tables. The included CSVs omit original village identifiers and polygon boundaries. To rebuild both files from a copy of the original file, run `python extract.py path/to/climate_health_anonymized_dataset.geojson`.

| Column | Meaning |
|---|---|
| `block` | Census block code. The blank row pools uncoded records for audit purposes only. |
| `pm25`, `rain`, `uv` | PM₂.₅, rainfall and ultraviolet index as supplied |
| `day_temperature`, `night_temperature` | Raw land surface temperature measures. No unit conversion assumed. |
| `density`, `facilities` | Population density measure and number of rural healthcare facilities |
| `lon`, `lat` | Mean of village bounding-box centres, rounded to two decimals in CRS84. Disregard these coordinates for the blank row. |
| `n_0` through `n_13` | Number of villages with each recorded child malnutrition count |
