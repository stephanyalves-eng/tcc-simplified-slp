# Portfolio video: script and evidence

**Video:** `tcc-simplified-slp-portfolio.mp4` (1920x1080, 30 fps, H.264 + AAC, about 70 s).
Subtitles: `tcc-simplified-slp-portfolio.en.srt` and `.en.vtt` (also burned in).
Approach: academic case study for international recruiters and hiring managers. Real industrial
setting, published study; the on-screen label reads "REAL CASE · PUBLISHED STUDY".

Narration: ElevenLabs voice "Stephany's clone" (`eleven_multilingual_v2`, stability 0.55,
similarity 0.7, style 0, speaker boost off, speed 1.12), one continuous take per scene. Sources and
render instructions: [`source/README.md`](source/README.md).

## Script

| # | Scene | Narration (as spoken) | On screen |
|---|---|---|---|
| 01 | Problem | A small marble shop in Poté, Brazil, had no defined layout. | Typeset title card of the article (title, authors, advisors, DOI, CC BY 4.0) |
| 02 | Problem | Six people, two hundred five square meters, slabs stored outdoors, tools mixed up at crowded benches. | The shop as published: 6 people (5 production, 1 office), 205 m² (96 m² production), site observations |
| 03 | Method | Our undergraduate thesis applied Simplified Systematic Layout Planning to production records from July to December twenty twenty-one. | Six steps of Simplified SLP, highlighted in turn (fig00) |
| 04 | Relationships | A From-To chart counted items moved between steps; percentiles turned those flows into closeness ratings. | From-To chart (fig02), then percentile ratings (fig03) |
| 05 | Relationships | Sizing, marble saw and bench saw carried the heaviest flow, two hundred eighty-three items per move. | 283 rows highlighted in fig03 |
| 06 | Relationships | The office and break room had to stay clear of dust and noise. | Relationship chart, office and break room rows highlighted (fig04) |
| 07 | Alternatives | We drew three block layouts, scored them on five weighted factors, and measured four travel legs. | Layouts A, B and C (fig06) |
| 08 | Findings | Layout C scored one hundred thirty-nine points, against one sixteen for B and one oh six for A. | Quadro 7 totals highlighted (fig07) |
| 09 | Findings | Its measured route was also the shortest, twenty-five point four seven meters. | Table 6 distances, Layout C highlighted (fig07) |
| 10 | Findings | The study proposed Layout C; it reports no implementation. | Layout C with its process flow (fig08); "Proposed, not implemented in the study" |
| 11 | Close | Published in Revista FT in twenty twenty-three, the method later grew into FlowForge SLP. | Monogram, project name, Signal & Structure, citation with DOI, repository links |

About 155 words.

## Evidence

Every figure is checked by `check_narration` in `source/build_video.py` against the transcribed
tables in `data/` before rendering (14 checks); the build stops if one fails.

| Claim (spoken or on screen) | Value | Source in the article | Data file |
|---|---|---|---|
| Marble shop in Poté, Minas Gerais; no defined layout | as stated | Sections 4.2 and 4.3 | `docs/case-study.md` |
| Six people: 5 in production, 1 in the office | 6 | Section 4.3 | `study_facts.csv` |
| Total area; production area | 205 m²; 96 m² | Section 4.3 | `study_facts.csv` |
| Slabs stored outdoors; tools mixed up at small, close posts; too much machinery | as stated | Section 4.2 | `docs/case-study.md` |
| Site visits from January 2022 | 27 Jan 2022 | Section 4.2 | `study_facts.csv` |
| Production records | 6 Jul to 22 Dec 2021 | Section 5.1 | `study_facts.csv` |
| Simplified SLP, six steps; suits areas of this size | 6 steps; 205 m² | Sections 3.17 and 4.2 | `docs/methodology.md` |
| Six products in the From-To chart | 6 | Table 1 | `product_routings.csv` |
| Percentile cut-offs | 136.0, 138.2, 189.4, 281.2 | Section 5.1 | `percentile_thresholds.csv` (recomputed from Table 2) |
| Heaviest flow, sizing to marble saw and marble saw to bench saw, rated A | 283 each | Tables 2 and 3 | `from_to_chart.csv`, `relationship_production.csv` |
| Office and break room X against dusty steps, reason 6 (noise and dirt) | 8 X pairs, all reason 6 | Figure 20, Quadro 6 | `relationship_chart.csv` |
| Three block layouts | A, B, C | Section 5.4, Figures 24 to 26 | `layout_positions.csv` |
| Five weighted factors, weights 5 to 10; values A 4, E 3, I 2, O 1 | 5 | Quadros 7 and 8 | `evaluation_factors.csv`, `rating_values.csv` |
| Four travel legs, measured in AutoCAD | 4 | Table 6 | `travel_distances.csv` |
| Scores C, B, A | 139, 116, 106 | Quadro 7 | `evaluation_factors.csv` |
| Distance C (shortest); A; B | 25.47 m; 26.23 m; 39.34 m | Table 6 | `travel_distances.csv` |
| Proposed, no implementation reported | as stated | Section 6 | `study_facts.csv` |
| Revista FT 27(119), 2023; DOI 10.5281/zenodo.7682790; CC BY 4.0 | as listed | Article page; Zenodo record | `CITATION.cff` |
| Later grew into FlowForge SLP | portfolio fact | github.com/stephanyalves-eng/flowforge-slp | `docs/methodology.md` |

## Wording choices

- "Proposed" and "reports no implementation": the article presents Layout C as a proposal and
  gives no measurements after a change. The video claims no savings.
- "No defined layout" follows the article's own description of the shop (Section 4.2).
- The company is not named, as in the article.
- The layout schematics are traced from the article's figures and labeled "not to scale".
