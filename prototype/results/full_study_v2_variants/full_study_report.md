# Full Cross-Provider GD&T Benchmark Report (v2)

Drawing given as: **image (raster PNG; NIST as PDF)**.

Passes: **1**. Checklist given to both modes: **no**. Accuracy pools all passes; runs where the model gave no usable answer (unparseable output or no response within the time limit) count as wrong; API-side errors are excluded and counted separately. Consistent = problems solved in every pass. Latency is the median successful attempt.

## 1. Accuracy by model and mode

| Model | Mode | Accuracy (all passes) | 95% CI | Per pass | Consistent | Synthetic | NIST | No answer | API errors | Median latency |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `gemini-4-neon` | `direct` | **30/33 (91%)** | 76–97% | 30/33 | 30/33 | 30/33 (91%) | 0/0 | 0 | 57 | 191.7s |
| `gemini-4-neon` | `agentic` | **24/29 (83%)** | 65–92% | 24/29 | 24/29 | 24/29 (83%) | 0/0 | 0 | 61 | 478.3s |
| `gemini-3.1-pro-preview` | `direct` | **13/33 (39%)** | 25–56% | 13/33 | 13/33 | 13/33 (39%) | 0/0 | 0 | 57 | 125.0s |
| `gemini-3.1-pro-preview` | `agentic` | **12/29 (41%)** | 26–59% | 12/29 | 12/29 | 12/29 (41%) | 0/0 | 0 | 61 | 241.8s |

## 2. Accuracy by category, all passes (direct → agentic)

| Category | `gemini-4-neon` (Dir→Ag) | `gemini-3.1-pro-preview` (Dir→Ag) |
| :--- | :---: | :---: |
| Cat 1: 1D Linear Coordinate | 0/0 → **0/0** | 0/0 → **0/0** |
| Cat 2: Form & Orientation | 17/20 → **15/20** | 12/20 → **11/20** |
| Cat 3: Position & Profile (RFS) | 13/13 → **9/9** | 1/13 → **1/9** |
| Cat 4: Modifiers (MMC + Float) | 0/0 → **0/0** | 0/0 → **0/0** |
| Cat 5: Multi-Part Coupled (5 Traps) | 0/0 → **0/0** | 0/0 → **0/0** |
| Cat 6: Adversarial / Invalid | 0/0 → **0/0** | 0/0 → **0/0** |
| NIST Real-World (MBE PMI) | 0/0 → **0/0** | 0/0 → **0/0** |

## 3. Passes solved per problem (direct / agentic)

