# Case study: a marble shop in Poté, Minas Gerais

This page summarizes the published study (Rodrigues and Moreira, 2023; full citation in the
[README](../README.md#citation)). Every number on this page comes from the article. Section,
table, quadro and figure numbers refer to the article as published on the journal's website. The
transcribed tables are in [`data/`](../data/README.md).

## Setting

The published source does not name the company. This repository does not replace that identification
with an invented name. In the complete or authorized case study, preserve the company name exactly
as provided and approved; do not anonymize or rename it later.

| Item | As published | Source |
|---|---|---|
| Company | A small marble shop (*marmoraria*) in Poté, Minas Gerais, Brazil. The article does not name it. | Section 4.3 |
| Business | Ornamental stone and finishing for civil construction, in operation for more than 5 years | Section 4.3 |
| Materials | Marble, granite and synthetic stone | Section 4.3 |
| Main products | Countertops, washbasins, sinks, niches, thresholds, tables, tombs (*jazigos*) and stairs | Section 4.3 |
| Customers | Households, religious temples, shops and builders in Poté, Teófilo Otoni and the region | Section 4.3 |
| People | 6 employees: 5 in production, 1 in the office | Section 4.3 |
| Area | 205 m² in total, of which 96 m² is production area | Section 4.3 |
| Equipment | One bench saw and three benches (finishing, gluing, polishing); hand-held marble saws | Section 4.4 |
| Production system | Pull: production starts only when the office issues a service order | Section 4.4 |

### The problem

During the site visits, which started on 27 January 2022, the authors recorded (Section 4.2):

- no defined layout for the shop floor;
- a crowded production area, with too much machinery and no proper place for it;
- hand tools often damaged or mixed up because work posts were small and close together, causing
  delays;
- stone slabs stored outdoors, exposed to rain and sun;
- noise and dirt reaching spaces that were not meant for them.

The abstract sums up the effects of the existing layout as delays in the process, a disorganized
production space and a high exposure of workers to waste.

### The process

The production steps, as published in Section 4.4 (the article's numbering skips step 5):

1. Size the cut area with wax crayon and tape measure.
2. First cut with a hand-held marble saw.
3. Carry the piece to the bench saw.
4. Cut on the bench saw, then check whether detailed cuts are needed.
6. Detailed cutting of edge strips and mitered openings.
7. Glue edge strips and skirts; check whether holes are needed.
8. Drill holes for the bowls.
9. Glue the bowl.
10. Finishing.
11. Polishing, storage and delivery to the customer.

Table 1 gives the route of the six most-produced items through these steps
([`data/product_routings.csv`](../data/product_routings.csv)). All six start with sizing, the
marble saw and the bench saw. Sinks and washbasins return to gluing after finishing.

![Product routings](figures/fig01_product_routings.png)

## Analysis

The study applies the six steps of Simplified Systematic Layout Planning (Muther and Wheeler,
2012). [docs/methodology.md](methodology.md) explains each step and how this study applied it.

### Step 1: relationships

**From-To chart (Table 2).** Production records from 6 July to 22 December 2021 were summed for
each move between steps. The heaviest moves are sizing to marble saw and marble saw to bench saw
(283 items each), then polishing to storage (280) and gluing to finishing (200).

![From-To chart](figures/fig02_from_to_chart.png)

**Ratings from percentiles (Section 5.1, Table 3).** The non-zero flows were cut at the 20th,
40th, 60th and 80th percentiles with Excel's PERCENTIL function: 136.00, 138.20, 189.40 and 281.20.
Flows at or above P0.8 are rated A, from P0.6 E, from P0.4 I, from P0.2 O, and the rest U.
`scripts/verify_data.py` recomputes the four percentiles from Table 2 and confirms every rating in
Table 3.

![Percentile ratings](figures/fig03_percentile_ratings.png)

**Relationship chart (Figure 20).** The chart rates all 55 pairs of 11 activities: the eight
production steps plus office, break room and staff restroom. Reason codes come from Quadro 6
(2 material handling, 3 movement of people, 4 supervision or support, 6 noise and dirt). Besides
the production links, the chart rates sizing and office A (reason 4, supervision or support), a
link the text singles out. It marks the office and the break room X against the marble saw,
finishing and polishing, and the break room also against detailed cutting and the staff restroom
(reason 6, noise and dirt).

![Relationship chart](figures/fig04_relationship_chart.png)

### Step 2: space

Table 4 assigns an area to each activity: 7 m² for sizing, the marble saw and the bench saw;
5 m² for detailed cutting, gluing, finishing and polishing; 12 m² for storage; 20 m² for the
office; 6 m² for the break room; 3.5 m² and 2.8 m² for the staff and customer restrooms. Table 5
rates utility needs with the same vowels: water and drains A at the bench saw, special power A at
five production steps, natural light I at most work areas.

![Space requirements](figures/fig05_space_requirements.png)

### Step 3: activity links

Figures 21 to 23 build the link diagram in three passes: A links (four lines) first, then E (three
lines) and I (two lines), then O (one line) and X (zigzag). U pairs are left out.

### Step 4: alternatives

Three block layouts were drawn in AutoCAD (Section 5.4):

| Layout | What changes | Source |
|---|---|---|
| A | The bench saw moves next to the marble saw (A link); the staff restroom moves away from the break room (X link); workstations 4 to 7 are moved. | Figure 24 |
| B | The bench saw returns close to its original position; storage is relocated. | Figure 25 |
| C | Office and break room swap sides; sizing and the marble saw sit next to the bench saw; detailed cutting, gluing, finishing and polishing become separate stations, a cell-like arrangement. | Figure 26 |

![Layout alternatives](figures/fig06_layout_alternatives.png)

The schematics above are traced from the article's figures for orientation. They are not to
scale; the article's AutoCAD drawings are the reference.

### Step 5: evaluation

**Weighted factors (Quadro 7).** Five factors were weighted with the production manager. Each
layout received a vowel per factor, converted with Quadro 8 (A 4, E 3, I 2, O 1) and multiplied by
the weight.

| Factor | Weight | A | B | C |
|---|---:|---:|---:|---:|
| Speed of material flows | 10 | I, 20 | E, 30 | A, 40 |
| Ease of organization and cleaning | 9 | O, 9 | O, 9 | E, 27 |
| Risk reduction and comfort | 9 | A, 36 | A, 36 | A, 36 |
| Ease of supervision | 5 | A, 20 | A, 20 | E, 15 |
| Safe storage of finished goods | 7 | E, 21 | E, 21 | E, 21 |
| **Total** | | **106** | **116** | **139** |

**Travel distance (Table 6).** Distances were measured in AutoCAD between activity centers for four
legs.

| Leg | A (m) | B (m) | C (m) |
|---|---:|---:|---:|
| Office 9 to sizing 1 | 9.43 | 9.43 | 9.92 |
| Marble saw 2 to bench saw 3 | 6.64 | 12.92 | 5.67 |
| Bench saw 3 to detailed cutting 4 | 5.31 | 8.33 | 5.00 |
| Polishing 7 to storage 8 | 4.85 | 8.66 | 4.88 |
| **Total** | **26.23** | **39.34** | **25.47** |

Layout C has the highest score and the shortest total distance. Layout A is close to C on distance;
the authors judged B not viable because of its longer travel.

![Evaluation](figures/fig07_layout_evaluation.png)

### Step 6: detailed layout

Figure 27 details Layout C with the process flow drawn on the floor plan.

![Layout C flow](figures/fig08_layout_c_flow.png)

## Results

As published:

- **Selected layout:** C, with a total score of **139** points (A 106, B 116) and the shortest
  total travel of **25.47 m** over the four measured legs (A 26.23 m, B 39.34 m).
- **Status:** Layout C is a **proposal**. The article does not report that it was implemented and
  gives no measurements after a change.
- **Expected effects,** stated qualitatively by the authors: fewer production inconsistencies,
  faster process flows, easier organization of the shop, and less confusion of hand tools because
  work posts are spread out. The article gives no percentage or time savings for these effects.

## Limitations

The article has no limitations section. Reading it, these limits apply:

- One small shop, one study period (July to December 2021 production records).
- Factor weights and vowel scores are judgment calls, made with the production manager.
- Travel distances are measured on the drawings, between activity centers, for four legs only.
  They do not include the other moves of Table 2 or the frequency of each move.
- The proposed layout was not implemented within the study, so its effects are not measured.

## Notes on the source

Found while transcribing; recorded here, not corrected in `data/`:

- **Quadro 5 counts.** Quadro 5 prints the number of pairs per rating as A 3, E 2, I 1, O 6, U 39,
  X 4 (55 in total). The relationship chart in Figure 20 shows A 3, E 2, I 1, O 3, U 38, X 8. The
  chart cells are the ones transcribed in `data/relationship_chart.csv`; `scripts/verify_data.py`
  reports both.
- **Activity numbers.** Section 5.4 calls the office "11" in one sentence, while Figures 20 and 24
  to 27 number the office 9 and the staff restroom 11. The figures' numbering is used here. Table 4
  adds a customer restroom as activity 12.
- **Cross-references.** Some in-text references point to the wrong item, for example "figura 11"
  where Figure 24 is meant and "quadro 6" where Quadro 7 is meant.
- **Step numbering.** The process description in Section 4.4 has no step 5.
- **Place name.** The article writes both Poté and Potè; the town is Poté, Minas Gerais.
