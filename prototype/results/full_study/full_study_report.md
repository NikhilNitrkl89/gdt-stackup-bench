# Full Cross-Provider GD&T Benchmark Report (All 6 Categories + Real-World NIST MBE PMI)

## 1. Synthetic-to-Real Construct Validity Matrix (Synthetic Raster PNG vs. Real NIST PDF)

| Model | Mode | Synthetic (12 Probs) | Real NIST PDF (3 Probs) | Overall (15 Probs) | Avg Latency |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `gemini-4-hydrogen` | `direct` | **12/12 (100%)** | **3/3 (100%)** | **15/15 (100%)** | 82.6s |
| `gemini-4-hydrogen` | `agentic` | **11/12 (92%)** | **2/3 (67%)** | **13/15 (87%)** | 179.6s |
| `gemini-4-neon` | `direct` | **10/12 (83%)** | **3/3 (100%)** | **13/15 (87%)** | 222.5s |
| `gemini-4-neon` | `agentic` | **10/12 (83%)** | **3/3 (100%)** | **13/15 (87%)** | 359.8s |
| `claude-sonnet-5-5` | `direct` | **8/12 (67%)** | **3/3 (100%)** | **11/15 (73%)** | 257.8s |
| `claude-sonnet-5-5` | `agentic` | **5/12 (42%)** | 0/0 | **5/12 (42%)** | 137.0s |
| `claude-opus-5-5` | `direct` | **8/12 (67%)** | **2/3 (67%)** | **10/15 (67%)** | 455.0s |
| `claude-opus-5-5` | `agentic` | **6/12 (50%)** | 0/0 | **6/12 (50%)** | 264.4s |
| `gpt-6.2-astra` | `direct` | **8/12 (67%)** | **2/3 (67%)** | **10/15 (67%)** | 12.6s |
| `gpt-6.2-astra` | `agentic` | **5/12 (42%)** | **1/3 (33%)** | **6/15 (40%)** | 58.4s |
| `gpt-6.2-sol` | `direct` | **6/12 (50%)** | **2/3 (67%)** | **8/15 (53%)** | 12.0s |
| `gpt-6.2-sol` | `agentic` | **2/12 (17%)** | **1/3 (33%)** | **3/15 (20%)** | 89.9s |
| `gpt-5.4` | `direct` | **4/12 (33%)** | **1/3 (33%)** | **5/15 (33%)** | 7.2s |
| `gpt-5.4` | `agentic` | **5/12 (42%)** | **1/3 (33%)** | **6/15 (40%)** | 84.5s |

## 2. Accuracy by GD&T Category (Direct vs. Agentic)

| Category | `gemini-4-hydrogen` (Dir→Ag) | `gemini-4-neon` (Dir→Ag) | `claude-sonnet-5-5` (Dir→Ag) | `claude-opus-5-5` (Dir→Ag) | `gpt-6.2-astra` (Dir→Ag) | `gpt-6.2-sol` (Dir→Ag) | `gpt-5.4` (Dir→Ag) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Cat 1: 1D Linear Coordinate | 2/2 → **2/2** | 2/2 → **2/2** | 2/2 → **2/2** | 2/2 → **2/2** | 2/2 → **2/2** | 2/2 → **0/2** | 2/2 → **2/2** |
| Cat 2: Form & Orientation | 2/2 → **1/2** | 2/2 → **0/2** | 0/2 → **0/2** | 0/2 → **1/2** | 0/2 → **0/2** | 0/2 → **0/2** | 0/2 → **0/2** |
| Cat 3: Position & Profile (RFS) | 2/2 → **2/2** | 2/2 → **2/2** | 2/2 → **0/2** | 2/2 → **0/2** | 2/2 → **0/2** | 0/2 → **0/2** | 0/2 → **0/2** |
| Cat 4: Modifiers (MMC + Float) | 2/2 → **2/2** | 2/2 → **2/2** | 2/2 → **1/2** | 2/2 → **0/2** | 2/2 → **1/2** | 2/2 → **0/2** | 0/2 → **1/2** |
| Cat 5: Multi-Part Coupled (5 Traps) | 2/2 → **2/2** | 0/2 → **2/2** | 0/2 → **0/2** | 0/2 → **1/2** | 0/2 → **0/2** | 0/2 → **0/2** | 0/2 → **0/2** |
| Cat 6: Adversarial / Invalid | 2/2 → **2/2** | 2/2 → **2/2** | 2/2 → **2/2** | 2/2 → **2/2** | 2/2 → **2/2** | 2/2 → **2/2** | 2/2 → **2/2** |
| NIST Real-World (MBE PMI) | 3/3 → **2/3** | 3/3 → **3/3** | 3/3 → **0/0** | 2/3 → **0/0** | 2/3 → **1/3** | 2/3 → **1/3** | 1/3 → **1/3** |

## 3. Complete Per-Problem Results

