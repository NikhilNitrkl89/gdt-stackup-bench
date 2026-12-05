# Full Cross-Provider GD&T Benchmark Report (v2)

Drawing given as: **image (raster PNG; NIST as PDF)**.

Passes: **1**. Checklist given to both modes: **no**. Accuracy pools all passes; runs where the model gave no usable answer (unparseable output or no response within the time limit) count as wrong; API-side errors are excluded and counted separately. Consistent = problems solved in every pass. Latency is the median successful attempt.

## 1. Accuracy by model and mode

| Model | Mode | Accuracy (all passes) | 95% CI | Per pass | Consistent | Synthetic | NIST | No answer | API errors | Median latency |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `gemini-4-neon` | `direct` | **1/1 (100%)** | 21–100% | 1/1 | 1/1 | 1/1 (100%) | 0/0 | 0 | 0 | 26.4s |
| `gemini-4-neon` | `agentic` | **1/1 (100%)** | 21–100% | 1/1 | 1/1 | 1/1 (100%) | 0/0 | 0 | 0 | 68.4s |

## 2. Accuracy by category, all passes (direct → agentic)

| Category | `gemini-4-neon` (Dir→Ag) |
| :--- | :---: |
| Cat 1: 1D Linear Coordinate | 1/1 → **1/1** |
| Cat 2: Form & Orientation | 0/0 → **0/0** |
| Cat 3: Position & Profile (RFS) | 0/0 → **0/0** |
| Cat 4: Modifiers (MMC + Float) | 0/0 → **0/0** |
| Cat 5: Multi-Part Coupled (5 Traps) | 0/0 → **0/0** |
| Cat 6: Adversarial / Invalid | 0/0 → **0/0** |
| NIST Real-World (MBE PMI) | 0/0 → **0/0** |

## 3. Passes solved per problem (direct / agentic)

| Problem | Category | `gemini-4-neon` |
| :--- | :--- | :---: |
| CAT1-01 | Cat 1: 1D Linear Coordinate | 1/1 / 1/1 |
