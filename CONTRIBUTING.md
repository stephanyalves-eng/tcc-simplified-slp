# Contributing

## Evidence and accuracy

- Do not invent companies, metrics, sources, certifications or implementation results.
- Preserve values and claims that can be confirmed in the published article or repository.
- Keep the source article and table or figure references for every transcribed value.
- Use “proposed” for Layout C unless implementation evidence is added.
- Preserve the name of an organization exactly as published or authorized in the complete case
  study.

## Validation

Before submitting changes, run:

```powershell
python scripts/verify_data.py
python scripts/make_figures.py
```

Video changes also require:

```powershell
python docs/media/video/source/build_video.py --stills
```

## Data and media

- Review `DATA-GOVERNANCE.md` before adding, moving or exposing data.
- Review `MEDIA-RIGHTS.md` before adding or changing images, video or audio.
- Do not commit `.env` files or API keys.
- Obtain and document express written media authorization before reuse or derivative generation.
- Obtain co-author authorization for derivative case-study materials.
