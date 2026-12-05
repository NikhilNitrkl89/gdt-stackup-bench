# Hard GD&T Suite Results (v2)

Passes: **1**. Checklist given to all methodologies: **no**. Exact match = WC min and max both within ±0.005 mm. Accuracy pools all passes; runs with no usable answer count as wrong; API-side errors are excluded and counted separately. Consistent = problems solved in every pass. Latency is the median successful attempt.

| Provider | Model | Methodology | Exact (all passes) | 95% CI | Per pass | Consistent | Verdict | No answer | API errors | Median latency |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| gemini | `gemini-4-neon` | `direct_raster` | **5/5 (100%)** | 57–100% | 5/5 | 5/5 | 5/5 | 0 | 0 | 234.4s |
| gemini | `gemini-4-neon` | `agentic_raster` | **5/5 (100%)** | 57–100% | 5/5 | 5/5 | 5/5 | 0 | 0 | 496.7s |
| gemini | `gemini-4-hydrogen` | `direct_raster` | **5/5 (100%)** | 57–100% | 5/5 | 5/5 | 5/5 | 0 | 0 | 91.6s |
| gemini | `gemini-4-hydrogen` | `agentic_raster` | **5/5 (100%)** | 57–100% | 5/5 | 5/5 | 5/5 | 0 | 0 | 163.9s |

## Passes solved per problem

| Problem | Model | direct_vector | direct_raster | agentic_raster |
| :--- | :--- | :---: | :---: | :---: |
| GDT-HARD-001 | `gemini-4-neon` | 1/1 | 1/1 |
| GDT-HARD-001 | `gemini-4-hydrogen` | 1/1 | 1/1 |
| GDT-HARD-002 | `gemini-4-neon` | 1/1 | 1/1 |
| GDT-HARD-002 | `gemini-4-hydrogen` | 1/1 | 1/1 |
| GDT-HARD-003 | `gemini-4-neon` | 1/1 | 1/1 |
| GDT-HARD-003 | `gemini-4-hydrogen` | 1/1 | 1/1 |
| GDT-HARD-004 | `gemini-4-neon` | 1/1 | 1/1 |
| GDT-HARD-004 | `gemini-4-hydrogen` | 1/1 | 1/1 |
| GDT-HARD-005 | `gemini-4-neon` | 1/1 | 1/1 |
| GDT-HARD-005 | `gemini-4-hydrogen` | 1/1 | 1/1 |
