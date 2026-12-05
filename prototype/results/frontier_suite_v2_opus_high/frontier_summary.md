# Hard GD&T Suite Results (v2)

Passes: **3**. Checklist given to all methodologies: **no**. Exact match = WC min and max both within ±0.005 mm. Accuracy pools all passes; runs with no usable answer count as wrong; API-side errors are excluded and counted separately. Consistent = problems solved in every pass. Latency is the median successful attempt.

| Provider | Model | Methodology | Exact (all passes) | 95% CI | Per pass | Consistent | Verdict | No answer | API errors | Median latency |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| anthropic | `claude-opus-5-5` | `direct_raster` | **14/15 (93%)** | 70–99% | 4/5 · 5/5 · 5/5 | 4/5 | 14/15 | 0 | 0 | 68.4s |

## Passes solved per problem

| Problem | Model | direct_vector | direct_raster | agentic_raster |
| :--- | :--- | :---: | :---: | :---: |
| GDT-HARD-001 | `claude-opus-5-5` | 2/3 |
| GDT-HARD-002 | `claude-opus-5-5` | 3/3 |
| GDT-HARD-003 | `claude-opus-5-5` | 3/3 |
| GDT-HARD-004 | `claude-opus-5-5` | 3/3 |
| GDT-HARD-005 | `claude-opus-5-5` | 3/3 |
