# Cross-Provider Frontier GD&T Benchmark Results (Gemini 4 vs. Claude 5.5)

## Aggregated Performance Matrix (Exact Match = both WC Min & Max within ±0.005 mm)

| Provider | Model | Methodology | Completed | Exact Accuracy | Verdict Accuracy | Mean Max-Error (mm) | Worst Error (mm) | Avg Latency (s) |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| gemini | `gemini-4-hydrogen` | `direct_vector` | 5/5 | **5/5 (100%)** | 5/5 (100%) | 0.000 | 0.000 | 114.4s |
| gemini | `gemini-4-hydrogen` | `direct_raster` | 5/5 | **5/5 (100%)** | 5/5 (100%) | 0.000 | 0.000 | 122.7s |
| gemini | `gemini-4-hydrogen` | `agentic_raster` | 5/5 | **5/5 (100%)** | 5/5 (100%) | 0.000 | 0.000 | 128.6s |
| gemini | `gemini-4-neon` | `direct_vector` | 5/5 | **5/5 (100%)** | 5/5 (100%) | 0.000 | 0.000 | 471.8s |
| gemini | `gemini-4-neon` | `direct_raster` | 5/5 | **0/5 (0%)** | 3/5 (60%) | 0.080 | 0.100 | 578.8s |
| gemini | `gemini-4-neon` | `agentic_raster` | 5/5 | **5/5 (100%)** | 5/5 (100%) | 0.000 | 0.000 | 310.2s |
| anthropic | `claude-sonnet-5-5` | `direct_vector` | 5/5 | **0/5 (0%)** | 4/5 (80%) | 0.074 | 0.080 | 62.2s |
| anthropic | `claude-sonnet-5-5` | `direct_raster` | 5/5 | **0/5 (0%)** | 2/5 (40%) | 0.122 | 0.180 | 52.7s |
| anthropic | `claude-sonnet-5-5` | `agentic_raster` | 5/5 | **0/5 (0%)** | 3/5 (60%) | 0.174 | 0.240 | 142.2s |
| anthropic | `claude-opus-5-5` | `direct_vector` | 5/5 | **0/5 (0%)** | 3/5 (60%) | 0.080 | 0.100 | 40.4s |
| anthropic | `claude-opus-5-5` | `direct_raster` | 5/5 | **0/5 (0%)** | 3/5 (60%) | 0.080 | 0.100 | 43.7s |
| anthropic | `claude-opus-5-5` | `agentic_raster` | 4/5 | **3/4 (75%)** | 3/4 (75%) | 0.037 | 0.150 | 195.4s |

## Per-Problem Breakdown

