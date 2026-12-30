# Data dictionary

## Village release

[villages.csv](villages.csv) contains 45,040 records from the original anonymised CAN assignment file. Every row represents one village in the supplied data. The extract retains the 14 numerical measures and the census block field. It replaces `rajas_id` with a new row key and excludes village geometry. This is an extract of the assignment data. It has no independently verified measurement dates, case definitions, survey design, reporting coverage or documentation of anonymisation. Treat each value as supplied and avoid individual or population-level interpretation.

| CSV field | Input property | Type and interpretation |
|---|---|---|
| `row_id` | generated | Unique text key assigned after shuffling with seed 2024. Identifies this release’s rows only. |
| `block` | `block_code_census` | Census block code stored as text. Blank for 262 rows. |
| `cases` | `number_of_child_malnutrition_cases` | Recorded child malnutrition count per village, 0–13. Primary outcome. |
| `pm25` | `pm_2.5` | PM₂.₅ measure on the source scale. Primary exposure. |
| `density` | `population_density` | Population density measure. Cannot be used as the number of children at risk. |
| `rain` | `rain` | Rainfall measure. |
| `day_temperature` | `land_surface_temperature_during_day` | Raw daytime land surface temperature measure. |
| `night_temperature` | `land_surface_temperature_during_night` | Raw nighttime land surface temperature measure. |
| `uv` | `ultraviolet_index` | Ultraviolet index. |
| `facilities` | `rural_facilities` | Count of rural health facilities, common to a block. |
| `tb` | `number_of_tb_cases` | Recorded tuberculosis cases. |
| `heart_disease` | `number_of_heart_disease_cases` | Recorded heart disease cases. |
| `cancer` | `number_of_cancer_cases` | Recorded cancer cases. |
| `maternal_anemia` | `number_of_maternal_anemia_cases` | Recorded maternal anaemia cases. |
| `smokers` | `number_of_smoker_cases` | Smoking count in the source file. |
| `lung_problems` | `number_of_lung_problem_cases` | Recorded lung problem cases. |

Every numeric field is complete. Zeros enter the analysis as observed values. The seven fields from `pm25` through `facilities` are identical across villages within each coded block. Physical units and any scale factors are undocumented. The seven health counts are nonnegative integers, with no information on overlapping conditions. Avoid summing them into a count of people.

## Block release

[blocks.csv](data/blocks.csv) gives 244 coded block rows plus one audit row for villages missing a code. The blank row does not identify a place. The key and seven repeated measures use the definitions above. For each integer k from 0 through 13, `n_k` counts villages with exactly k reported child malnutrition cases. The notebook rebuilds all 14 counts and checks every non-geometric field against this file before fitting any model.

- `villages` is the sum of the 14 frequencies.
- `mean_cases` equals the sum of k × `n_k` divided by `villages`.
- `lon` and `lat` are approximate longitude and latitude in degrees (CRS84). The extractor averages the centres of the village polygon bounding boxes within each block and rounds to two decimals. These values provide approximate locations for the nearest-neighbour diagnostic. Ignore the coordinates on the blank row.

## Analysis results

[estimates.csv](results/estimates.csv) reports the model specification, difference per ten PM₂.₅ units, lower and upper 95% HC3 confidence limits and R². In the interaction model the slope is conditional on mean daytime temperature.

[spatial.csv](results/spatial.csv) reports the variable, nearest-neighbour count, global Moran’s I and two-sided permutation probability.

[geographic_errors.csv](geographic_errors.csv) gives one mean absolute error per model in each held-out band, measured in mean cases per village. Bands 1–5 run west to east for `lon` and south to north for `lat`. Each orientation uses the same 244 blocks.
