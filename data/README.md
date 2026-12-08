# Data transcribed from the article

All files are transcriptions of tables and figures in Rodrigues and Moreira (2023), Revista FT
27(119), DOI [10.5281/zenodo.7682790](https://doi.org/10.5281/zenodo.7682790), licensed CC BY 4.0.
The article's tables are published as images; values were read from them and checked with
`scripts/verify_data.py`. Portuguese labels are kept as published; English labels are added.
Section, table, quadro and figure numbers refer to the article. No value has been estimated or
corrected, except `layout_positions.csv` (see below).

| File | Contents | Source in the article |
|---|---|---|
| `study_facts.csv` | Company size, areas, dates, counts and the published result | Sections 3.17, 4.2 to 4.4, 5, 6 |
| `activities.csv` | 12 activities (ids as in Figures 20 and 24 to 27) with their areas in m² | Table 4 |
| `abbreviations.csv` | Abbreviations used in Tables 1 to 3 | Quadro 4 |
| `product_routings.csv` | Process route of the six most-produced items | Table 1 |
| `from_to_chart.csv` | Items moved between process steps, 6 Jul to 22 Dec 2021. `-` = not applicable in the published table | Table 2 |
| `percentile_thresholds.csv` | Published percentiles of the flows and the rating bands | Section 5.1 |
| `relationship_production.csv` | Closeness rating per From-To cell | Table 3 |
| `relationship_chart.csv` | All 55 pairs of the 11-activity relationship chart, rating and reason code (blank = none drawn) | Figure 20 |
| `reason_codes.csv` | Reason codes of the relationship chart | Quadro 6 |
| `closeness_classes_quadro5.csv` | Rating classes and the pair counts printed in Quadro 5 (they differ from Figure 20; see `docs/case-study.md`) | Quadro 5 |
| `physical_requirements.csv` | Utility needs per activity, rated with vowels; blank as published | Table 5 |
| `evaluation_factors.csv` | Factor weights, ratings and scores of Layouts A, B and C | Quadro 7 |
| `rating_values.csv` | Numeric value of each rating in the evaluation | Quadro 8 |
| `travel_distances.csv` | Distances between activity centers for four legs, per layout | Table 6 |
| `layout_positions.csv` | **Approximate** block positions, normalized to the building outline, traced from Figures 24 to 26 to draw the schematics. Not measurements. | Figures 24 to 26 |

Activity ids: 1 sizing, 2 marble saw, 3 bench saw, 4 detailed cutting, 5 gluing, 6 finishing,
7 polishing, 8 storage, 9 office, 10 break room, 11 staff restroom, 12 customer restroom.
