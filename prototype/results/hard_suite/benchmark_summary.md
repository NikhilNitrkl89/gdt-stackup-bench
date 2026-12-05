# Hard GD&T Suite Benchmark Results (5 Problems × 3 Models × 3 Methodologies)

## Aggregated Performance Matrix (Exact Match = both WC Min & Max within ±0.005 mm)

| Model | Methodology | Exact Accuracy | Verdict Accuracy | Mean Max-Error (mm) | Worst Error (mm) | Avg Latency (s) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| `gemma-4-31b-it` | `direct_vector` | **0/5 (0%)** | 1/5 (20%) | 0.672 | 0.895 | 957.3s |
| `gemma-4-31b-it` | `direct_raster` | **0/5 (0%)** | 0/5 (0%) | N/A | N/A | 1221.9s |
| `gemma-4-31b-it` | `agentic_raster` | **0/5 (0%)** | 0/5 (0%) | N/A | N/A | 1097.8s |
| `gemini-3.5-flash-lite` | `direct_vector` | **0/5 (0%)** | 2/5 (40%) | 2.643 | 5.750 | 469.3s |
| `gemini-3.5-flash-lite` | `direct_raster` | **0/5 (0%)** | 1/5 (20%) | 0.676 | 1.360 | 2.5s |
| `gemini-3.5-flash-lite` | `agentic_raster` | **0/5 (0%)** | 2/5 (40%) | 0.165 | 0.205 | 220.1s |
| `gemini-3.5-flash` | `direct_vector` | **0/5 (0%)** | 2/5 (40%) | 0.085 | 0.090 | 313.8s |
| `gemini-3.5-flash` | `direct_raster` | **0/5 (0%)** | 3/5 (60%) | 12.057 | 36.070 | 274.5s |
| `gemini-3.5-flash` | `agentic_raster` | **0/5 (0%)** | 0/5 (0%) | 30.060 | 30.060 | 1083.3s |
| `gemini-3.1-pro-preview` | `direct_vector` | **0/5 (0%)** | 1/5 (20%) | 0.060 | 0.060 | 1037.3s |
| `gemini-3.1-pro-preview` | `direct_raster` | **0/5 (0%)** | 0/5 (0%) | 0.100 | 0.100 | 380.7s |
| `gemini-3.1-pro-preview` | `agentic_raster` | **0/5 (0%)** | 0/5 (0%) | N/A | N/A | 1172.7s |

## Per-Problem Breakdown

