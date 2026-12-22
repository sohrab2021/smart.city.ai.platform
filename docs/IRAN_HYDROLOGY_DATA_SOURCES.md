# Iran hydrology data acquisition / راهنمای دریافت داده هیدرولوژی ایران

> Status: acquisition pathway documented; **no raw station or reservoir dataset has been downloaded into this repository**. Do not treat the sources below as already connected or as permission to use restricted data.

## 1. Preferred source order

| Priority | Source | Data | Access / limitation | Appropriate use |
|---|---|---|---|---|
| 1 | Iran Water Resources Management Company (IWRMC), [WRS statistics portal](http://wrs.wrm.ir/amar/login.asp) | Hydrometric station discharge/flow and water-resource statistics; related rainfall-station archives are referenced in the portal ecosystem | Login/registration or data-owner authorization may be required. Confirm current access, station coverage, units, quality flags and export permissions with the relevant Regional Water Company. | Primary source for measured inflow/discharge and Ministry of Energy station rainfall. |
| 2 | Iran Meteorological Organization (IRIMO), [official site](https://www.irimo.ir/) | Synoptic station rainfall and meteorological observations | Historical gauge datasets may require a formal research/data request; do not assume a public unauthenticated API. | Ground-observed rainfall and temperature, matched to the upstream catchment. |
| 3 | [DAHITI virtual stations in Iran](https://dahiti.dgfi.tum.de/en/virtual-stations/asia/iran/) and [API documentation](https://dahiti.dgfi.tum.de/en/api/doc/) | Satellite-altimetry water levels; selected targets also have discharge, surface-area or volume-variation products | Target-specific availability; API permissions/key may be required. Check the target metadata and uncertainty before use. | Independent cross-check/context for water level or river discharge, **not a substitute for reservoir inflow gauge records**. |
| 4 | NASA [GPM IMERG data directory](https://gpm.nasa.gov/data/directory) | Satellite precipitation estimates, 0.1° grid, 30-minute and daily/monthly products; record extends back to 1998 | NASA Earthdata / GES DISC access and product-specific processing may be needed. Satellite estimates have uncertainty and are not rain-gauge observations. | Catchment-wide precipitation fallback or comparison when ground data are unavailable. |
| 5 | Open-Meteo [historical archive](https://open-meteo.com/en/docs/historical-weather-api) | ERA5/ERA5-Land reanalysis | Gridded reanalysis, not a local gauge measurement. | Supporting meteorological features and gap/context analysis only; retain source labels. |


## 2A. Public Latyan watershed research dataset (not dam inflow)

[Mendeley Data — Latyan Watershed Data1](https://data.mendeley.com/datasets/m8mkgn3x6k/1), DOI [10.17632/m8mkgn3x6k.1](https://doi.org/10.17632/m8mkgn3x6k.1), version 1, published 2025-01-09, is listed under CC BY 4.0. Its description identifies two XLS files: `Hydrometric-C-Q-data-rodak.xls` and `ErisivityData.xls`. The dataset describes more than 2,000 Roudak station discharge and suspended-sediment records over 1967–2015, plus estimated rainfall/snowmelt erosivity indicators.

**Important limitation:** this is useful public hydrometric evidence for the Latyan/Jajrood watershed, but the dataset description does not establish that it contains the dam's measured inflow series or a time-aligned hourly rain-gauge/weather table. Roudak is a river gauge in the basin; verify its exact relation to the dam, date/time resolution, units, gaps and quality flags before modeling. Erosivity indicators are not interchangeable with rainfall depth (mm). Do not train the existing reservoir inflow model directly on these files without inspecting and validating the columns and target semantics.

The dataset is not copied into Git because raw research data should be downloaded and versioned separately with its original license, metadata and checksum. The public dataset page provides the files and license.

## 2. Iranian primary data: request checklist

For the target dam and each upstream station, request an authorized export containing:

- Reservoir/dam identifier, station identifier, station name, coordinates and elevation.
- Hourly or daily **measured inflow** (m³/s), and where available outflow, water level and storage.
- Rainfall (mm), temperature (°C), evaporation/ET and any available snow variables for stations in the contributing catchment.
- Observation timestamp, official timezone, sampling interval, units, quality-control code, missing-value code and revision/version.
- Gauge datum/reference, calibration or rating-curve metadata, and known station relocations.
- Catchment/sub-basin polygon or a documented list of upstream stations.
- Data-owner permission, usage restrictions and attribution requirements.

Ask the Regional Water Company / IWRMC for the data dictionary and a machine-readable CSV/Excel export. For IRIMO, request station-level historical observations and metadata through its official data-request channel. Do not scrape authenticated portals or store passwords/tokens in Git.

## 3. Satellite data caveats

- DAHITI provides satellite-derived water-level time series and, for selected targets, river-discharge and volume-related products. Coverage is sparse in time relative to hourly gauges. Satellite water level is not inflow.
- GPM IMERG is gridded satellite precipitation. Use the Final research product for retrospective evaluation when possible; record the exact product/version, retrieval date, units and grid-cell/catchment aggregation method.
- Open-Meteo archive values are reanalysis estimates. Do not label them as measured rainfall.
- Never combine measured, satellite-estimated and reanalysis values into one unlabeled column. Preserve `source`, `product`, `quality_flag`, `is_simulated` and units.

## 4. Dataset assembly contract

The current training script expects a quality-reviewed hourly CSV:

```csv
timestamp,inflow_m3s,precipitation_mm,temperature_c,et0_mm,runoff_mm,relative_humidity_pct
2025-01-01T00:00:00Z,12.5,0.0,4.2,0.1,0.0,62
```

- Convert timestamps to UTC only after confirming the original timezone and daylight-saving rules; retain the raw timestamp and timezone in a separate provenance file.
- Aggregate rainfall over the actual upstream catchment, not merely at the dam coordinate. Document the spatial method and contributing stations/grid cells.
- Align rainfall and inflow to a consistent interval. Do not shift timestamps to make a model score look better.
- Do not interpolate missing inflow or flood peaks. Exclude/flag invalid periods and preserve the original source files outside Git.
- The script's 30-day minimum is only a smoke-test threshold. A meaningful reservoir model should use multiple years and independent flood events, with a chronological holdout and event-based review.

## 5. What can be tested now

- Weather API integration and CSV ingestion contract can be tested in CI.
- The repository does not contain a real Iranian reservoir inflow dataset; therefore a real model fit and skill score cannot yet be reported.
- DAHITI target discovery can help identify satellite coverage, but no specific target should be assumed to represent the required reservoir or catchment without checking its coordinates and metadata.
- No operational connection to SCADA, gates, pumps or valves is permitted. Forecasts remain advisory only.

## 6. References

- IWRMC WRS archive: http://wrs.wrm.ir/amar/login.asp
- IWRMC: https://www.wrm.ir/
- IRIMO: https://www.irimo.ir/
- DAHITI Iran targets: https://dahiti.dgfi.tum.de/en/virtual-stations/asia/iran/
- DAHITI API: https://dahiti.dgfi.tum.de/en/api/doc/
- NASA GPM IMERG: https://gpm.nasa.gov/data/imerg
- NASA GPM data directory: https://gpm.nasa.gov/data/directory

### منابع پژوهشی برای مسیر دسترسی
- A peer-reviewed Karkheh-basin study reports annual flow data obtained from the IWRMC WRS archive and dam information from the national dam database.
- A national river-discharge study reports that its data are publicly accessible through the IWRMC data archive, while actual access may still require registration.
- A ground-validation study of GPM over Iran describes IRIMO rain-gauge observations as quality-controlled research data and notes that its historical dataset was obtained through a data request rather than an open online download.

These papers establish that the datasets exist and are used in research; they do not grant access rights or guarantee current portal availability.
