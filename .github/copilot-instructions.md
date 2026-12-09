# Copilot review instructions

## Project purpose

This repository documents and reproduces an academic case study of Simplified SLP for a marble
shop in Poté, Minas Gerais. It includes transcribed article data, verification scripts, figures,
documentation and a portfolio video.

## Evidence rules

- Confirm all figures, metrics and implementation claims against `data/`, `docs/case-study.md`
  or the published article.
- Do not invent results, percentages, certifications, legal compliance or post-study measurements.
- Describe Layout C as proposed unless verified implementation evidence is added.
- Preserve exact company names and terminology from the authorized case-study source. Do not invent
  or replace an organization name.
- Preserve the distinction between transcribed values, approximate schematics and observed judgments.

## Data and privacy

- Review `DATA-GOVERNANCE.md` before data changes.
- Do not add credentials, API keys or identifiable personal records.
- Do not claim LGPD compliance without documented, qualified legal review.
- Images, recordings and voice files may contain personal data and require purpose and protection
  review.

## Rights

- Review `MEDIA-RIGHTS.md` before adding or changing images, videos or audio.
- Project-created media requires prior express written authorization for reuse or derivative use.
- Third-party assets retain their own licenses.
- Code changes remain governed by `LICENSE`; documentation and eligible media remain governed by
  `LICENSE-docs.md`.

## Copywriting

- Use clear, specific American English as the primary language.
- Preserve meaning in Portuguese when bilingual text is changed.
- Avoid unsupported superlatives and SEO claims.
- Keep the README and interface language consistent with the verified evidence.

## Validation

Run `python scripts/verify_data.py` after data or calculation changes. Run
`python scripts/make_figures.py` after figure changes. Inspect video changes with
`python docs/media/video/source/build_video.py --stills`.
