# Methodology: Simplified SLP

Systematic Layout Planning (SLP) was proposed by Richard Muther in 1961. Its basic inputs are
**P**roduct, **Q**uantity, **R**oute, **S**upport services and **T**ime. Muther and Wheeler's
*Simplified Layout Planning* reduces SLP to six steps for small projects; the article cites it as
suitable for offices up to 300 m², production areas up to 500 m² and storage areas of 750 to
1,000 m² (Section 3.17). The marble shop, at 205 m², is within those limits (Section 4.2).

![Simplified SLP steps](figures/fig00_simplified_slp_steps.png)

## The six steps as applied

| Step | Muther and Wheeler | In this study | Article |
|---|---|---|---|
| 1 | Relate the activities | From-To chart of six products from production records; percentile cut-offs turn flows into A, E, I, O, U; relationship chart of 11 activities with reason codes | Tables 1 to 3, Figure 20, Quadros 4 to 6 |
| 2 | Establish space | Area per activity and utility needs rated with vowels | Tables 4 and 5 |
| 3 | Diagram activity links | Link diagram in three passes (A, E and I, then O and X) | Figures 21 to 23 |
| 4 | Draw layout alternatives | Three block layouts in AutoCAD, at least three as the method asks | Figures 24 to 26 |
| 5 | Evaluate | Weighted factor analysis and travel distance between activity centers | Quadros 7 and 8, Table 6 |
| 6 | Detail the selected layout | Layout C with the process flow | Figure 27 |

## From flows to closeness ratings

Muther's From-To chart counts how much material moves between each pair of activities. The study
used production records from 6 July to 22 December 2021 for six products and summed, for each move,
the items that passed it (for example, 36 countertops and 37 sinks both passed sizing; the totals
add up to 283 for the first move).

To turn counts into vowels without fixing thresholds by hand, the authors used percentiles of the
non-zero flows (k = 0.2, 0.4, 0.6, 0.8 with Excel's PERCENTIL, which interpolates linearly):

| Range | Rating |
|---|---|
| ≥ P0.8 (281.20) | A, absolutely necessary |
| P0.6 (189.40) to P0.8 | E, especially important |
| P0.4 (138.20) to P0.6 | I, important |
| P0.2 (136.00) to P0.4 | O, ordinary closeness |
| below P0.2, or no flow | U, unimportant |

The percentile method is a statistical aid added by the authors; it is not part of SLP itself
(Section 3.18). Pairs that involve the office, break room and restrooms were rated by judgment and
given reason codes (Quadro 6).

For context, the article quotes Tompkins et al. (2013) on a balanced chart: more than 50% U pairs,
fewer than 5% A, fewer than 5% X.

## Evaluating the alternatives

Two methods, both from the article:

1. **Weighted factor analysis.** Five factors weighted 5 to 10 with the production manager; each
   layout gets a vowel per factor, worth A 4, E 3, I 2, O 1 (Quadro 8, after Muther and Wheeler,
   2012); the score is weight times value, summed.
2. **Travel distance.** Center-to-center distances measured on the AutoCAD drawings for four legs
   (office to sizing, marble saw to bench saw, bench saw to detailed cutting, polishing to storage).

## Reproducing the numbers here

```powershell
python scripts/verify_data.py     # recomputes percentiles, ratings, scores and distance totals
python scripts/make_figures.py    # redraws docs/figures from data/
```

Both need only Python 3.11+, numpy and Pillow (and the SA fonts for the figures).

## Later work: FlowForge SLP

[FlowForge SLP](https://github.com/stephanyalves-eng/flowforge-slp) is the computational extension
of this method: From-To and relationship charts generated from data, routed distances, CRAFT and
CP-SAT layout optimization, and discrete-event simulation of the alternatives, on synthetic plants.
