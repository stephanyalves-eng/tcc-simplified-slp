# Data Governance

## Confirmed scope

The repository contains:

- aggregate production counts and process routes;
- employee counts and facility areas;
- transcribed layout ratings and measured distances;
- article metadata and published academic results;
- scripts that verify and reproduce derived values.

The company name is not invented or omitted from a source that names it. The source article used
for this repository anonymizes the company, so this repository continues to use that published
terminology. When the complete case study contains an authorized company name, preserve it exactly
and consistently across the article, README and case-study documentation.

## Origin and purpose

The data comes from the published Rodrigues and Moreira (2023) article and is transcribed into CSV
format for verification and publication. Its purpose is to document the academic method, support
reproducible calculations and communicate the case study.

`data/README.md` identifies the source table or figure for each file. `scripts/verify_data.py`
checks the reproducible numerical derivations.

## Limitations

- The source article is the authority for reported values.
- Layout positions in `layout_positions.csv` are approximate visual traces, not measurements.
- Factor weights and ratings include the production manager's judgment.
- Travel distances cover only the four legs published in Table 6.
- No post-implementation results are available.
- The repository does not establish a lawful basis, consent status or retention period for personal
  data.

## Personal data and LGPD

Employee counts and facility descriptions may be aggregate information, but voice recordings,
images and videos can contain personal data. Any future inclusion or publication of identifiable
people requires confirmation of purpose, origin, authorization, legal basis, storage, access,
retention and removal procedures.

No statement in this repository should claim LGPD compliance unless a qualified review confirms
the applicable legal requirements.

## Protection and reproduction

- Do not add API keys, credentials or personal records to CSV or Markdown files.
- Keep ElevenLabs credentials in environment variables.
- Review external source and permission requirements before adding data or media.
- Preserve source references and transcription status.
- Record transcription corrections before changing published values.
