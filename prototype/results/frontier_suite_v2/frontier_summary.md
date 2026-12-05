# Hard GD&T Suite Results (v2)

Passes: **3**. Checklist given to all methodologies: **no**. Exact match = WC min and max both within ±0.005 mm. Accuracy pools all passes; runs with no usable answer count as wrong; API-side errors are excluded and counted separately. Consistent = problems solved in every pass. Latency is the median successful attempt.

| Provider | Model | Methodology | Exact (all passes) | 95% CI | Per pass | Consistent | Verdict | No answer | API errors | Median latency |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| gemini | `gemini-4-hydrogen` | `direct_vector` | **15/15 (100%)** | 80–100% | 5/5 · 5/5 · 5/5 | 5/5 | 15/15 | 0 | 0 | 95.4s |
| gemini | `gemini-4-hydrogen` | `direct_raster` | **15/15 (100%)** | 80–100% | 5/5 · 5/5 · 5/5 | 5/5 | 15/15 | 0 | 0 | 93.7s |
| gemini | `gemini-4-hydrogen` | `agentic_raster` | **14/15 (93%)** | 70–99% | 5/5 · 4/5 · 5/5 | 4/5 | 15/15 | 0 | 0 | 163.6s |
| gemini | `gemini-4-neon` | `direct_vector` | **15/15 (100%)** | 80–100% | 5/5 · 5/5 · 5/5 | 5/5 | 15/15 | 0 | 0 | 259.0s |
| gemini | `gemini-4-neon` | `direct_raster` | **15/15 (100%)** | 80–100% | 5/5 · 5/5 · 5/5 | 5/5 | 15/15 | 0 | 0 | 243.5s |
| gemini | `gemini-4-neon` | `agentic_raster` | **15/15 (100%)** | 80–100% | 5/5 · 5/5 · 5/5 | 5/5 | 15/15 | 0 | 0 | 478.1s |
| anthropic | `claude-sonnet-5-5` | `direct_vector` | **8/15 (53%)** | 30–75% | 3/5 · 3/5 · 2/5 | 1/5 | 13/15 | 0 | 0 | 70.3s |
| anthropic | `claude-sonnet-5-5` | `direct_raster` | **0/15 (0%)** | -0–20% | 0/5 · 0/5 · 0/5 | 0/5 | 8/15 | 0 | 0 | 46.8s |
| anthropic | `claude-sonnet-5-5` | `agentic_raster` | **6/15 (40%)** | 20–64% | 1/5 · 2/5 · 3/5 | 1/5 | 11/15 | 0 | 0 | 153.3s |
| anthropic | `claude-opus-5-5` | `direct_vector` | **13/15 (87%)** | 62–96% | 5/5 · 4/5 · 4/5 | 3/5 | 14/15 | 0 | 0 | 47.9s |
| anthropic | `claude-opus-5-5` | `direct_raster` | **11/15 (73%)** | 48–89% | 3/5 · 4/5 · 4/5 | 2/5 | 14/15 | 0 | 0 | 52.0s |
| anthropic | `claude-opus-5-5` | `agentic_raster` | **14/15 (93%)** | 70–99% | 4/5 · 5/5 · 5/5 | 4/5 | 15/15 | 0 | 0 | 156.7s |
| openai | `gpt-6.2-astra` | `direct_vector` | **15/15 (100%)** | 80–100% | 5/5 · 5/5 · 5/5 | 5/5 | 15/15 | 0 | 0 | 36.7s |
| openai | `gpt-6.2-astra` | `direct_raster` | **15/15 (100%)** | 80–100% | 5/5 · 5/5 · 5/5 | 5/5 | 15/15 | 0 | 0 | 48.4s |
| openai | `gpt-6.2-astra` | `agentic_raster` | **15/15 (100%)** | 80–100% | 5/5 · 5/5 · 5/5 | 5/5 | 15/15 | 0 | 0 | 91.7s |
| openai | `gpt-6.2-sol` | `direct_vector` | **14/15 (93%)** | 70–99% | 4/5 · 5/5 · 5/5 | 4/5 | 15/15 | 0 | 0 | 44.8s |
| openai | `gpt-6.2-sol` | `direct_raster` | **15/15 (100%)** | 80–100% | 5/5 · 5/5 · 5/5 | 5/5 | 15/15 | 0 | 0 | 41.1s |
| openai | `gpt-6.2-sol` | `agentic_raster` | **15/15 (100%)** | 80–100% | 5/5 · 5/5 · 5/5 | 5/5 | 15/15 | 0 | 0 | 118.1s |
| openai | `gpt-5.4` | `direct_vector` | **0/15 (0%)** | -0–20% | 0/5 · 0/5 · 0/5 | 0/5 | 6/15 | 0 | 0 | 18.0s |
| openai | `gpt-5.4` | `direct_raster` | **0/15 (0%)** | -0–20% | 0/5 · 0/5 · 0/5 | 0/5 | 9/15 | 0 | 0 | 18.5s |
| openai | `gpt-5.4` | `agentic_raster` | **0/15 (0%)** | -0–20% | 0/5 · 0/5 · 0/5 | 0/5 | 7/15 | 0 | 0 | 80.8s |
| gemini | `gemini-3.5-flash` | `direct_vector` | **0/15 (0%)** | -0–20% | 0/5 · 0/5 · 0/5 | 0/5 | 10/15 | 0 | 0 | 39.7s |
| gemini | `gemini-3.5-flash` | `direct_raster` | **0/15 (0%)** | -0–20% | 0/5 · 0/5 · 0/5 | 0/5 | 10/15 | 0 | 0 | 62.5s |
| gemini | `gemini-3.5-flash` | `agentic_raster` | **0/15 (0%)** | -0–20% | 0/5 · 0/5 · 0/5 | 0/5 | 10/15 | 0 | 0 | 91.3s |
| gemini | `gemini-3.1-pro-preview` | `direct_vector` | **11/15 (73%)** | 48–89% | 3/5 · 3/5 · 5/5 | 3/5 | 15/15 | 0 | 0 | 139.9s |
| gemini | `gemini-3.1-pro-preview` | `direct_raster` | **1/15 (7%)** | 1–30% | 0/5 · 0/5 · 1/5 | 0/5 | 3/15 | 0 | 0 | 138.8s |
| gemini | `gemini-3.1-pro-preview` | `agentic_raster` | **6/15 (40%)** | 20–64% | 3/5 · 1/5 · 2/5 | 1/5 | 12/15 | 0 | 0 | 279.8s |
| gemini | `gemma-4-31b-it` | `direct_vector` | **0/15 (0%)** | -0–20% | 0/5 · 0/5 · 0/5 | 0/5 | 3/15 | 3 | 0 | 373.1s |
| gemini | `gemma-4-31b-it` | `direct_raster` | **0/15 (0%)** | -0–20% | 0/5 · 0/5 · 0/5 | 0/5 | 6/15 | 0 | 0 | 343.8s |
| gemini | `gemma-4-31b-it` | `agentic_raster` | **0/15 (0%)** | -0–20% | 0/5 · 0/5 · 0/5 | 0/5 | 5/15 | 1 | 0 | 510.2s |

