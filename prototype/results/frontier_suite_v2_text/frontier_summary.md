# Hard GD&T Suite Results (v2)

Passes: **3**. Checklist given to all methodologies: **no**. Exact match = WC min and max both within ±0.005 mm. Accuracy pools all passes; runs with no usable answer count as wrong; API-side errors are excluded and counted separately. Consistent = problems solved in every pass. Latency is the median successful attempt.

| Provider | Model | Methodology | Exact (all passes) | 95% CI | Per pass | Consistent | Verdict | No answer | API errors | Median latency |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| gemini | `gemini-4-hydrogen` | `direct_text` | **15/15 (100%)** | 80–100% | 5/5 · 5/5 · 5/5 | 5/5 | 15/15 | 0 | 0 | 102.3s |
| gemini | `gemini-4-neon` | `direct_text` | **15/15 (100%)** | 80–100% | 5/5 · 5/5 · 5/5 | 5/5 | 15/15 | 0 | 0 | 255.3s |
| anthropic | `claude-sonnet-5-5` | `direct_text` | **10/15 (67%)** | 42–85% | 4/5 · 4/5 · 2/5 | 2/5 | 12/15 | 0 | 0 | 50.8s |
| anthropic | `claude-opus-5-5` | `direct_text` | **15/15 (100%)** | 80–100% | 5/5 · 5/5 · 5/5 | 5/5 | 15/15 | 0 | 0 | 47.2s |
| openai | `gpt-6.2-astra` | `direct_text` | **14/15 (93%)** | 70–99% | 5/5 · 5/5 · 4/5 | 4/5 | 15/15 | 0 | 0 | 52.0s |
| openai | `gpt-6.2-sol` | `direct_text` | **14/15 (93%)** | 70–99% | 5/5 · 5/5 · 4/5 | 4/5 | 15/15 | 0 | 0 | 38.5s |
| openai | `gpt-5.4` | `direct_text` | **0/15 (0%)** | -0–20% | 0/5 · 0/5 · 0/5 | 0/5 | 10/15 | 0 | 0 | 10.9s |
| gemini | `gemini-3.5-flash` | `direct_text` | **0/15 (0%)** | -0–20% | 0/5 · 0/5 · 0/5 | 0/5 | 11/15 | 0 | 0 | 51.5s |
| gemini | `gemini-3.1-pro-preview` | `direct_text` | **12/15 (80%)** | 55–93% | 4/5 · 4/5 · 4/5 | 4/5 | 15/15 | 0 | 0 | 114.4s |
| gemini | `gemma-4-31b-it` | `direct_text` | **0/15 (0%)** | -0–20% | 0/5 · 0/5 · 0/5 | 0/5 | 9/15 | 0 | 0 | 290.7s |

## Passes solved per problem

| Problem | Model | direct_vector | direct_raster | agentic_raster |
| :--- | :--- | :---: | :---: | :---: |
| GDT-HARD-001 | `gemini-4-hydrogen` | 3/3 |
| GDT-HARD-001 | `gemini-4-neon` | 3/3 |
| GDT-HARD-001 | `claude-sonnet-5-5` | 2/3 |
| GDT-HARD-001 | `claude-opus-5-5` | 3/3 |
| GDT-HARD-001 | `gpt-6.2-astra` | 3/3 |
| GDT-HARD-001 | `gpt-6.2-sol` | 2/3 |
| GDT-HARD-001 | `gpt-5.4` | 0/3 |
| GDT-HARD-001 | `gemini-3.5-flash` | 0/3 |
| GDT-HARD-001 | `gemini-3.1-pro-preview` | 3/3 |
| GDT-HARD-001 | `gemma-4-31b-it` | 0/3 |
| GDT-HARD-002 | `gemini-4-hydrogen` | 3/3 |
| GDT-HARD-002 | `gemini-4-neon` | 3/3 |
| GDT-HARD-002 | `claude-sonnet-5-5` | 3/3 |
| GDT-HARD-002 | `claude-opus-5-5` | 3/3 |
| GDT-HARD-002 | `gpt-6.2-astra` | 3/3 |
| GDT-HARD-002 | `gpt-6.2-sol` | 3/3 |
| GDT-HARD-002 | `gpt-5.4` | 0/3 |
| GDT-HARD-002 | `gemini-3.5-flash` | 0/3 |
| GDT-HARD-002 | `gemini-3.1-pro-preview` | 3/3 |
| GDT-HARD-002 | `gemma-4-31b-it` | 0/3 |
| GDT-HARD-003 | `gemini-4-hydrogen` | 3/3 |
| GDT-HARD-003 | `gemini-4-neon` | 3/3 |
| GDT-HARD-003 | `claude-sonnet-5-5` | 1/3 |
| GDT-HARD-003 | `claude-opus-5-5` | 3/3 |
| GDT-HARD-003 | `gpt-6.2-astra` | 3/3 |
| GDT-HARD-003 | `gpt-6.2-sol` | 3/3 |
| GDT-HARD-003 | `gpt-5.4` | 0/3 |
| GDT-HARD-003 | `gemini-3.5-flash` | 0/3 |
| GDT-HARD-003 | `gemini-3.1-pro-preview` | 3/3 |
| GDT-HARD-003 | `gemma-4-31b-it` | 0/3 |
| GDT-HARD-004 | `gemini-4-hydrogen` | 3/3 |
| GDT-HARD-004 | `gemini-4-neon` | 3/3 |
| GDT-HARD-004 | `claude-sonnet-5-5` | 3/3 |
| GDT-HARD-004 | `claude-opus-5-5` | 3/3 |
| GDT-HARD-004 | `gpt-6.2-astra` | 3/3 |
| GDT-HARD-004 | `gpt-6.2-sol` | 3/3 |
| GDT-HARD-004 | `gpt-5.4` | 0/3 |
| GDT-HARD-004 | `gemini-3.5-flash` | 0/3 |
| GDT-HARD-004 | `gemini-3.1-pro-preview` | 0/3 |
| GDT-HARD-004 | `gemma-4-31b-it` | 0/3 |
| GDT-HARD-005 | `gemini-4-hydrogen` | 3/3 |
| GDT-HARD-005 | `gemini-4-neon` | 3/3 |
| GDT-HARD-005 | `claude-sonnet-5-5` | 1/3 |
| GDT-HARD-005 | `claude-opus-5-5` | 3/3 |
| GDT-HARD-005 | `gpt-6.2-astra` | 2/3 |
| GDT-HARD-005 | `gpt-6.2-sol` | 3/3 |
| GDT-HARD-005 | `gpt-5.4` | 0/3 |
| GDT-HARD-005 | `gemini-3.5-flash` | 0/3 |
| GDT-HARD-005 | `gemini-3.1-pro-preview` | 3/3 |
| GDT-HARD-005 | `gemma-4-31b-it` | 0/3 |