| Problem | Model | Methodology | GT `[Min, Max]` | Pred `[Min, Max]` | Max Err (mm) | Exact |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| GDT-HARD-001 | `gemma-4-31b-it` | `direct_vector` | `[9.345, 10.855]` | `[None, None]` | None | **ERR** |
| GDT-HARD-001 | `gemma-4-31b-it` | `direct_raster` | `[9.345, 10.855]` | `[None, None]` | None | **ERR** |
| GDT-HARD-001 | `gemma-4-31b-it` | `agentic_raster` | `[9.345, 10.855]` | `[None, None]` | None | **ERR** |
| GDT-HARD-001 | `gemini-3.5-flash-lite` | `direct_vector` | `[9.345, 10.855]` | `[9.45, 10.55]` | 0.305 | **FAIL** |
| GDT-HARD-001 | `gemini-3.5-flash-lite` | `direct_raster` | `[9.345, 10.855]` | `[9.47, 10.53]` | 0.325 | **FAIL** |
| GDT-HARD-001 | `gemini-3.5-flash-lite` | `agentic_raster` | `[9.345, 10.855]` | `[9.55, 10.68]` | 0.205 | **FAIL** |
| GDT-HARD-001 | `gemini-3.5-flash` | `direct_vector` | `[9.345, 10.855]` | `[9.265, 10.935]` | 0.08 | **FAIL** |
| GDT-HARD-001 | `gemini-3.5-flash` | `direct_raster` | `[9.345, 10.855]` | `[9.265, 10.935]` | 0.08 | **FAIL** |
| GDT-HARD-001 | `gemini-3.5-flash` | `agentic_raster` | `[9.345, 10.855]` | `[39.285, 40.915]` | 30.06 | **FAIL** |
| GDT-HARD-001 | `gemini-3.1-pro-preview` | `direct_vector` | `[9.345, 10.855]` | `[9.285, 10.915]` | 0.06 | **FAIL** |
| GDT-HARD-001 | `gemini-3.1-pro-preview` | `direct_raster` | `[9.345, 10.855]` | `[None, None]` | None | **ERR** |
| GDT-HARD-001 | `gemini-3.1-pro-preview` | `agentic_raster` | `[9.345, 10.855]` | `[None, None]` | None | **ERR** |
| GDT-HARD-002 | `gemma-4-31b-it` | `direct_vector` | `[11.180, 13.020]` | `[11.23, 12.57]` | 0.45 | **FAIL** |
| GDT-HARD-002 | `gemma-4-31b-it` | `direct_raster` | `[11.180, 13.020]` | `[None, None]` | None | **ERR** |
| GDT-HARD-002 | `gemma-4-31b-it` | `agentic_raster` | `[11.180, 13.020]` | `[None, None]` | None | **ERR** |
| GDT-HARD-002 | `gemini-3.5-flash-lite` | `direct_vector` | `[11.180, 13.020]` | `[11.23, 18.77]` | 5.75 | **FAIL** |
| GDT-HARD-002 | `gemini-3.5-flash-lite` | `direct_raster` | `[11.180, 13.020]` | `[11.1, 12.9]` | 0.12 | **FAIL** |
| GDT-HARD-002 | `gemini-3.5-flash-lite` | `agentic_raster` | `[11.180, 13.020]` | `[11.1, 12.9]` | 0.12 | **FAIL** |
| GDT-HARD-002 | `gemini-3.5-flash` | `direct_vector` | `[11.180, 13.020]` | `[11.27, 13.03]` | 0.09 | **FAIL** |
| GDT-HARD-002 | `gemini-3.5-flash` | `direct_raster` | `[11.180, 13.020]` | `[47.11, 49.09]` | 36.07 | **FAIL** |
| GDT-HARD-002 | `gemini-3.5-flash` | `agentic_raster` | `[11.180, 13.020]` | `[None, None]` | None | **ERR** |
| GDT-HARD-002 | `gemini-3.1-pro-preview` | `direct_vector` | `[11.180, 13.020]` | `[None, None]` | None | **ERR** |
| GDT-HARD-002 | `gemini-3.1-pro-preview` | `direct_raster` | `[11.180, 13.020]` | `[11.08, 13.12]` | 0.1 | **FAIL** |
| GDT-HARD-002 | `gemini-3.1-pro-preview` | `agentic_raster` | `[11.180, 13.020]` | `[None, None]` | None | **ERR** |
| GDT-HARD-003 | `gemma-4-31b-it` | `direct_vector` | `[12.115, 13.685]` | `[13.01, 14.07]` | 0.895 | **FAIL** |
| GDT-HARD-003 | `gemma-4-31b-it` | `direct_raster` | `[12.115, 13.685]` | `[None, None]` | None | **ERR** |
| GDT-HARD-003 | `gemma-4-31b-it` | `agentic_raster` | `[12.115, 13.685]` | `[None, None]` | None | **ERR** |
| GDT-HARD-003 | `gemini-3.5-flash-lite` | `direct_vector` | `[12.115, 13.685]` | `[13.82, 16.18]` | 2.495 | **FAIL** |
| GDT-HARD-003 | `gemini-3.5-flash-lite` | `direct_raster` | `[12.115, 13.685]` | `[None, None]` | None | **ERR** |
| GDT-HARD-003 | `gemini-3.5-flash-lite` | `agentic_raster` | `[12.115, 13.685]` | `[None, None]` | None | **ERR** |
| GDT-HARD-003 | `gemini-3.5-flash` | `direct_vector` | `[12.115, 13.685]` | `[None, None]` | None | **ERR** |
| GDT-HARD-003 | `gemini-3.5-flash` | `direct_raster` | `[12.115, 13.685]` | `[None, None]` | None | **ERR** |
| GDT-HARD-003 | `gemini-3.5-flash` | `agentic_raster` | `[12.115, 13.685]` | `[None, None]` | None | **ERR** |
| GDT-HARD-003 | `gemini-3.1-pro-preview` | `direct_vector` | `[12.115, 13.685]` | `[None, None]` | None | **ERR** |
| GDT-HARD-003 | `gemini-3.1-pro-preview` | `direct_raster` | `[12.115, 13.685]` | `[None, None]` | None | **ERR** |
| GDT-HARD-003 | `gemini-3.1-pro-preview` | `agentic_raster` | `[12.115, 13.685]` | `[None, None]` | None | **ERR** |
| GDT-HARD-004 | `gemma-4-31b-it` | `direct_vector` | `[12.130, 14.070]` | `[None, None]` | None | **ERR** |
| GDT-HARD-004 | `gemma-4-31b-it` | `direct_raster` | `[12.130, 14.070]` | `[None, None]` | None | **ERR** |
| GDT-HARD-004 | `gemma-4-31b-it` | `agentic_raster` | `[12.130, 14.070]` | `[None, None]` | None | **ERR** |
| GDT-HARD-004 | `gemini-3.5-flash-lite` | `direct_vector` | `[12.130, 14.070]` | `[13.91, 16.09]` | 2.02 | **FAIL** |
| GDT-HARD-004 | `gemini-3.5-flash-lite` | `direct_raster` | `[12.130, 14.070]` | `[11.23, 14.77]` | 0.9 | **FAIL** |
| GDT-HARD-004 | `gemini-3.5-flash-lite` | `agentic_raster` | `[12.130, 14.070]` | `[12.1, 13.9]` | 0.17 | **FAIL** |
| GDT-HARD-004 | `gemini-3.5-flash` | `direct_vector` | `[12.130, 14.070]` | `[None, None]` | None | **ERR** |
| GDT-HARD-004 | `gemini-3.5-flash` | `direct_raster` | `[12.130, 14.070]` | `[12.15, 14.05]` | 0.02 | **FAIL** |
| GDT-HARD-004 | `gemini-3.5-flash` | `agentic_raster` | `[12.130, 14.070]` | `[None, None]` | None | **ERR** |
| GDT-HARD-004 | `gemini-3.1-pro-preview` | `direct_vector` | `[12.130, 14.070]` | `[None, None]` | None | **ERR** |
| GDT-HARD-004 | `gemini-3.1-pro-preview` | `direct_raster` | `[12.130, 14.070]` | `[None, None]` | None | **ERR** |
| GDT-HARD-004 | `gemini-3.1-pro-preview` | `agentic_raster` | `[12.130, 14.070]` | `[None, None]` | None | **ERR** |
| GDT-HARD-005 | `gemma-4-31b-it` | `direct_vector` | `[9.655, 11.145]` | `[None, None]` | None | **ERR** |
| GDT-HARD-005 | `gemma-4-31b-it` | `direct_raster` | `[9.655, 11.145]` | `[None, None]` | None | **ERR** |
| GDT-HARD-005 | `gemma-4-31b-it` | `agentic_raster` | `[9.655, 11.145]` | `[None, None]` | None | **ERR** |
| GDT-HARD-005 | `gemini-3.5-flash-lite` | `direct_vector` | `[9.655, 11.145]` | `[None, None]` | None | **ERR** |
| GDT-HARD-005 | `gemini-3.5-flash-lite` | `direct_raster` | `[9.655, 11.145]` | `[10.995, 12.505]` | 1.36 | **FAIL** |
| GDT-HARD-005 | `gemini-3.5-flash-lite` | `agentic_raster` | `[9.655, 11.145]` | `[None, None]` | None | **ERR** |
| GDT-HARD-005 | `gemini-3.5-flash` | `direct_vector` | `[9.655, 11.145]` | `[None, None]` | None | **ERR** |
| GDT-HARD-005 | `gemini-3.5-flash` | `direct_raster` | `[9.655, 11.145]` | `[None, None]` | None | **ERR** |
| GDT-HARD-005 | `gemini-3.5-flash` | `agentic_raster` | `[9.655, 11.145]` | `[None, None]` | None | **ERR** |
| GDT-HARD-005 | `gemini-3.1-pro-preview` | `direct_vector` | `[9.655, 11.145]` | `[None, None]` | None | **ERR** |
| GDT-HARD-005 | `gemini-3.1-pro-preview` | `direct_raster` | `[9.655, 11.145]` | `[None, None]` | None | **ERR** |
| GDT-HARD-005 | `gemini-3.1-pro-preview` | `agentic_raster` | `[9.655, 11.145]` | `[None, None]` | None | **ERR** |