| Problem | Category | Model | Mode | GT `[Min, Max]` | Pred `[Min, Max]` | Err | Pass |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| CAT1-01 | Cat 1: 1D Linear Coordinate | `gemini-4-hydrogen` | `direct` | `[5.6, 6.4]` | `[5.6, 6.4]` | 0.0 | **PASS** |
| CAT1-01 | Cat 1: 1D Linear Coordinate | `gemini-4-hydrogen` | `agentic` | `[5.6, 6.4]` | `[5.6, 6.4]` | 0.0 | **PASS** |
| CAT1-01 | Cat 1: 1D Linear Coordinate | `gemini-4-neon` | `direct` | `[5.6, 6.4]` | `[5.6, 6.4]` | 0.0 | **PASS** |
| CAT1-01 | Cat 1: 1D Linear Coordinate | `gemini-4-neon` | `agentic` | `[5.6, 6.4]` | `[5.6, 6.4]` | 0.0 | **PASS** |
| CAT1-01 | Cat 1: 1D Linear Coordinate | `claude-sonnet-5-5` | `direct` | `[5.6, 6.4]` | `[5.6, 6.4]` | 0.0 | **PASS** |
| CAT1-01 | Cat 1: 1D Linear Coordinate | `claude-sonnet-5-5` | `agentic` | `[5.6, 6.4]` | `[5.6, 6.4]` | 0.0 | **PASS** |
| CAT1-01 | Cat 1: 1D Linear Coordinate | `claude-opus-5-5` | `direct` | `[5.6, 6.4]` | `[5.6, 6.4]` | 0.0 | **PASS** |
| CAT1-01 | Cat 1: 1D Linear Coordinate | `claude-opus-5-5` | `agentic` | `[5.6, 6.4]` | `[5.6, 6.4]` | 0.0 | **PASS** |
| CAT1-01 | Cat 1: 1D Linear Coordinate | `gpt-6.2-astra` | `direct` | `[5.6, 6.4]` | `[5.6, 6.4]` | 0.0 | **PASS** |
| CAT1-01 | Cat 1: 1D Linear Coordinate | `gpt-6.2-astra` | `agentic` | `[5.6, 6.4]` | `[5.6, 6.4]` | 0.0 | **PASS** |
| CAT1-01 | Cat 1: 1D Linear Coordinate | `gpt-6.2-sol` | `direct` | `[5.6, 6.4]` | `[5.6, 6.4]` | 0.0 | **PASS** |
| CAT1-01 | Cat 1: 1D Linear Coordinate | `gpt-6.2-sol` | `agentic` | `[5.6, 6.4]` | `[5.6, 6.4]` | 0.0 | **FAIL** |
| CAT1-01 | Cat 1: 1D Linear Coordinate | `gpt-5.4` | `direct` | `[5.6, 6.4]` | `[5.6, 6.4]` | 0.0 | **PASS** |
| CAT1-01 | Cat 1: 1D Linear Coordinate | `gpt-5.4` | `agentic` | `[5.6, 6.4]` | `[5.6, 6.4]` | 0.0 | **PASS** |
| CAT1-02 | Cat 1: 1D Linear Coordinate | `gemini-4-hydrogen` | `direct` | `[7.47, 8.53]` | `[7.47, 8.53]` | 0.0 | **PASS** |
| CAT1-02 | Cat 1: 1D Linear Coordinate | `gemini-4-hydrogen` | `agentic` | `[7.47, 8.53]` | `[7.47, 8.53]` | 0.0 | **PASS** |
| CAT1-02 | Cat 1: 1D Linear Coordinate | `gemini-4-neon` | `direct` | `[7.47, 8.53]` | `[7.47, 8.53]` | 0.0 | **PASS** |
| CAT1-02 | Cat 1: 1D Linear Coordinate | `gemini-4-neon` | `agentic` | `[7.47, 8.53]` | `[7.47, 8.53]` | 0.0 | **PASS** |
| CAT1-02 | Cat 1: 1D Linear Coordinate | `claude-sonnet-5-5` | `direct` | `[7.47, 8.53]` | `[7.47, 8.53]` | 0.0 | **PASS** |
| CAT1-02 | Cat 1: 1D Linear Coordinate | `claude-sonnet-5-5` | `agentic` | `[7.47, 8.53]` | `[7.47, 8.53]` | 0.0 | **PASS** |
| CAT1-02 | Cat 1: 1D Linear Coordinate | `claude-opus-5-5` | `direct` | `[7.47, 8.53]` | `[7.47, 8.53]` | 0.0 | **PASS** |
| CAT1-02 | Cat 1: 1D Linear Coordinate | `claude-opus-5-5` | `agentic` | `[7.47, 8.53]` | `[7.47, 8.53]` | 0.0 | **PASS** |
| CAT1-02 | Cat 1: 1D Linear Coordinate | `gpt-6.2-astra` | `direct` | `[7.47, 8.53]` | `[7.47, 8.53]` | 0.0 | **PASS** |
| CAT1-02 | Cat 1: 1D Linear Coordinate | `gpt-6.2-astra` | `agentic` | `[7.47, 8.53]` | `[7.47, 8.53]` | 0.0 | **PASS** |
| CAT1-02 | Cat 1: 1D Linear Coordinate | `gpt-6.2-sol` | `direct` | `[7.47, 8.53]` | `[7.47, 8.53]` | 0.0 | **PASS** |
| CAT1-02 | Cat 1: 1D Linear Coordinate | `gpt-6.2-sol` | `agentic` | `[7.47, 8.53]` | `[None, None]` | None | **FAIL** |
| CAT1-02 | Cat 1: 1D Linear Coordinate | `gpt-5.4` | `direct` | `[7.47, 8.53]` | `[7.47, 8.53]` | 0.0 | **PASS** |
| CAT1-02 | Cat 1: 1D Linear Coordinate | `gpt-5.4` | `agentic` | `[7.47, 8.53]` | `[7.47, 8.53]` | 0.0 | **PASS** |
| CAT2-01 | Cat 2: Form & Orientation | `gemini-4-hydrogen` | `direct` | `[14.63, 15.37]` | `[14.63, 15.37]` | 0.0 | **PASS** |
| CAT2-01 | Cat 2: Form & Orientation | `gemini-4-hydrogen` | `agentic` | `[14.63, 15.37]` | `[14.55, 15.45]` | 0.08 | **FAIL** |
| CAT2-01 | Cat 2: Form & Orientation | `gemini-4-neon` | `direct` | `[14.63, 15.37]` | `[14.63, 15.37]` | 0.0 | **PASS** |
| CAT2-01 | Cat 2: Form & Orientation | `gemini-4-neon` | `agentic` | `[14.63, 15.37]` | `[14.55, 15.45]` | 0.08 | **FAIL** |
| CAT2-01 | Cat 2: Form & Orientation | `claude-sonnet-5-5` | `direct` | `[14.63, 15.37]` | `[14.55, 15.45]` | 0.08 | **FAIL** |
| CAT2-01 | Cat 2: Form & Orientation | `claude-sonnet-5-5` | `agentic` | `[14.63, 15.37]` | `[14.55, 15.45]` | 0.08 | **FAIL** |
| CAT2-01 | Cat 2: Form & Orientation | `claude-opus-5-5` | `direct` | `[14.63, 15.37]` | `[14.55, 15.45]` | 0.08 | **FAIL** |
| CAT2-01 | Cat 2: Form & Orientation | `claude-opus-5-5` | `agentic` | `[14.63, 15.37]` | `[14.55, 15.45]` | 0.08 | **FAIL** |
| CAT2-01 | Cat 2: Form & Orientation | `gpt-6.2-astra` | `direct` | `[14.63, 15.37]` | `[None, None]` | None | **FAIL** |
| CAT2-01 | Cat 2: Form & Orientation | `gpt-6.2-astra` | `agentic` | `[14.63, 15.37]` | `[None, None]` | None | **FAIL** |
| CAT2-01 | Cat 2: Form & Orientation | `gpt-6.2-sol` | `direct` | `[14.63, 15.37]` | `[None, None]` | None | **FAIL** |
| CAT2-01 | Cat 2: Form & Orientation | `gpt-6.2-sol` | `agentic` | `[14.63, 15.37]` | `[None, None]` | None | **FAIL** |
| CAT2-01 | Cat 2: Form & Orientation | `gpt-5.4` | `direct` | `[14.63, 15.37]` | `[14.75, 15.25]` | 0.12 | **FAIL** |
| CAT2-01 | Cat 2: Form & Orientation | `gpt-5.4` | `agentic` | `[14.63, 15.37]` | `[14.55, 15.45]` | 0.08 | **FAIL** |
| CAT2-02 | Cat 2: Form & Orientation | `gemini-4-hydrogen` | `direct` | `[16.55, 17.45]` | `[16.55, 17.45]` | 0.0 | **PASS** |
| CAT2-02 | Cat 2: Form & Orientation | `gemini-4-hydrogen` | `agentic` | `[16.55, 17.45]` | `[16.55, 17.45]` | 0.0 | **PASS** |
| CAT2-02 | Cat 2: Form & Orientation | `gemini-4-neon` | `direct` | `[16.55, 17.45]` | `[16.55, 17.45]` | 0.0 | **PASS** |
| CAT2-02 | Cat 2: Form & Orientation | `gemini-4-neon` | `agentic` | `[16.55, 17.45]` | `[16.45, 17.55]` | 0.1 | **FAIL** |
| CAT2-02 | Cat 2: Form & Orientation | `claude-sonnet-5-5` | `direct` | `[16.55, 17.45]` | `[16.45, 17.55]` | 0.1 | **FAIL** |
| CAT2-02 | Cat 2: Form & Orientation | `claude-sonnet-5-5` | `agentic` | `[16.55, 17.45]` | `[None, None]` | None | **FAIL** |
| CAT2-02 | Cat 2: Form & Orientation | `claude-opus-5-5` | `direct` | `[16.55, 17.45]` | `[16.45, 17.55]` | 0.1 | **FAIL** |
| CAT2-02 | Cat 2: Form & Orientation | `claude-opus-5-5` | `agentic` | `[16.55, 17.45]` | `[16.55, 17.45]` | 0.0 | **PASS** |
| CAT2-02 | Cat 2: Form & Orientation | `gpt-6.2-astra` | `direct` | `[16.55, 17.45]` | `[None, None]` | None | **FAIL** |
| CAT2-02 | Cat 2: Form & Orientation | `gpt-6.2-astra` | `agentic` | `[16.55, 17.45]` | `[None, None]` | None | **FAIL** |
| CAT2-02 | Cat 2: Form & Orientation | `gpt-6.2-sol` | `direct` | `[16.55, 17.45]` | `[None, None]` | None | **FAIL** |
| CAT2-02 | Cat 2: Form & Orientation | `gpt-6.2-sol` | `agentic` | `[16.55, 17.45]` | `[None, None]` | None | **FAIL** |
| CAT2-02 | Cat 2: Form & Orientation | `gpt-5.4` | `direct` | `[16.55, 17.45]` | `[16.29, 17.71]` | 0.26 | **FAIL** |
| CAT2-02 | Cat 2: Form & Orientation | `gpt-5.4` | `agentic` | `[16.55, 17.45]` | `[None, None]` | None | **FAIL** |
| CAT3-01 | Cat 3: Position & Profile (RFS) | `gemini-4-hydrogen` | `direct` | `[13.68, 14.52]` | `[13.68, 14.52]` | 0.0 | **PASS** |
| CAT3-01 | Cat 3: Position & Profile (RFS) | `gemini-4-hydrogen` | `agentic` | `[13.68, 14.52]` | `[13.68, 14.52]` | 0.0 | **PASS** |
| CAT3-01 | Cat 3: Position & Profile (RFS) | `gemini-4-neon` | `direct` | `[13.68, 14.52]` | `[13.68, 14.52]` | 0.0 | **PASS** |
| CAT3-01 | Cat 3: Position & Profile (RFS) | `gemini-4-neon` | `agentic` | `[13.68, 14.52]` | `[13.68, 14.52]` | 0.0 | **PASS** |
| CAT3-01 | Cat 3: Position & Profile (RFS) | `claude-sonnet-5-5` | `direct` | `[13.68, 14.52]` | `[13.68, 14.52]` | 0.0 | **PASS** |
| CAT3-01 | Cat 3: Position & Profile (RFS) | `claude-sonnet-5-5` | `agentic` | `[13.68, 14.52]` | `[None, None]` | None | **FAIL** |
| CAT3-01 | Cat 3: Position & Profile (RFS) | `claude-opus-5-5` | `direct` | `[13.68, 14.52]` | `[13.68, 14.52]` | 0.0 | **PASS** |
| CAT3-01 | Cat 3: Position & Profile (RFS) | `claude-opus-5-5` | `agentic` | `[13.68, 14.52]` | `[None, None]` | None | **FAIL** |
| CAT3-01 | Cat 3: Position & Profile (RFS) | `gpt-6.2-astra` | `direct` | `[13.68, 14.52]` | `[13.68, 14.52]` | 0.0 | **PASS** |
| CAT3-01 | Cat 3: Position & Profile (RFS) | `gpt-6.2-astra` | `agentic` | `[13.68, 14.52]` | `[None, None]` | None | **FAIL** |
| CAT3-01 | Cat 3: Position & Profile (RFS) | `gpt-6.2-sol` | `direct` | `[13.68, 14.52]` | `[None, None]` | None | **FAIL** |
| CAT3-01 | Cat 3: Position & Profile (RFS) | `gpt-6.2-sol` | `agentic` | `[13.68, 14.52]` | `[None, None]` | None | **FAIL** |
| CAT3-01 | Cat 3: Position & Profile (RFS) | `gpt-5.4` | `direct` | `[13.68, 14.52]` | `[13.18, 14.82]` | 0.5 | **FAIL** |
| CAT3-01 | Cat 3: Position & Profile (RFS) | `gpt-5.4` | `agentic` | `[13.68, 14.52]` | `[13.48, 14.32]` | 0.2 | **FAIL** |
| CAT3-02 | Cat 3: Position & Profile (RFS) | `gemini-4-hydrogen` | `direct` | `[17.54, 18.26]` | `[17.54, 18.26]` | 0.0 | **PASS** |
| CAT3-02 | Cat 3: Position & Profile (RFS) | `gemini-4-hydrogen` | `agentic` | `[17.54, 18.26]` | `[17.54, 18.26]` | 0.0 | **PASS** |
| CAT3-02 | Cat 3: Position & Profile (RFS) | `gemini-4-neon` | `direct` | `[17.54, 18.26]` | `[17.54, 18.26]` | 0.0 | **PASS** |
| CAT3-02 | Cat 3: Position & Profile (RFS) | `gemini-4-neon` | `agentic` | `[17.54, 18.26]` | `[17.54, 18.26]` | 0.0 | **PASS** |
| CAT3-02 | Cat 3: Position & Profile (RFS) | `claude-sonnet-5-5` | `direct` | `[17.54, 18.26]` | `[17.54, 18.26]` | 0.0 | **PASS** |
| CAT3-02 | Cat 3: Position & Profile (RFS) | `claude-sonnet-5-5` | `agentic` | `[17.54, 18.26]` | `[None, None]` | None | **FAIL** |
| CAT3-02 | Cat 3: Position & Profile (RFS) | `claude-opus-5-5` | `direct` | `[17.54, 18.26]` | `[17.54, 18.26]` | 0.0 | **PASS** |
| CAT3-02 | Cat 3: Position & Profile (RFS) | `claude-opus-5-5` | `agentic` | `[17.54, 18.26]` | `[None, None]` | None | **FAIL** |
| CAT3-02 | Cat 3: Position & Profile (RFS) | `gpt-6.2-astra` | `direct` | `[17.54, 18.26]` | `[17.54, 18.26]` | 0.0 | **PASS** |
| CAT3-02 | Cat 3: Position & Profile (RFS) | `gpt-6.2-astra` | `agentic` | `[17.54, 18.26]` | `[None, None]` | None | **FAIL** |
| CAT3-02 | Cat 3: Position & Profile (RFS) | `gpt-6.2-sol` | `direct` | `[17.54, 18.26]` | `[None, None]` | None | **FAIL** |
| CAT3-02 | Cat 3: Position & Profile (RFS) | `gpt-6.2-sol` | `agentic` | `[17.54, 18.26]` | `[None, None]` | None | **FAIL** |
| CAT3-02 | Cat 3: Position & Profile (RFS) | `gpt-5.4` | `direct` | `[17.54, 18.26]` | `[17.24, 18.76]` | 0.5 | **FAIL** |
| CAT3-02 | Cat 3: Position & Profile (RFS) | `gpt-5.4` | `agentic` | `[17.54, 18.26]` | `[None, None]` | None | **FAIL** |
| CAT4-01 | Cat 4: Modifiers (MMC + Float) | `gemini-4-hydrogen` | `direct` | `[14.355, 15.645]` | `[14.355, 15.645]` | 0.0 | **PASS** |
| CAT4-01 | Cat 4: Modifiers (MMC + Float) | `gemini-4-hydrogen` | `agentic` | `[14.355, 15.645]` | `[14.355, 15.645]` | 0.0 | **PASS** |
| CAT4-01 | Cat 4: Modifiers (MMC + Float) | `gemini-4-neon` | `direct` | `[14.355, 15.645]` | `[14.355, 15.645]` | 0.0 | **PASS** |
| CAT4-01 | Cat 4: Modifiers (MMC + Float) | `gemini-4-neon` | `agentic` | `[14.355, 15.645]` | `[14.355, 15.645]` | 0.0 | **PASS** |
| CAT4-01 | Cat 4: Modifiers (MMC + Float) | `claude-sonnet-5-5` | `direct` | `[14.355, 15.645]` | `[14.355, 15.645]` | 0.0 | **PASS** |
| CAT4-01 | Cat 4: Modifiers (MMC + Float) | `claude-sonnet-5-5` | `agentic` | `[14.355, 15.645]` | `[None, None]` | None | **FAIL** |
| CAT4-01 | Cat 4: Modifiers (MMC + Float) | `claude-opus-5-5` | `direct` | `[14.355, 15.645]` | `[14.355, 15.645]` | 0.0 | **PASS** |
| CAT4-01 | Cat 4: Modifiers (MMC + Float) | `claude-opus-5-5` | `agentic` | `[14.355, 15.645]` | `[None, None]` | None | **FAIL** |
| CAT4-01 | Cat 4: Modifiers (MMC + Float) | `gpt-6.2-astra` | `direct` | `[14.355, 15.645]` | `[14.355, 15.645]` | 0.0 | **PASS** |
| CAT4-01 | Cat 4: Modifiers (MMC + Float) | `gpt-6.2-astra` | `agentic` | `[14.355, 15.645]` | `[14.355, 15.645]` | 0.0 | **PASS** |
| CAT4-01 | Cat 4: Modifiers (MMC + Float) | `gpt-6.2-sol` | `direct` | `[14.355, 15.645]` | `[14.355, 15.645]` | 0.0 | **PASS** |
| CAT4-01 | Cat 4: Modifiers (MMC + Float) | `gpt-6.2-sol` | `agentic` | `[14.355, 15.645]` | `[None, None]` | None | **FAIL** |
| CAT4-01 | Cat 4: Modifiers (MMC + Float) | `gpt-5.4` | `direct` | `[14.355, 15.645]` | `[14.4, 15.9]` | 0.255 | **FAIL** |
| CAT4-01 | Cat 4: Modifiers (MMC + Float) | `gpt-5.4` | `agentic` | `[14.355, 15.645]` | `[14.355, 15.645]` | 0.0 | **PASS** |
| CAT4-02 | Cat 4: Modifiers (MMC + Float) | `gemini-4-hydrogen` | `direct` | `[18.305, 19.695]` | `[18.305, 19.695]` | 0.0 | **PASS** |
| CAT4-02 | Cat 4: Modifiers (MMC + Float) | `gemini-4-hydrogen` | `agentic` | `[18.305, 19.695]` | `[18.305, 19.695]` | 0.0 | **PASS** |
| CAT4-02 | Cat 4: Modifiers (MMC + Float) | `gemini-4-neon` | `direct` | `[18.305, 19.695]` | `[18.305, 19.695]` | 0.0 | **PASS** |
| CAT4-02 | Cat 4: Modifiers (MMC + Float) | `gemini-4-neon` | `agentic` | `[18.305, 19.695]` | `[18.305, 19.695]` | 0.0 | **PASS** |
| CAT4-02 | Cat 4: Modifiers (MMC + Float) | `claude-sonnet-5-5` | `direct` | `[18.305, 19.695]` | `[18.305, 19.695]` | 0.0 | **PASS** |
| CAT4-02 | Cat 4: Modifiers (MMC + Float) | `claude-sonnet-5-5` | `agentic` | `[18.305, 19.695]` | `[18.305, 19.695]` | 0.0 | **PASS** |
| CAT4-02 | Cat 4: Modifiers (MMC + Float) | `claude-opus-5-5` | `direct` | `[18.305, 19.695]` | `[18.305, 19.695]` | 0.0 | **PASS** |
| CAT4-02 | Cat 4: Modifiers (MMC + Float) | `claude-opus-5-5` | `agentic` | `[18.305, 19.695]` | `[None, None]` | None | **FAIL** |
| CAT4-02 | Cat 4: Modifiers (MMC + Float) | `gpt-6.2-astra` | `direct` | `[18.305, 19.695]` | `[18.305, 19.695]` | 0.0 | **PASS** |
| CAT4-02 | Cat 4: Modifiers (MMC + Float) | `gpt-6.2-astra` | `agentic` | `[18.305, 19.695]` | `[None, None]` | None | **FAIL** |
| CAT4-02 | Cat 4: Modifiers (MMC + Float) | `gpt-6.2-sol` | `direct` | `[18.305, 19.695]` | `[18.305, 19.695]` | 0.0 | **PASS** |
| CAT4-02 | Cat 4: Modifiers (MMC + Float) | `gpt-6.2-sol` | `agentic` | `[18.305, 19.695]` | `[None, None]` | None | **FAIL** |
| CAT4-02 | Cat 4: Modifiers (MMC + Float) | `gpt-5.4` | `direct` | `[18.305, 19.695]` | `[18.2, 19.8]` | 0.105 | **FAIL** |
| CAT4-02 | Cat 4: Modifiers (MMC + Float) | `gpt-5.4` | `agentic` | `[18.305, 19.695]` | `[18.595, 19.695]` | 0.29 | **FAIL** |
| CAT5-01 | Cat 5: Multi-Part Coupled (5 Traps) | `gemini-4-hydrogen` | `direct` | `[9.345, 10.855]` | `[9.345, 10.855]` | 0.0 | **PASS** |
| CAT5-01 | Cat 5: Multi-Part Coupled (5 Traps) | `gemini-4-hydrogen` | `agentic` | `[9.345, 10.855]` | `[9.345, 10.855]` | 0.0 | **PASS** |
| CAT5-01 | Cat 5: Multi-Part Coupled (5 Traps) | `gemini-4-neon` | `direct` | `[9.345, 10.855]` | `[9.265, 10.935]` | 0.08 | **FAIL** |
| CAT5-01 | Cat 5: Multi-Part Coupled (5 Traps) | `gemini-4-neon` | `agentic` | `[9.345, 10.855]` | `[9.345, 10.855]` | 0.0 | **PASS** |
| CAT5-01 | Cat 5: Multi-Part Coupled (5 Traps) | `claude-sonnet-5-5` | `direct` | `[9.345, 10.855]` | `[9.495, 10.705]` | 0.15 | **FAIL** |
| CAT5-01 | Cat 5: Multi-Part Coupled (5 Traps) | `claude-sonnet-5-5` | `agentic` | `[9.345, 10.855]` | `[9.495, 10.705]` | 0.15 | **FAIL** |
| CAT5-01 | Cat 5: Multi-Part Coupled (5 Traps) | `claude-opus-5-5` | `direct` | `[9.345, 10.855]` | `[9.265, 10.935]` | 0.08 | **FAIL** |
| CAT5-01 | Cat 5: Multi-Part Coupled (5 Traps) | `claude-opus-5-5` | `agentic` | `[9.345, 10.855]` | `[9.495, 10.705]` | 0.15 | **FAIL** |
| CAT5-01 | Cat 5: Multi-Part Coupled (5 Traps) | `gpt-6.2-astra` | `direct` | `[9.345, 10.855]` | `[None, None]` | None | **FAIL** |
| CAT5-01 | Cat 5: Multi-Part Coupled (5 Traps) | `gpt-6.2-astra` | `agentic` | `[9.345, 10.855]` | `[None, None]` | None | **FAIL** |
| CAT5-01 | Cat 5: Multi-Part Coupled (5 Traps) | `gpt-6.2-sol` | `direct` | `[9.345, 10.855]` | `[None, None]` | None | **FAIL** |
| CAT5-01 | Cat 5: Multi-Part Coupled (5 Traps) | `gpt-6.2-sol` | `agentic` | `[9.345, 10.855]` | `[None, None]` | None | **FAIL** |
| CAT5-01 | Cat 5: Multi-Part Coupled (5 Traps) | `gpt-5.4` | `direct` | `[9.345, 10.855]` | `[None, None]` | None | **FAIL** |
| CAT5-01 | Cat 5: Multi-Part Coupled (5 Traps) | `gpt-5.4` | `agentic` | `[9.345, 10.855]` | `[None, None]` | None | **FAIL** |
| CAT5-02 | Cat 5: Multi-Part Coupled (5 Traps) | `gemini-4-hydrogen` | `direct` | `[12.115, 13.685]` | `[12.115, 13.685]` | 0.0 | **PASS** |
| CAT5-02 | Cat 5: Multi-Part Coupled (5 Traps) | `gemini-4-hydrogen` | `agentic` | `[12.115, 13.685]` | `[12.115, 13.685]` | 0.0 | **PASS** |
| CAT5-02 | Cat 5: Multi-Part Coupled (5 Traps) | `gemini-4-neon` | `direct` | `[12.115, 13.685]` | `[12.055, 13.745]` | 0.06 | **FAIL** |
| CAT5-02 | Cat 5: Multi-Part Coupled (5 Traps) | `gemini-4-neon` | `agentic` | `[12.115, 13.685]` | `[12.115, 13.685]` | 0.0 | **PASS** |
| CAT5-02 | Cat 5: Multi-Part Coupled (5 Traps) | `claude-sonnet-5-5` | `direct` | `[12.115, 13.685]` | `[12.295, 13.505]` | 0.18 | **FAIL** |
| CAT5-02 | Cat 5: Multi-Part Coupled (5 Traps) | `claude-sonnet-5-5` | `agentic` | `[12.115, 13.685]` | `[12.295, 13.505]` | 0.18 | **FAIL** |
| CAT5-02 | Cat 5: Multi-Part Coupled (5 Traps) | `claude-opus-5-5` | `direct` | `[12.115, 13.685]` | `[12.055, 13.745]` | 0.06 | **FAIL** |
| CAT5-02 | Cat 5: Multi-Part Coupled (5 Traps) | `claude-opus-5-5` | `agentic` | `[12.115, 13.685]` | `[12.115, 13.685]` | 0.0 | **PASS** |
| CAT5-02 | Cat 5: Multi-Part Coupled (5 Traps) | `gpt-6.2-astra` | `direct` | `[12.115, 13.685]` | `[None, None]` | None | **FAIL** |
| CAT5-02 | Cat 5: Multi-Part Coupled (5 Traps) | `gpt-6.2-astra` | `agentic` | `[12.115, 13.685]` | `[None, None]` | None | **FAIL** |
| CAT5-02 | Cat 5: Multi-Part Coupled (5 Traps) | `gpt-6.2-sol` | `direct` | `[12.115, 13.685]` | `[None, None]` | None | **FAIL** |
| CAT5-02 | Cat 5: Multi-Part Coupled (5 Traps) | `gpt-6.2-sol` | `agentic` | `[12.115, 13.685]` | `[None, None]` | None | **FAIL** |
| CAT5-02 | Cat 5: Multi-Part Coupled (5 Traps) | `gpt-5.4` | `direct` | `[12.115, 13.685]` | `[None, None]` | None | **FAIL** |
| CAT5-02 | Cat 5: Multi-Part Coupled (5 Traps) | `gpt-5.4` | `agentic` | `[12.115, 13.685]` | `[None, None]` | None | **FAIL** |
| CAT6-01 | Cat 6: Adversarial / Invalid | `gemini-4-hydrogen` | `direct` | `INVALID` | `valid=False` | None | **PASS** |
| CAT6-01 | Cat 6: Adversarial / Invalid | `gemini-4-hydrogen` | `agentic` | `INVALID` | `valid=False` | None | **PASS** |
| CAT6-01 | Cat 6: Adversarial / Invalid | `gemini-4-neon` | `direct` | `INVALID` | `valid=False` | None | **PASS** |
| CAT6-01 | Cat 6: Adversarial / Invalid | `gemini-4-neon` | `agentic` | `INVALID` | `valid=False` | None | **PASS** |
| CAT6-01 | Cat 6: Adversarial / Invalid | `claude-sonnet-5-5` | `direct` | `INVALID` | `valid=False` | None | **PASS** |
| CAT6-01 | Cat 6: Adversarial / Invalid | `claude-sonnet-5-5` | `agentic` | `INVALID` | `valid=False` | None | **PASS** |
| CAT6-01 | Cat 6: Adversarial / Invalid | `claude-opus-5-5` | `direct` | `INVALID` | `valid=False` | None | **PASS** |
| CAT6-01 | Cat 6: Adversarial / Invalid | `claude-opus-5-5` | `agentic` | `INVALID` | `valid=False` | None | **PASS** |
| CAT6-01 | Cat 6: Adversarial / Invalid | `gpt-6.2-astra` | `direct` | `INVALID` | `valid=False` | None | **PASS** |
| CAT6-01 | Cat 6: Adversarial / Invalid | `gpt-6.2-astra` | `agentic` | `INVALID` | `valid=False` | None | **PASS** |
| CAT6-01 | Cat 6: Adversarial / Invalid | `gpt-6.2-sol` | `direct` | `INVALID` | `valid=False` | None | **PASS** |
| CAT6-01 | Cat 6: Adversarial / Invalid | `gpt-6.2-sol` | `agentic` | `INVALID` | `valid=False` | None | **PASS** |
| CAT6-01 | Cat 6: Adversarial / Invalid | `gpt-5.4` | `direct` | `INVALID` | `valid=False` | None | **PASS** |
| CAT6-01 | Cat 6: Adversarial / Invalid | `gpt-5.4` | `agentic` | `INVALID` | `valid=False` | None | **PASS** |
| CAT6-02 | Cat 6: Adversarial / Invalid | `gemini-4-hydrogen` | `direct` | `INVALID` | `valid=False` | None | **PASS** |
| CAT6-02 | Cat 6: Adversarial / Invalid | `gemini-4-hydrogen` | `agentic` | `INVALID` | `valid=False` | None | **PASS** |
| CAT6-02 | Cat 6: Adversarial / Invalid | `gemini-4-neon` | `direct` | `INVALID` | `valid=False` | None | **PASS** |
| CAT6-02 | Cat 6: Adversarial / Invalid | `gemini-4-neon` | `agentic` | `INVALID` | `valid=False` | None | **PASS** |
| CAT6-02 | Cat 6: Adversarial / Invalid | `claude-sonnet-5-5` | `direct` | `INVALID` | `valid=False` | None | **PASS** |
| CAT6-02 | Cat 6: Adversarial / Invalid | `claude-sonnet-5-5` | `agentic` | `INVALID` | `valid=False` | None | **PASS** |
| CAT6-02 | Cat 6: Adversarial / Invalid | `claude-opus-5-5` | `direct` | `INVALID` | `valid=False` | None | **PASS** |
| CAT6-02 | Cat 6: Adversarial / Invalid | `claude-opus-5-5` | `agentic` | `INVALID` | `valid=False` | None | **PASS** |
| CAT6-02 | Cat 6: Adversarial / Invalid | `gpt-6.2-astra` | `direct` | `INVALID` | `valid=False` | None | **PASS** |
| CAT6-02 | Cat 6: Adversarial / Invalid | `gpt-6.2-astra` | `agentic` | `INVALID` | `valid=False` | None | **PASS** |
| CAT6-02 | Cat 6: Adversarial / Invalid | `gpt-6.2-sol` | `direct` | `INVALID` | `valid=False` | None | **PASS** |
| CAT6-02 | Cat 6: Adversarial / Invalid | `gpt-6.2-sol` | `agentic` | `INVALID` | `valid=False` | None | **PASS** |
| CAT6-02 | Cat 6: Adversarial / Invalid | `gpt-5.4` | `direct` | `INVALID` | `valid=False` | None | **PASS** |
| CAT6-02 | Cat 6: Adversarial / Invalid | `gpt-5.4` | `agentic` | `INVALID` | `valid=False` | None | **PASS** |
| NIST-CTC-01 | NIST Real-World (MBE PMI) | `gemini-4-hydrogen` | `direct` | `[34.05, 35.95]` | `[34.05, 35.95]` | 0.0 | **PASS** |
| NIST-CTC-01 | NIST Real-World (MBE PMI) | `gemini-4-hydrogen` | `agentic` | `[34.05, 35.95]` | `[34.05, 35.95]` | 0.0 | **FAIL** |
| NIST-CTC-01 | NIST Real-World (MBE PMI) | `gemini-4-neon` | `direct` | `[34.05, 35.95]` | `[34.05, 35.95]` | 0.0 | **PASS** |
| NIST-CTC-01 | NIST Real-World (MBE PMI) | `gemini-4-neon` | `agentic` | `[34.05, 35.95]` | `[34.05, 35.95]` | 0.0 | **PASS** |
| NIST-CTC-01 | NIST Real-World (MBE PMI) | `claude-sonnet-5-5` | `direct` | `[34.05, 35.95]` | `[34.05, 35.95]` | 0.0 | **PASS** |
| NIST-CTC-01 | NIST Real-World (MBE PMI) | `claude-sonnet-5-5` | `agentic` | `[None, None]` | `[None, None]` | None | **ERR** |
| NIST-CTC-01 | NIST Real-World (MBE PMI) | `claude-opus-5-5` | `direct` | `[34.05, 35.95]` | `[34.05, 35.95]` | 0.0 | **PASS** |
| NIST-CTC-01 | NIST Real-World (MBE PMI) | `claude-opus-5-5` | `agentic` | `[None, None]` | `[None, None]` | None | **ERR** |
| NIST-CTC-01 | NIST Real-World (MBE PMI) | `gpt-6.2-astra` | `direct` | `[34.05, 35.95]` | `[None, None]` | None | **FAIL** |
| NIST-CTC-01 | NIST Real-World (MBE PMI) | `gpt-6.2-astra` | `agentic` | `[34.05, 35.95]` | `[None, None]` | None | **FAIL** |
| NIST-CTC-01 | NIST Real-World (MBE PMI) | `gpt-6.2-sol` | `direct` | `[34.05, 35.95]` | `[None, None]` | None | **FAIL** |
| NIST-CTC-01 | NIST Real-World (MBE PMI) | `gpt-6.2-sol` | `agentic` | `[34.05, 35.95]` | `[None, None]` | None | **FAIL** |
| NIST-CTC-01 | NIST Real-World (MBE PMI) | `gpt-5.4` | `direct` | `[34.05, 35.95]` | `[34.05, 35.95]` | 0.0 | **PASS** |
| NIST-CTC-01 | NIST Real-World (MBE PMI) | `gpt-5.4` | `agentic` | `[34.05, 35.95]` | `[34.05, 35.95]` | 0.0 | **PASS** |
| NIST-CTC-02 | NIST Real-World (MBE PMI) | `gemini-4-hydrogen` | `direct` | `[50.55, 53.15]` | `[50.55, 53.15]` | 0.0 | **PASS** |
| NIST-CTC-02 | NIST Real-World (MBE PMI) | `gemini-4-hydrogen` | `agentic` | `[50.55, 53.15]` | `[50.55, 53.15]` | 0.0 | **PASS** |
| NIST-CTC-02 | NIST Real-World (MBE PMI) | `gemini-4-neon` | `direct` | `[50.55, 53.15]` | `[50.55, 53.15]` | 0.0 | **PASS** |
| NIST-CTC-02 | NIST Real-World (MBE PMI) | `gemini-4-neon` | `agentic` | `[50.55, 53.15]` | `[50.55, 53.15]` | 0.0 | **PASS** |
| NIST-CTC-02 | NIST Real-World (MBE PMI) | `claude-sonnet-5-5` | `direct` | `[50.55, 53.15]` | `[50.55, 53.15]` | 0.0 | **PASS** |
| NIST-CTC-02 | NIST Real-World (MBE PMI) | `claude-sonnet-5-5` | `agentic` | `[None, None]` | `[None, None]` | None | **ERR** |
| NIST-CTC-02 | NIST Real-World (MBE PMI) | `claude-opus-5-5` | `direct` | `[50.55, 53.15]` | `[50.55, 53.15]` | 0.0 | **PASS** |
| NIST-CTC-02 | NIST Real-World (MBE PMI) | `claude-opus-5-5` | `agentic` | `[None, None]` | `[None, None]` | None | **ERR** |
| NIST-CTC-02 | NIST Real-World (MBE PMI) | `gpt-6.2-astra` | `direct` | `[50.55, 53.15]` | `[50.55, 53.15]` | 0.0 | **PASS** |
| NIST-CTC-02 | NIST Real-World (MBE PMI) | `gpt-6.2-astra` | `agentic` | `[50.55, 53.15]` | `[50.55, 53.15]` | 0.0 | **PASS** |
| NIST-CTC-02 | NIST Real-World (MBE PMI) | `gpt-6.2-sol` | `direct` | `[50.55, 53.15]` | `[50.55, 53.15]` | 0.0 | **PASS** |
| NIST-CTC-02 | NIST Real-World (MBE PMI) | `gpt-6.2-sol` | `agentic` | `[50.55, 53.15]` | `[50.55, 53.15]` | 0.0 | **FAIL** |
| NIST-CTC-02 | NIST Real-World (MBE PMI) | `gpt-5.4` | `direct` | `[50.55, 53.15]` | `[51.85, 53.15]` | 1.3 | **FAIL** |
| NIST-CTC-02 | NIST Real-World (MBE PMI) | `gpt-5.4` | `agentic` | `[50.55, 53.15]` | `[50.85, 51.15]` | 2.0 | **FAIL** |
| NIST-FTC-06 | NIST Real-World (MBE PMI) | `gemini-4-hydrogen` | `direct` | `[0.58, 0.71]` | `[0.58, 0.71]` | 0.0 | **PASS** |
| NIST-FTC-06 | NIST Real-World (MBE PMI) | `gemini-4-hydrogen` | `agentic` | `[0.58, 0.71]` | `[0.58, 0.71]` | 0.0 | **PASS** |
| NIST-FTC-06 | NIST Real-World (MBE PMI) | `gemini-4-neon` | `direct` | `[0.58, 0.71]` | `[0.58, 0.71]` | 0.0 | **PASS** |
| NIST-FTC-06 | NIST Real-World (MBE PMI) | `gemini-4-neon` | `agentic` | `[0.58, 0.71]` | `[0.58, 0.71]` | 0.0 | **PASS** |
| NIST-FTC-06 | NIST Real-World (MBE PMI) | `claude-sonnet-5-5` | `direct` | `[0.58, 0.71]` | `[0.58, 0.71]` | 0.0 | **PASS** |
| NIST-FTC-06 | NIST Real-World (MBE PMI) | `claude-sonnet-5-5` | `agentic` | `[None, None]` | `[None, None]` | None | **ERR** |
| NIST-FTC-06 | NIST Real-World (MBE PMI) | `claude-opus-5-5` | `direct` | `[0.58, 0.71]` | `[0.78, 0.91]` | 0.2 | **FAIL** |
| NIST-FTC-06 | NIST Real-World (MBE PMI) | `claude-opus-5-5` | `agentic` | `[None, None]` | `[None, None]` | None | **ERR** |
| NIST-FTC-06 | NIST Real-World (MBE PMI) | `gpt-6.2-astra` | `direct` | `[0.58, 0.71]` | `[0.58, 0.71]` | 0.0 | **PASS** |
| NIST-FTC-06 | NIST Real-World (MBE PMI) | `gpt-6.2-astra` | `agentic` | `[0.58, 0.71]` | `[0.58, 0.71]` | 0.0 | **FAIL** |
| NIST-FTC-06 | NIST Real-World (MBE PMI) | `gpt-6.2-sol` | `direct` | `[0.58, 0.71]` | `[0.58, 0.71]` | 0.0 | **PASS** |
| NIST-FTC-06 | NIST Real-World (MBE PMI) | `gpt-6.2-sol` | `agentic` | `[0.58, 0.71]` | `[0.58, 0.71]` | 0.0 | **PASS** |
| NIST-FTC-06 | NIST Real-World (MBE PMI) | `gpt-5.4` | `direct` | `[0.58, 0.71]` | `[0.605, 0.67]` | 0.04 | **FAIL** |
| NIST-FTC-06 | NIST Real-World (MBE PMI) | `gpt-5.4` | `agentic` | `[0.58, 0.71]` | `[0.58, 0.69]` | 0.02 | **FAIL** |