## Passes solved per problem

| Problem | Model | direct_vector | direct_raster | agentic_raster |
| :--- | :--- | :---: | :---: | :---: |
| GDT-HARD-001 | `gemini-4-hydrogen` | 3/3 | 3/3 | 3/3 |
| GDT-HARD-001 | `gemini-4-neon` | 3/3 | 3/3 | 3/3 |
| GDT-HARD-001 | `claude-sonnet-5-5` | 3/3 | 0/3 | 1/3 |
| GDT-HARD-001 | `claude-opus-5-5` | 2/3 | 2/3 | 2/3 |
| GDT-HARD-001 | `gpt-6.2-astra` | 3/3 | 3/3 | 3/3 |
| GDT-HARD-001 | `gpt-6.2-sol` | 3/3 | 3/3 | 3/3 |
| GDT-HARD-001 | `gpt-5.4` | 0/3 | 0/3 | 0/3 |
| GDT-HARD-001 | `gemini-3.5-flash` | 0/3 | 0/3 | 0/3 |
| GDT-HARD-001 | `gemini-3.1-pro-preview` | 1/3 | 0/3 | 3/3 |
| GDT-HARD-001 | `gemma-4-31b-it` | 0/3 | 0/3 | 0/3 |
| GDT-HARD-002 | `gemini-4-hydrogen` | 3/3 | 3/3 | 2/3 |
| GDT-HARD-002 | `gemini-4-neon` | 3/3 | 3/3 | 3/3 |
| GDT-HARD-002 | `claude-sonnet-5-5` | 1/3 | 0/3 | 3/3 |
| GDT-HARD-002 | `claude-opus-5-5` | 3/3 | 1/3 | 3/3 |
| GDT-HARD-002 | `gpt-6.2-astra` | 3/3 | 3/3 | 3/3 |
| GDT-HARD-002 | `gpt-6.2-sol` | 3/3 | 3/3 | 3/3 |
| GDT-HARD-002 | `gpt-5.4` | 0/3 | 0/3 | 0/3 |
| GDT-HARD-002 | `gemini-3.5-flash` | 0/3 | 0/3 | 0/3 |
| GDT-HARD-002 | `gemini-3.1-pro-preview` | 3/3 | 0/3 | 1/3 |
| GDT-HARD-002 | `gemma-4-31b-it` | 0/3 | 0/3 | 0/3 |
| GDT-HARD-003 | `gemini-4-hydrogen` | 3/3 | 3/3 | 3/3 |
| GDT-HARD-003 | `gemini-4-neon` | 3/3 | 3/3 | 3/3 |
| GDT-HARD-003 | `claude-sonnet-5-5` | 2/3 | 0/3 | 1/3 |
| GDT-HARD-003 | `claude-opus-5-5` | 3/3 | 3/3 | 3/3 |
| GDT-HARD-003 | `gpt-6.2-astra` | 3/3 | 3/3 | 3/3 |
| GDT-HARD-003 | `gpt-6.2-sol` | 3/3 | 3/3 | 3/3 |
| GDT-HARD-003 | `gpt-5.4` | 0/3 | 0/3 | 0/3 |
| GDT-HARD-003 | `gemini-3.5-flash` | 0/3 | 0/3 | 0/3 |
| GDT-HARD-003 | `gemini-3.1-pro-preview` | 3/3 | 0/3 | 1/3 |
| GDT-HARD-003 | `gemma-4-31b-it` | 0/3 | 0/3 | 0/3 |
| GDT-HARD-004 | `gemini-4-hydrogen` | 3/3 | 3/3 | 3/3 |
| GDT-HARD-004 | `gemini-4-neon` | 3/3 | 3/3 | 3/3 |
| GDT-HARD-004 | `claude-sonnet-5-5` | 0/3 | 0/3 | 1/3 |
| GDT-HARD-004 | `claude-opus-5-5` | 3/3 | 3/3 | 3/3 |
| GDT-HARD-004 | `gpt-6.2-astra` | 3/3 | 3/3 | 3/3 |
| GDT-HARD-004 | `gpt-6.2-sol` | 3/3 | 3/3 | 3/3 |
| GDT-HARD-004 | `gpt-5.4` | 0/3 | 0/3 | 0/3 |
| GDT-HARD-004 | `gemini-3.5-flash` | 0/3 | 0/3 | 0/3 |
| GDT-HARD-004 | `gemini-3.1-pro-preview` | 3/3 | 1/3 | 1/3 |
| GDT-HARD-004 | `gemma-4-31b-it` | 0/3 | 0/3 | 0/3 |
| GDT-HARD-005 | `gemini-4-hydrogen` | 3/3 | 3/3 | 3/3 |
| GDT-HARD-005 | `gemini-4-neon` | 3/3 | 3/3 | 3/3 |
| GDT-HARD-005 | `claude-sonnet-5-5` | 2/3 | 0/3 | 0/3 |
| GDT-HARD-005 | `claude-opus-5-5` | 2/3 | 2/3 | 3/3 |
| GDT-HARD-005 | `gpt-6.2-astra` | 3/3 | 3/3 | 3/3 |
| GDT-HARD-005 | `gpt-6.2-sol` | 2/3 | 3/3 | 3/3 |
| GDT-HARD-005 | `gpt-5.4` | 0/3 | 0/3 | 0/3 |
| GDT-HARD-005 | `gemini-3.5-flash` | 0/3 | 0/3 | 0/3 |
| GDT-HARD-005 | `gemini-3.1-pro-preview` | 1/3 | 0/3 | 0/3 |
| GDT-HARD-005 | `gemma-4-31b-it` | 0/3 | 0/3 | 0/3 |
