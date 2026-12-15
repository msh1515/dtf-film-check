# Calculating tolerance use for DTF film checks

A small Python tool for reviewing paired averages and maxima in a G7 film check. It measures how much of each supplied limit the reported value uses. It does not calculate the underlying weighted deviations from raw patches or confer qualification.

## Example from G7-calibrated DTF transfers

Transfer305 measured lightness and neutral balance on one production run of direct-to-film (DTF) transfers on 2026-12-14. All six reported values were at or below half their respective production limits.

| Weighted deviation | Average | Average limit | Maximum | Maximum limit |
| --- | ---: | ---: | ---: | ---: |
| K wΔL* | 0.69 | 1.50 | 1.30 | 3.00 |
| CMY wΔL* | 0.67 | 1.50 | 1.50 | 3.00 |
| CMY wΔCh | 0.53 | 1.50 | 1.33 | 3.00 |

K wΔL* tracks weighted lightness error for black alone. CMY wΔL* tracks weighted lightness error for the combination of cyan, magenta and yellow. CMY wΔCh tracks the weighted departure from neutral for that same combination. Lower values indicate smaller deviations. The largest share of a limit was the CMY lightness maximum, 1.50 divided by 3.00, exactly 50%. This is a fraction of a tolerance. It does not express percent accuracy.

## Reproduce the example

Use Python 3.9 or later. From this directory, run the following commands. No packages, accounts or network connection are required.

~~~sh
python3 -B -m unittest -v
python3 -B check.py measurements.csv > results.csv
~~~

Use a separate input file for another run. Use the sample header in UTF-8 and supply the exact metric labels K wΔL*, CMY wΔL* and CMY wΔCh once each, one ISO date, nonnegative decimal values and positive production limits. Provide the right limits for the verification. A single date is a format check. Confirm that all rows come from the same evaluation before using the tool.

The output has one row per measure and statistic. Limit used (%) = 100 × value / limit. Margin (%) = 100 × (limit − value) / limit. The tool reports negative margins for values over the limit. It compares exact decimal input before rounding the percentages to two places. An average equal to its limit uses 100%. A maximum at half its own limit uses 50%. Open [the static example](docs/index.html) locally to view the six bars.

## Interpretation and source

The unit of observation is one film verification. Each row summarizes the same run. Measurements on a pressed garment, individual logo colors and variation between production dates require separate tests. Preserve the source method when comparing records. This example uses one evaluation with one pair of limits and contains no readings from different software views. No patch values, device settings, customer files or vendor report images are included.

**Measurement source** · [Transfer305, scope and results in English](https://transfer305.com/pages/dtf-color-matching#dtf-film-2026-12-14) · [Resultados en español](https://transfer305.com/es/pages/dtf-color-matching#dtf-film-2026-12-14).

**Provenance** · Michael Solier performed the verification. Transfer305 is the online store for DTF Chroma Zone. The [printing industry directory](https://directory.printing.org/company/chroma-zone/) identifies the operator and business. The company supplied these measurements. The directory does not validate the results.

Calibrated under Certified G7+ Expert #528257 oversight