| Problem | Category | `gemini-4-neon` | `gemini-3.1-pro-preview` |
| :--- | :--- | :---: | :---: |
| V-CAT2-01 | Cat 2: Form & Orientation | 1/1 / 1/1 | 1/1 / 0/1 |
| V-CAT2-02 | Cat 2: Form & Orientation | 1/1 / 1/1 | 1/1 / 0/1 |
| V-CAT2-03 | Cat 2: Form & Orientation | 0/1 / 0/1 | 0/1 / 0/1 |
| V-CAT2-04 | Cat 2: Form & Orientation | 1/1 / 1/1 | 1/1 / 1/1 |
| V-CAT2-05 | Cat 2: Form & Orientation | 1/1 / 1/1 | 0/1 / 1/1 |
| V-CAT2-06 | Cat 2: Form & Orientation | 1/1 / 1/1 | 1/1 / 0/1 |
| V-CAT2-07 | Cat 2: Form & Orientation | 1/1 / 0/1 | 1/1 / 1/1 |
| V-CAT2-08 | Cat 2: Form & Orientation | 1/1 / 0/1 | 0/1 / 1/1 |
| V-CAT2-09 | Cat 2: Form & Orientation | 0/1 / 1/1 | 0/1 / 0/1 |
| V-CAT2-10 | Cat 2: Form & Orientation | 1/1 / 1/1 | 1/1 / 0/1 |
| V-CAT2-11 | Cat 2: Form & Orientation | 1/1 / 0/1 | 1/1 / 0/1 |
| V-CAT2-12 | Cat 2: Form & Orientation | 0/1 / 0/1 | 1/1 / 0/1 |
| V-CAT2-13 | Cat 2: Form & Orientation | 1/1 / 1/1 | 0/1 / 0/1 |
| V-CAT2-14 | Cat 2: Form & Orientation | 1/1 / 1/1 | 0/1 / 1/1 |
| V-CAT2-15 | Cat 2: Form & Orientation | 1/1 / 1/1 | 1/1 / 1/1 |
| V-CAT2-16 | Cat 2: Form & Orientation | 1/1 / 1/1 | 0/1 / 1/1 |
| V-CAT2-17 | Cat 2: Form & Orientation | 1/1 / 1/1 | 1/1 / 1/1 |
| V-CAT2-18 | Cat 2: Form & Orientation | 1/1 / 1/1 | 1/1 / 1/1 |
| V-CAT2-19 | Cat 2: Form & Orientation | 1/1 / 1/1 | 0/1 / 1/1 |
| V-CAT2-20 | Cat 2: Form & Orientation | 1/1 / 1/1 | 1/1 / 1/1 |
| V-CAT3-01 | Cat 3: Position & Profile (RFS) | 1/1 / 1/1 | 0/1 / 0/1 |
| V-CAT3-02 | Cat 3: Position & Profile (RFS) | 1/1 / 1/1 | 0/1 / 0/1 |
| V-CAT3-03 | Cat 3: Position & Profile (RFS) | 1/1 / 1/1 | 0/1 / 1/1 |
| V-CAT3-04 | Cat 3: Position & Profile (RFS) | 1/1 / 1/1 | 0/1 / 0/1 |
| V-CAT3-05 | Cat 3: Position & Profile (RFS) | 1/1 / 1/1 | 0/1 / 0/1 |
| V-CAT3-06 | Cat 3: Position & Profile (RFS) | 1/1 / 1/1 | 0/1 / 0/1 |
| V-CAT3-07 | Cat 3: Position & Profile (RFS) | 1/1 / 1/1 | 0/1 / 0/1 |
| V-CAT3-08 | Cat 3: Position & Profile (RFS) | 1/1 / 1/1 | 0/1 / 0/1 |
| V-CAT3-09 | Cat 3: Position & Profile (RFS) | 1/1 / 1/1 | 0/1 / 0/1 |
| V-CAT3-10 | Cat 3: Position & Profile (RFS) | 1/1 / 0/0 | 1/1 / 0/0 |
| V-CAT3-11 | Cat 3: Position & Profile (RFS) | 1/1 / 0/0 | 0/1 / 0/0 |
| V-CAT3-12 | Cat 3: Position & Profile (RFS) | 1/1 / 0/0 | 0/1 / 0/0 |
| V-CAT3-13 | Cat 3: Position & Profile (RFS) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT3-14 | Cat 3: Position & Profile (RFS) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT3-15 | Cat 3: Position & Profile (RFS) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT3-16 | Cat 3: Position & Profile (RFS) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT3-17 | Cat 3: Position & Profile (RFS) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT3-18 | Cat 3: Position & Profile (RFS) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT3-19 | Cat 3: Position & Profile (RFS) | 1/1 / 0/0 | 0/1 / 0/0 |
| V-CAT3-20 | Cat 3: Position & Profile (RFS) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT4-01 | Cat 4: Modifiers (MMC + Float) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT4-02 | Cat 4: Modifiers (MMC + Float) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT4-03 | Cat 4: Modifiers (MMC + Float) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT4-04 | Cat 4: Modifiers (MMC + Float) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT4-05 | Cat 4: Modifiers (MMC + Float) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT4-06 | Cat 4: Modifiers (MMC + Float) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT4-07 | Cat 4: Modifiers (MMC + Float) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT4-08 | Cat 4: Modifiers (MMC + Float) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT4-09 | Cat 4: Modifiers (MMC + Float) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT4-10 | Cat 4: Modifiers (MMC + Float) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT4-11 | Cat 4: Modifiers (MMC + Float) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT4-12 | Cat 4: Modifiers (MMC + Float) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT4-13 | Cat 4: Modifiers (MMC + Float) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT4-14 | Cat 4: Modifiers (MMC + Float) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT4-15 | Cat 4: Modifiers (MMC + Float) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT4-16 | Cat 4: Modifiers (MMC + Float) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT4-17 | Cat 4: Modifiers (MMC + Float) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT4-18 | Cat 4: Modifiers (MMC + Float) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT4-19 | Cat 4: Modifiers (MMC + Float) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT4-20 | Cat 4: Modifiers (MMC + Float) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT5-01 | Cat 5: Multi-Part Coupled (5 Traps) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT5-02 | Cat 5: Multi-Part Coupled (5 Traps) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT5-03 | Cat 5: Multi-Part Coupled (5 Traps) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT5-04 | Cat 5: Multi-Part Coupled (5 Traps) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT5-05 | Cat 5: Multi-Part Coupled (5 Traps) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT5-06 | Cat 5: Multi-Part Coupled (5 Traps) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT5-07 | Cat 5: Multi-Part Coupled (5 Traps) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT5-08 | Cat 5: Multi-Part Coupled (5 Traps) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT5-09 | Cat 5: Multi-Part Coupled (5 Traps) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT5-10 | Cat 5: Multi-Part Coupled (5 Traps) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT5-11 | Cat 5: Multi-Part Coupled (5 Traps) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT5-12 | Cat 5: Multi-Part Coupled (5 Traps) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT5-13 | Cat 5: Multi-Part Coupled (5 Traps) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT5-14 | Cat 5: Multi-Part Coupled (5 Traps) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT5-15 | Cat 5: Multi-Part Coupled (5 Traps) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT5-16 | Cat 5: Multi-Part Coupled (5 Traps) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT5-17 | Cat 5: Multi-Part Coupled (5 Traps) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT5-18 | Cat 5: Multi-Part Coupled (5 Traps) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT5-19 | Cat 5: Multi-Part Coupled (5 Traps) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT5-20 | Cat 5: Multi-Part Coupled (5 Traps) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT5-21 | Cat 5: Multi-Part Coupled (5 Traps) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT5-22 | Cat 5: Multi-Part Coupled (5 Traps) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT5-23 | Cat 5: Multi-Part Coupled (5 Traps) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT5-24 | Cat 5: Multi-Part Coupled (5 Traps) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT5-25 | Cat 5: Multi-Part Coupled (5 Traps) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT5-26 | Cat 5: Multi-Part Coupled (5 Traps) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT5-27 | Cat 5: Multi-Part Coupled (5 Traps) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT5-28 | Cat 5: Multi-Part Coupled (5 Traps) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT5-29 | Cat 5: Multi-Part Coupled (5 Traps) | 0/0 / 0/0 | 0/0 / 0/0 |
| V-CAT5-30 | Cat 5: Multi-Part Coupled (5 Traps) | 0/0 / 0/0 | 0/0 / 0/0 |
