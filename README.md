# Simplified SLP: layout planning for a marble shop

Case study from my undergraduate thesis in production engineering, published in *Revista FT*
(2023). We applied **Simplified Systematic Layout Planning** (Muther and Wheeler) to a real
small marble shop in Poté, Minas Gerais, Brazil, and proposed a new layout for its 205 m²
building.

**Real case, published study.** Every number here comes from the article. The tables are
transcribed in [`data/`](data/README.md), and `scripts/verify_data.py` recomputes the derived
values (percentiles, ratings, scores, distance totals). The company is not named, as in the
article. Layout C was **proposed**; the article does not report its implementation.

## Video walkthrough

[![Video walkthrough: Simplified SLP](docs/media/video/tcc-simplified-slp-portfolio-thumbnail.png)](docs/media/video/tcc-simplified-slp-portfolio.mp4)

A 70-second narrated summary of the problem, method, layouts and results
([MP4](docs/media/video/tcc-simplified-slp-portfolio.mp4), English subtitles in
[SRT](docs/media/video/tcc-simplified-slp-portfolio.en.srt) and
[VTT](docs/media/video/tcc-simplified-slp-portfolio.en.vtt)). The script, with the source of every
figure, is in [docs/media/video](docs/media/video/tcc-simplified-slp-portfolio-script.md).

## The problem

A shop with 6 people (5 in production, 1 in the office) cuts countertops, sinks, washbasins, stairs
and thresholds from marble, granite and synthetic stone, made to order. It had no defined layout:
slabs were stored outdoors, machinery crowded the 96 m² production area, and hand tools were mixed
up between small, close work posts, which caused delays.

## Method

| Step | What we did | Output |
|---|---|---|
| 1 Relate | From-To chart of six products (Jul to Dec 2021 records); percentile cut-offs turn flows into A, E, I, O, U; relationship chart of 11 activities | Tables 1 to 3, Figure 20 |
| 2 Space | Area and utility needs per activity | Tables 4 and 5 |
| 3 Link | Activity link diagram | Figures 21 to 23 |
| 4 Alternatives | Three block layouts drawn in AutoCAD | Figures 24 to 26 |
| 5 Evaluate | Weighted factor scores and travel distance | Quadro 7, Table 6 |
| 6 Detail | Layout C with its process flow | Figure 27 |

Details: [docs/methodology.md](docs/methodology.md). Full case study:
[docs/case-study.md](docs/case-study.md).

![Layout alternatives](docs/figures/fig06_layout_alternatives.png)

## Results

| Layout | Weighted score (Quadro 7) | Travel, 4 legs (Table 6) |
|---|---:|---:|
| A | 106 | 26.23 m |
| B | 116 | 39.34 m |
| **C (proposed)** | **139** | **25.47 m** |

Layout C ranks first on both tests: it places sizing, the marble saw and the bench saw together
(the heaviest flow, 283 items on each move), separates detailed cutting, gluing, finishing and
polishing into a cell-like arrangement, and keeps the office and break room away from dust and
noise. The authors expect faster flows and an easier-to-organize shop; the article gives no
percentage savings and no post-implementation data.

![Evaluation](docs/figures/fig07_layout_evaluation.png)

**Limitations:** one small shop and one data period; factor weights and ratings set by judgment
with the production manager; distances measured on drawings for four legs only; no implementation
within the study. Notes on inconsistencies found in the source while transcribing are in
[docs/case-study.md](docs/case-study.md#notes-on-the-source).

## Repository

```
data/              tables transcribed from the article (CSV, with table numbers)
docs/case-study.md context, analysis and results, step by step
docs/methodology.md Simplified SLP and how the study applied it
docs/figures/      figures redrawn from data/ (SA Design System 2.0)
docs/media/video/  portfolio video, subtitles, script and render sources
scripts/           verify_data.py, make_figures.py, slpdata.py
```

```powershell
python scripts/verify_data.py
python scripts/make_figures.py
```

Requires Python 3.11+ with numpy and Pillow (plus imageio-ffmpeg for the video).

## Later work

[FlowForge SLP](https://github.com/stephanyalves-eng/flowforge-slp) is the computational extension
of this method: SLP charts generated from data, layout optimization (CRAFT, CP-SAT) and
discrete-event simulation of the alternatives, on synthetic plants.

## Citation

Rodrigues, A. T.; Moreira, S. A. (2023). O método SLP simplificado aplicado a proposição de
melhorias no arranjo físico de uma marmoraria localizada em Poté-MG. *Revista FT*, 27(119), 90.
ISSN 1678-0817. DOI: [10.5281/zenodo.7682790](https://doi.org/10.5281/zenodo.7682790).
[Article page](https://revistaft.com.br/o-metodo-slp-simplificado-aplicado-a-proposicao-de-melhorias-no-arranjo-fisico-de-uma-marmoraria-localizada-em-pote-mg/).

Authors: Alany Teixeira Rodrigues and Stephany Alves Moreira. Advisor: Prof. Me. Wevergton Lopes
Hermsdorff. Co-advisor: Prof. Me. Everton Costa Santos. Machine-readable citation:
[CITATION.cff](CITATION.cff).

## License

Code (`scripts/`, `build_video.py`): [MIT](LICENSE). Documentation, data, figures and video:
[CC BY 4.0](LICENSE-docs.md), adapted from the article, which is published under CC BY 4.0 on its
Zenodo record. The article's own figures and text are not reproduced here.
Project-created original media remains protected under [MEDIA-RIGHTS.md](MEDIA-RIGHTS.md); CC BY
does not grant permission to reproduce or reuse those original media files.

## Rights and data

The source code in `scripts/` is licensed under the MIT License. Documentation, transcribed data,
redrawn figures, subtitles and project-produced video materials are described in
[MEDIA-RIGHTS.md](MEDIA-RIGHTS.md) and [LICENSE-docs.md](LICENSE-docs.md).

The article's source work is used under CC BY 4.0. The monogram, cloned voice and all project
images, audio recordings and videos require prior express written authorization from Stephany Alves
Moreira for reproduction or use by third parties. Co-authors must also authorize the reproduction
or generation of derivative materials.

This project is a published academic case study, not a report of implemented results. Layout C is
proposed; the article does not report implementation or post-change measurements.

The repository preserves the company identification and study terminology used in the published
source. The article does not name the company, and no company name is invented here. Data and
documentation governance requirements are described in [DATA-GOVERNANCE.md](DATA-GOVERNANCE.md).

---

## Resumo em português

Estudo de caso do meu Trabalho de Conclusão de Curso em Engenharia de Produção, publicado na
*Revista FT* (2023), em coautoria com Alany Teixeira Rodrigues. Aplicamos o **SLP simplificado**
(Muther e Wheeler) a uma marmoraria real de Poté (MG), com 6 funcionários e 205 m², que não tinha
um arranjo físico definido. A partir dos registros de produção de julho a dezembro de 2021, foram
construídos o diagrama De/Para, as classificações por percentis, o diagrama de relações, as
necessidades de espaço e três arranjos alternativos. O **arranjo C** obteve a maior pontuação
(139, contra 116 do B e 106 do A) e o menor percurso (25,47 m). O arranjo C é uma **proposta**: o
artigo não relata sua implantação. Os dados deste repositório foram transcritos do artigo
publicado; nenhum valor foi estimado.
