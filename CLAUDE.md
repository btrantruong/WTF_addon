## Project Overview

This project is a research project. 

Aims and scope are described in the .pdf files in `report`. 

This file is a master file to document progress made and timestamp. 

## Research Questions


## Key Decisions Made

## Dropped Analyses

Things you tried but abandoned (so AI doesn't suggest them again):

## Data Inventory (preliminary)

- **data/**: contains multiple CSV/JSON datasets and a small R check script.
	- `df.csv` — large combined dataset (too large to open fully here).
	- `df_engagement.csv` — event-level engagement logs (many columns: timestamps, session/person ids, engagement payloads).
	- `df_onesession.csv`, `df_ordering.csv`, `df_ordering.json`, `df_visibility.csv`, `data_flat.csv`, `sorted.csv`, `unsorted.csv`, `testdata.csv` — various derivations and samples.
	- `responses-*.csv` — participant responses export.
	- `sample.json` — example JSON sample.
	- `check_data.R` — R script for basic data checks.

## Project Files Read

- `README.md` — currently empty.
- `pyproject.toml` — minimal project metadata.
- `main.py` — present (not yet inspected in detail).

## Articles / Reports

- `report/articles` contains:
	- `prereg.pdf`
	- `LorenzSpreen_feed sorting effects.pdf`

These PDFs describe aims and scope; they should be processed with the project's `/split-pdf` skill to extract research questions and hypotheses.

## Preliminary Research Questions & Hypotheses (action needed)

- Research questions and hypotheses are not yet extracted from the PDFs. I will parse `prereg.pdf` and `LorenzSpreen_feed sorting effects.pdf` next and summarise key questions, expected effects, and hypotheses.

## Next Steps

1. Extract text from PDFs in `report/articles` (use `/split-pdf`).
2. Summarise research questions and hypotheses into this file under a dedicated `Research Questions` section.
3. Produce a detailed data inventory (variables, formats, sample sizes) for each `data/` file.
4. Draft the analysis plan mapping questions -> datasets -> methods.

_Last updated: 2026-05-20_