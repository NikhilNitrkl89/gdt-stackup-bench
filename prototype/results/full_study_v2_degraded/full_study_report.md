# Full Cross-Provider GD&T Benchmark Report (v2)

Drawing given as: **image (raster PNG; NIST as PDF)**.

Passes: **3**. Checklist given to both modes: **no**. Accuracy pools all passes; runs where the model gave no usable answer (unparseable output or no response within the time limit) count as wrong; API-side errors are excluded and counted separately. Consistent = problems solved in every pass. Latency is the median successful attempt.

## 1. Accuracy by model and mode

| Model | Mode | Accuracy (all passes) | 95% CI | Per pass | Consistent | Synthetic | NIST | No answer | API errors | Median latency |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `gemini-4-neon` | `direct` | **71/72 (99%)** | 93–100% | 23/24 · 24/24 · 24/24 | 23/24 | 71/72 (99%) | 0/0 | 0 | 0 | 86.2s |
| `gemini-4-hydrogen` | `direct` | **68/72 (94%)** | 87–98% | 22/24 · 22/24 · 24/24 | 22/24 | 68/72 (94%) | 0/0 | 0 | 0 | 30.1s |

## 2. Accuracy by category, all passes (direct → agentic)

| Category | `gemini-4-neon` (Dir→Ag) | `gemini-4-hydrogen` (Dir→Ag) |
| :--- | :---: | :---: |
| Cat 1: 1D Linear Coordinate | 12/12 → **0/0** | 12/12 → **0/0** |
| Cat 2: Form & Orientation | 11/12 → **0/0** | 12/12 → **0/0** |
| Cat 3: Position & Profile (RFS) | 12/12 → **0/0** | 12/12 → **0/0** |
| Cat 4: Modifiers (MMC + Float) | 12/12 → **0/0** | 12/12 → **0/0** |
| Cat 5: Multi-Part Coupled (5 Traps) | 12/12 → **0/0** | 8/12 → **0/0** |
| Cat 6: Adversarial / Invalid | 12/12 → **0/0** | 12/12 → **0/0** |
| NIST Real-World (MBE PMI) | 0/0 → **0/0** | 0/0 → **0/0** |

## 3. Passes solved per problem (direct / agentic)

| Problem | Category | `gemini-4-neon` | `gemini-4-hydrogen` |
| :--- | :--- | :---: | :---: |
| CAT1-01--poor | Cat 1: 1D Linear Coordinate | 3/3 / 0/0 | 3/3 / 0/0 |
| CAT1-01--scan | Cat 1: 1D Linear Coordinate | 3/3 / 0/0 | 3/3 / 0/0 |
| CAT1-02--poor | Cat 1: 1D Linear Coordinate | 3/3 / 0/0 | 3/3 / 0/0 |
| CAT1-02--scan | Cat 1: 1D Linear Coordinate | 3/3 / 0/0 | 3/3 / 0/0 |
| CAT2-01--poor | Cat 2: Form & Orientation | 3/3 / 0/0 | 3/3 / 0/0 |
| CAT2-01--scan | Cat 2: Form & Orientation | 3/3 / 0/0 | 3/3 / 0/0 |
| CAT2-02--poor | Cat 2: Form & Orientation | 2/3 / 0/0 | 3/3 / 0/0 |
| CAT2-02--scan | Cat 2: Form & Orientation | 3/3 / 0/0 | 3/3 / 0/0 |
| CAT3-01--poor | Cat 3: Position & Profile (RFS) | 3/3 / 0/0 | 3/3 / 0/0 |
| CAT3-01--scan | Cat 3: Position & Profile (RFS) | 3/3 / 0/0 | 3/3 / 0/0 |
| CAT3-02--poor | Cat 3: Position & Profile (RFS) | 3/3 / 0/0 | 3/3 / 0/0 |
| CAT3-02--scan | Cat 3: Position & Profile (RFS) | 3/3 / 0/0 | 3/3 / 0/0 |
| CAT4-01--poor | Cat 4: Modifiers (MMC + Float) | 3/3 / 0/0 | 3/3 / 0/0 |
| CAT4-01--scan | Cat 4: Modifiers (MMC + Float) | 3/3 / 0/0 | 3/3 / 0/0 |
| CAT4-02--poor | Cat 4: Modifiers (MMC + Float) | 3/3 / 0/0 | 3/3 / 0/0 |
| CAT4-02--scan | Cat 4: Modifiers (MMC + Float) | 3/3 / 0/0 | 3/3 / 0/0 |
| CAT5-01--poor | Cat 5: Multi-Part Coupled (5 Traps) | 3/3 / 0/0 | 1/3 / 0/0 |
| CAT5-01--scan | Cat 5: Multi-Part Coupled (5 Traps) | 3/3 / 0/0 | 1/3 / 0/0 |
| CAT5-02--poor | Cat 5: Multi-Part Coupled (5 Traps) | 3/3 / 0/0 | 3/3 / 0/0 |
| CAT5-02--scan | Cat 5: Multi-Part Coupled (5 Traps) | 3/3 / 0/0 | 3/3 / 0/0 |
| CAT6-01--poor | Cat 6: Adversarial / Invalid | 3/3 / 0/0 | 3/3 / 0/0 |
| CAT6-01--scan | Cat 6: Adversarial / Invalid | 3/3 / 0/0 | 3/3 / 0/0 |
| CAT6-02--poor | Cat 6: Adversarial / Invalid | 3/3 / 0/0 | 3/3 / 0/0 |
| CAT6-02--scan | Cat 6: Adversarial / Invalid | 3/3 / 0/0 | 3/3 / 0/0 |
