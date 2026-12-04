# Data and provenance

`raw/` holds the **UCI Online Retail** archive (22.6 MB) and the 12 monthly CSV files of **NHS England A&E 2024–25**. `processed/` holds the aggregated panels read by Julia. `metadata/` holds the URLs, SHA-256 checksums, licenses, filtering rules and source headers.

Sources: [UCI](https://archive.ics.uci.edu/dataset/352/online+retail), DOI [10.24432/C5BW33](https://doi.org/10.24432/C5BW33), Daqing Chen (2015), **CC BY 4.0**, and [NHS England](https://www.england.nhs.uk/statistics/statistical-work-areas/ae-waiting-times-and-activity/ae-attendances-and-emergency-admissions-2024-25/), **Open Government Licence**, [terms](https://www.england.nhs.uk/terms-and-conditions-2/).

Attribution: Contains NHS England information licensed under the Open Government Licence v3.0. The UCI data are attributed to Daqing Chen, and the aggregations and filters of this project are modifications.

The derived data contain no customer identifier. The source UCI archive is unchanged and keeps its original fields. The hospital data are aggregated by organization and month. Costs, capacities, delays, persistence and foils are benchmark assumptions, **not downloaded observations**.

Retail normalization uses the 13 complete weeks from 3 January to 3 April 2011, and product ranking uses the sales from January to March. Experiment windows start on 4 April at the earliest. For NHS, April is the calibration month and experiments start in May. Missing months are not imputed: only complete providers are kept.

An empty NHS HTML page from a first download attempt was discarded, and the data used come from the verified official CSV URLs. To reproduce the acquisition, keep the manifest and compare the checksums, because public sources may publish new revisions under the same URL.