| Problem | Model | Methodology | GT `[Min, Max]` | Pred `[Min, Max]` | Max Err (mm) | Exact |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| GDT-HARD-001 | `gemini-4-hydrogen` | `direct_vector` | `[9.345, 10.855]` | `[9.345, 10.855]` | 0.0 | **PASS** |
| GDT-HARD-001 | `gemini-4-hydrogen` | `direct_raster` | `[9.345, 10.855]` | `[9.345, 10.855]` | 0.0 | **PASS** |
| GDT-HARD-001 | `gemini-4-hydrogen` | `agentic_raster` | `[9.345, 10.855]` | `[9.345, 10.855]` | 0.0 | **PASS** |
| GDT-HARD-001 | `gemini-4-neon` | `direct_vector` | `[9.345, 10.855]` | `[9.345, 10.855]` | 0.0 | **PASS** |
| GDT-HARD-001 | `gemini-4-neon` | `direct_raster` | `[9.345, 10.855]` | `[9.265, 10.935]` | 0.08 | **FAIL** |
| GDT-HARD-001 | `gemini-4-neon` | `agentic_raster` | `[9.345, 10.855]` | `[9.345, 10.855]` | 0.0 | **PASS** |
| GDT-HARD-001 | `claude-sonnet-5-5` | `direct_vector` | `[9.345, 10.855]` | `[9.265, 10.935]` | 0.08 | **FAIL** |
| GDT-HARD-001 | `claude-sonnet-5-5` | `direct_raster` | `[9.345, 10.855]` | `[9.495, 10.705]` | 0.15 | **FAIL** |
| GDT-HARD-001 | `claude-sonnet-5-5` | `agentic_raster` | `[9.345, 10.855]` | `[9.495, 10.705]` | 0.15 | **FAIL** |
| GDT-HARD-001 | `claude-opus-5-5` | `direct_vector` | `[9.345, 10.855]` | `[9.265, 10.935]` | 0.08 | **FAIL** |
| GDT-HARD-001 | `claude-opus-5-5` | `direct_raster` | `[9.345, 10.855]` | `[9.265, 10.935]` | 0.08 | **FAIL** |
| GDT-HARD-001 | `claude-opus-5-5` | `agentic_raster` | `[9.345, 10.855]` | `[9.495, 10.705]` | 0.15 | **FAIL** |
| GDT-HARD-002 | `gemini-4-hydrogen` | `direct_vector` | `[11.180, 13.020]` | `[11.18, 13.02]` | 0.0 | **PASS** |
| GDT-HARD-002 | `gemini-4-hydrogen` | `direct_raster` | `[11.180, 13.020]` | `[11.18, 13.02]` | 0.0 | **PASS** |
| GDT-HARD-002 | `gemini-4-hydrogen` | `agentic_raster` | `[11.180, 13.020]` | `[11.18, 13.02]` | 0.0 | **PASS** |
| GDT-HARD-002 | `gemini-4-neon` | `direct_vector` | `[11.180, 13.020]` | `[11.18, 13.02]` | 0.0 | **PASS** |
| GDT-HARD-002 | `gemini-4-neon` | `direct_raster` | `[11.180, 13.020]` | `[11.08, 13.12]` | 0.1 | **FAIL** |
| GDT-HARD-002 | `gemini-4-neon` | `agentic_raster` | `[11.180, 13.020]` | `[11.18, 13.02]` | 0.0 | **PASS** |
| GDT-HARD-002 | `claude-sonnet-5-5` | `direct_vector` | `[11.180, 13.020]` | `[11.11, 13.09]` | 0.07 | **FAIL** |
| GDT-HARD-002 | `claude-sonnet-5-5` | `direct_raster` | `[11.180, 13.020]` | `[11.24, 12.96]` | 0.06 | **FAIL** |
| GDT-HARD-002 | `claude-sonnet-5-5` | `agentic_raster` | `[11.180, 13.020]` | `[11.34, 12.86]` | 0.16 | **FAIL** |
| GDT-HARD-002 | `claude-opus-5-5` | `direct_vector` | `[11.180, 13.020]` | `[11.08, 13.12]` | 0.1 | **FAIL** |
| GDT-HARD-002 | `claude-opus-5-5` | `direct_raster` | `[11.180, 13.020]` | `[11.08, 13.12]` | 0.1 | **FAIL** |
| GDT-HARD-002 | `claude-opus-5-5` | `agentic_raster` | `[11.180, 13.020]` | `[None, None]` | None | **ERR** |
| GDT-HARD-003 | `gemini-4-hydrogen` | `direct_vector` | `[12.115, 13.685]` | `[12.115, 13.685]` | 0.0 | **PASS** |
| GDT-HARD-003 | `gemini-4-hydrogen` | `direct_raster` | `[12.115, 13.685]` | `[12.115, 13.685]` | 0.0 | **PASS** |
| GDT-HARD-003 | `gemini-4-hydrogen` | `agentic_raster` | `[12.115, 13.685]` | `[12.115, 13.685]` | 0.0 | **PASS** |
| GDT-HARD-003 | `gemini-4-neon` | `direct_vector` | `[12.115, 13.685]` | `[12.115, 13.685]` | 0.0 | **PASS** |
| GDT-HARD-003 | `gemini-4-neon` | `direct_raster` | `[12.115, 13.685]` | `[12.055, 13.745]` | 0.06 | **FAIL** |
| GDT-HARD-003 | `gemini-4-neon` | `agentic_raster` | `[12.115, 13.685]` | `[12.115, 13.685]` | 0.0 | **PASS** |
| GDT-HARD-003 | `claude-sonnet-5-5` | `direct_vector` | `[12.115, 13.685]` | `[12.055, 13.745]` | 0.06 | **FAIL** |
| GDT-HARD-003 | `claude-sonnet-5-5` | `direct_raster` | `[12.115, 13.685]` | `[12.295, 13.505]` | 0.18 | **FAIL** |
| GDT-HARD-003 | `claude-sonnet-5-5` | `agentic_raster` | `[12.115, 13.685]` | `[12.295, 13.505]` | 0.18 | **FAIL** |
| GDT-HARD-003 | `claude-opus-5-5` | `direct_vector` | `[12.115, 13.685]` | `[12.055, 13.745]` | 0.06 | **FAIL** |
| GDT-HARD-003 | `claude-opus-5-5` | `direct_raster` | `[12.115, 13.685]` | `[12.055, 13.745]` | 0.06 | **FAIL** |
| GDT-HARD-003 | `claude-opus-5-5` | `agentic_raster` | `[12.115, 13.685]` | `[12.115, 13.685]` | 0.0 | **PASS** |
| GDT-HARD-004 | `gemini-4-hydrogen` | `direct_vector` | `[12.130, 14.070]` | `[12.13, 14.07]` | 0.0 | **PASS** |
| GDT-HARD-004 | `gemini-4-hydrogen` | `direct_raster` | `[12.130, 14.070]` | `[12.13, 14.07]` | 0.0 | **PASS** |
| GDT-HARD-004 | `gemini-4-hydrogen` | `agentic_raster` | `[12.130, 14.070]` | `[12.13, 14.07]` | 0.0 | **PASS** |
| GDT-HARD-004 | `gemini-4-neon` | `direct_vector` | `[12.130, 14.070]` | `[12.13, 14.07]` | 0.0 | **PASS** |
| GDT-HARD-004 | `gemini-4-neon` | `direct_raster` | `[12.130, 14.070]` | `[12.05, 14.15]` | 0.08 | **FAIL** |
| GDT-HARD-004 | `gemini-4-neon` | `agentic_raster` | `[12.130, 14.070]` | `[12.13, 14.07]` | 0.0 | **PASS** |
| GDT-HARD-004 | `claude-sonnet-5-5` | `direct_vector` | `[12.130, 14.070]` | `[12.05, 14.15]` | 0.08 | **FAIL** |
| GDT-HARD-004 | `claude-sonnet-5-5` | `direct_raster` | `[12.130, 14.070]` | `[12.05, 14.15]` | 0.08 | **FAIL** |
| GDT-HARD-004 | `claude-sonnet-5-5` | `agentic_raster` | `[12.130, 14.070]` | `[12.37, 13.83]` | 0.24 | **FAIL** |
| GDT-HARD-004 | `claude-opus-5-5` | `direct_vector` | `[12.130, 14.070]` | `[12.05, 14.15]` | 0.08 | **FAIL** |
| GDT-HARD-004 | `claude-opus-5-5` | `direct_raster` | `[12.130, 14.070]` | `[12.05, 14.15]` | 0.08 | **FAIL** |
| GDT-HARD-004 | `claude-opus-5-5` | `agentic_raster` | `[12.130, 14.070]` | `[12.13, 14.07]` | 0.0 | **PASS** |
| GDT-HARD-005 | `gemini-4-hydrogen` | `direct_vector` | `[9.655, 11.145]` | `[9.655, 11.145]` | 0.0 | **PASS** |
| GDT-HARD-005 | `gemini-4-hydrogen` | `direct_raster` | `[9.655, 11.145]` | `[9.655, 11.145]` | 0.0 | **PASS** |
| GDT-HARD-005 | `gemini-4-hydrogen` | `agentic_raster` | `[9.655, 11.145]` | `[9.655, 11.145]` | 0.0 | **PASS** |
| GDT-HARD-005 | `gemini-4-neon` | `direct_vector` | `[9.655, 11.145]` | `[9.655, 11.145]` | 0.0 | **PASS** |
| GDT-HARD-005 | `gemini-4-neon` | `direct_raster` | `[9.655, 11.145]` | `[9.575, 11.225]` | 0.08 | **FAIL** |
| GDT-HARD-005 | `gemini-4-neon` | `agentic_raster` | `[9.655, 11.145]` | `[9.655, 11.145]` | 0.0 | **PASS** |
| GDT-HARD-005 | `claude-sonnet-5-5` | `direct_vector` | `[9.655, 11.145]` | `[9.575, 11.225]` | 0.08 | **FAIL** |
| GDT-HARD-005 | `claude-sonnet-5-5` | `direct_raster` | `[9.655, 11.145]` | `[9.795, 11.005]` | 0.14 | **FAIL** |
| GDT-HARD-005 | `claude-sonnet-5-5` | `agentic_raster` | `[9.655, 11.145]` | `[9.795, 11.005]` | 0.14 | **FAIL** |
| GDT-HARD-005 | `claude-opus-5-5` | `direct_vector` | `[9.655, 11.145]` | `[9.575, 11.225]` | 0.08 | **FAIL** |
| GDT-HARD-005 | `claude-opus-5-5` | `direct_raster` | `[9.655, 11.145]` | `[9.575, 11.225]` | 0.08 | **FAIL** |
| GDT-HARD-005 | `claude-opus-5-5` | `agentic_raster` | `[9.655, 11.145]` | `[9.655, 11.145]` | 0.0 | **PASS** |
