# GDT-StackUp-Bench

A benchmark of multimodal AI models on ASME Y14.5 worst-case tolerance stack-ups from engineering drawings, with independently verified answer keys, text transcripts, degraded images, and the raw response and token usage of every run.

Companion data and code for the paper *From unsolved to solved in one model generation: benchmarking multimodal AI on GD&T tolerance stack-ups* (target: *Advanced Engineering Informatics*).

## What is in the benchmark

| Set | Problems | Location |
| --- | --- | --- |
| Synthetic drawings, 6 categories (1D linear, form and orientation, position and profile, modifiers, multi-part, invalid drawings) | 12 | `prototype/full_suite/` |
| Hard suite: three-part assemblies, vector SVG and raster PNG | 5 | `prototype/hard_suite/` |
| NIST MBE PMI production-drawing tasks (ASME Y14.5M-1994) | 8 | `datasets/nist_mbe/nist_benchmark.json` + PDFs |
| Seeded problem variants of the synthetic designs | 130 | `prototype/variant_suite/` |
| Degraded images (office scan, poor copy) of the 12 synthetic drawings | 24 | `prototype/degraded_suite/` |

Every problem directory holds the drawing, `ground_truth.json` (answer key and contributor breakdown), `prompt.txt` and `transcript.txt` (the drawing as text).

## Results

`prototype/results/` holds one JSON log per scored run (4,271 runs, 10 models, December 2026): the model's full response, the score and, for later runs, the provider-reported token usage. Summary reports:

- `prototype/results/stats/stats_report.md`: problem-level accuracy, reliability, paired tests
- `prototype/results/cost/cost_report.md`: tokens, cost per run, cost per correct answer (`prices.json` holds prices and their date)
- `prototype/results/model_release_dates.json`: model release dates and sources

## Reproduce

Python 3.12, standard library plus `numpy` (analysis) and `Pillow` (degraded images). No API calls are needed to check the benchmark or recompute statistics:

```bash
python3 -I prototype/test_offline.py      # offline checks (no API calls)
python3 -I prototype/verify_answers.py    # re-derive every synthetic answer key by corner enumeration
python3 -I prototype/analyze_stats.py     # statistics from the logs
python3 -I prototype/analyze_cost.py      # cost analysis from the logs
```

Regenerate the benchmark (deterministic, seeded):

```bash
python3 -I prototype/generate_hard_suite.py
python3 -I prototype/generate_full_suite.py
python3 -I prototype/generate_variants.py
python3 -I prototype/rasterize_suite.py prototype/variant_suite   # needs Google Chrome
python3 -I prototype/degrade_drawings.py
```

Run models (uses your API credits; existing logs are reused as a cache). Set `GEMINI_API_KEY`, `ANTHROPIC_API_KEY` and/or `OPENAI_API_KEY` in your environment:

```bash
python3 -I prototype/run_full_study.py --passes 3 --dry-run
python3 -I prototype/run_suite_benchmark.py --passes 3 --dry-run
```

## NIST drawings

The NIST MBE PMI test-case drawings are published by the National Institute of Standards and Technology and are not subject to copyright in the United States; NIST asks for acknowledgement when they are used. The PMI definition packages used to choose the tasks are available from [NIST](https://www.nist.gov/ctl/smart-connected-systems-division/smart-connected-manufacturing-systems-group/mbe-pmi-0).

## License

Code: MIT (`LICENSE`). Drawings, answer keys, transcripts and results: CC BY 4.0 (`LICENSE-DATA.md`).

## Citation

See `CITATION.cff`.

- Archival Zenodo release (`v1.0.0`): https://doi.org/10.5281/zenodo.24912715
- Concept DOI (all versions): https://doi.org/10.5281/zenodo.24912714
