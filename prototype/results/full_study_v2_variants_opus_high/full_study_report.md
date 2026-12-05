# Full Cross-Provider GD&T Benchmark Report (v2)

Drawing given as: **image (raster PNG; NIST as PDF)**.

Passes: **1**. Checklist given to both modes: **no**. Accuracy pools all passes; runs where the model gave no usable answer (unparseable output or no response within the time limit) count as wrong; API-side errors are excluded and counted separately. Consistent = problems solved in every pass. Latency is the median successful attempt.

## 1. Accuracy by model and mode

| Model | Mode | Accuracy (all passes) | 95% CI | Per pass | Consistent | Synthetic | NIST | No answer | API errors | Median latency |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `claude-opus-5-5` | `direct` | **10/20 (50%)** | 30–70% | 10/20 | 10/20 | 10/20 (50%) | 0/0 | 0 | 0 | 29.8s |

## 2. Accuracy by category, all passes (direct → agentic)

| Category | `claude-opus-5-5` (Dir→Ag) |
| :--- | :---: |
| Cat 1: 1D Linear Coordinate | 0/0 → **0/0** |
| Cat 2: Form & Orientation | 10/20 → **0/0** |
| Cat 3: Position & Profile (RFS) | 0/0 → **0/0** |
| Cat 4: Modifiers (MMC + Float) | 0/0 → **0/0** |
| Cat 5: Multi-Part Coupled (5 Traps) | 0/0 → **0/0** |
| Cat 6: Adversarial / Invalid | 0/0 → **0/0** |
| NIST Real-World (MBE PMI) | 0/0 → **0/0** |

## 3. Passes solved per problem (direct / agentic)

| Problem | Category | `claude-opus-5-5` |
| :--- | :--- | :---: |
| V-CAT2-01 | Cat 2: Form & Orientation | 0/1 / 0/0 |
| V-CAT2-02 | Cat 2: Form & Orientation | 0/1 / 0/0 |
| V-CAT2-03 | Cat 2: Form & Orientation | 1/1 / 0/0 |
| V-CAT2-04 | Cat 2: Form & Orientation | 0/1 / 0/0 |
| V-CAT2-05 | Cat 2: Form & Orientation | 1/1 / 0/0 |
| V-CAT2-06 | Cat 2: Form & Orientation | 1/1 / 0/0 |
| V-CAT2-07 | Cat 2: Form & Orientation | 0/1 / 0/0 |
| V-CAT2-08 | Cat 2: Form & Orientation | 0/1 / 0/0 |
| V-CAT2-09 | Cat 2: Form & Orientation | 1/1 / 0/0 |
| V-CAT2-10 | Cat 2: Form & Orientation | 0/1 / 0/0 |
| V-CAT2-11 | Cat 2: Form & Orientation | 0/1 / 0/0 |
| V-CAT2-12 | Cat 2: Form & Orientation | 1/1 / 0/0 |
| V-CAT2-13 | Cat 2: Form & Orientation | 1/1 / 0/0 |
| V-CAT2-14 | Cat 2: Form & Orientation | 1/1 / 0/0 |
| V-CAT2-15 | Cat 2: Form & Orientation | 0/1 / 0/0 |
| V-CAT2-16 | Cat 2: Form & Orientation | 1/1 / 0/0 |
| V-CAT2-17 | Cat 2: Form & Orientation | 0/1 / 0/0 |
| V-CAT2-18 | Cat 2: Form & Orientation | 0/1 / 0/0 |
| V-CAT2-19 | Cat 2: Form & Orientation | 1/1 / 0/0 |
| V-CAT2-20 | Cat 2: Form & Orientation | 1/1 / 0/0 |
