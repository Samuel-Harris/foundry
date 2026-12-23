# data-visualisation

Munzner's *Visualization Analysis and Design* as a page-cited reference for choosing, coding, critiquing and designing visualisations.

## What it installs

| Primitive | Name | Purpose |
| --- | --- | --- |
| Skill | `data-visualisation` | Find and cite the book's guidance on data, tasks, idioms, colour, interaction and validation. |

## Install

```bash
apm install Samuel-Harris/foundry/packages/data-visualisation#^0.1.0 --target cursor,claude,copilot
```

## How the skill is organised

- `SKILL.md` says how to find a section and how to cite it.
- `references/lookup.md` maps every idiom, key concept and section to its file.
- `references/idiom-boxes.md` quotes the book's idiom boxes and system boxes.
- `references/chNN-<slug>/` holds the section files: cited summaries, quotations and figure captions, following the book's section numbers.
- `assets/figures/` holds 197 figures cropped from the book. The section files link to them with the book's captions.

## Where the content comes from

The content is derived from the book. Summaries and verbatim quotations carry PDF page citations such as `[p.68]` or `[pp.126-128]`. Material that is not from the book carries the `[NOT FROM BOOK]` marker.

## Copyright and licence

The skill's quotations, summaries and figures come from Tamara Munzner, *Visualization Analysis and Design*, A K Peters/CRC Press, 2014. The copyright in that material stays with its holders, and this package grants no licence to it. Keep the package in private repositories and do not redistribute it.

The build tools under `tools/` are released under the MIT licence.

## Rebuild and check the skill

The source PDF is not in the repository. Pass it to the extraction tools with `--pdf` or the `VIS_PDF` environment variable.

The tools under `tools/` extract the book model and figures, plan every file, build the lookup and check the result against the build rubric. They are a member of the repository's uv workspace: `tools/pyproject.toml` declares their Python dependencies, the root `uv.lock` pins them, and `uv run` runs each tool. `tools/CONVENTIONS.md` is the contract for layout, identifiers, frontmatter, citations, hints and figures, and each tool's docstring gives its usage. CI runs their unit tests from the repository root with `uv run --frozen --package data-visualisation-tools python -m unittest discover -s packages/data-visualisation/tools/tests`.

`references/lookup.md` is generated: edit `tools/build_lookup.py` or `tools/lookup_concepts.md` and rerun `uv run tools/build_lookup.py`. The section files and `idiom-boxes.md` are edited by hand.

The rest of `tools/`, including `CONVENTIONS.md` and `check.py`, and the reports in `provenance/` still describe the earlier, larger layout with a routing table, job nodes, chapter and section nodes and idiom cards. The skill no longer has those files, so `check.py` and `run_hints.py` are retired. Do not run `check.py`: it fails its structure gates and overwrites the reports below.

`tools/check.py` wrote the gate results to `provenance/reports/`. Read `self-check.md` for the per-gate status, and `links.md`, `orphans.md` and `provenance.md` for the evidence behind them. `provenance/fidelity-ledger.md` records the measured fidelity counts.

`tools/`, `provenance/`, `build/` and `scratch/` sit outside `.apm/`, so an install does not deploy them. `build/` and `scratch/` are gitignored.

## Targets

Deployed to `cursor`, `claude` and `copilot`.
