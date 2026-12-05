# Cost of Solving GD&T Problems

Prices: published standard-tier USD per 1M tokens, read 2026-12-05 (`results/cost/prices.json`). Output tokens include hidden reasoning. Tokens and cost: cost study (25 problems: 12 synthetic, 8 NIST, 5 hard assemblies; 1 pass; main-study settings). Accuracy: main study (3 passes) on the same problems and settings. Cost per correct answer = mean cost per run / accuracy.

## 1. Overall (all 25 problems)

| Model | Mode | Runs | Accuracy (main study) | Input tok | Output tok (reasoning) | $ / run | $ / correct answer | Median latency | $ per 1,000 drawings |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `gpt-6.2-sol` | direct | 25 | 100% | 5,858 | 967 (563) | $0.021 | **$0.021** | 8 s | $21 |
| `gpt-6.2-sol` | agentic | 25 | 99% | 16,409 | 4,267 (1,292) | $0.075 | **$0.077** | 53 s | $75 |
| `gpt-6.2-astra` | direct | 25 | 93% | 5,858 | 696 (324) | $0.075 | **$0.080** | 9 s | $75 |
| `gpt-6.2-astra` | agentic | 25 | 100% | 15,408 | 2,781 (420) | $0.235 | **$0.235** | 43 s | $235 |
| `gemini-4-neon` | direct | 25 | 99% | 1,829 | 16,836 (15,979) | $0.258 | **$0.262** | 82 s | $258 |
| `gemini-4-neon` | agentic | 25 | 97% | 13,848 | 36,356 (29,554) | $0.587 | **$0.603** | 183 s | $587 |
| `gemini-4-hydrogen` | direct | 25 | 97% | 1,829 | 9,181 (8,459) | $0.072 | **$0.074** | 21 s | $72 |
| `gemini-4-hydrogen` | agentic | 25 | 93% | 11,064 | 18,747 (13,655) | $0.157 | **$0.168** | 56 s | $157 |
| `claude-opus-5-5` | direct | 25 | 87% | 5,153 | 2,454 | $0.070 | **$0.080** | 16 s | $70 |
| `claude-opus-5-5` | agentic | 25 | 95% | 18,016 | 9,977 | $0.272 | **$0.287** | 62 s | $272 |

## 2. Best value

- **Lowest cost per correct answer:** `gpt-6.2-sol` direct at $0.021 (100% accuracy, $0.021 per run).
- **Not beaten on both accuracy and cost by any other configuration (Pareto front):** `gpt-6.2-sol` direct (100%, $0.021/run)

## 3. Cost per run by problem type (direct mode; accuracy from the main study in brackets)

| Problem type | `gpt-6.2-sol` | `gpt-6.2-astra` | `gemini-4-neon` | `gemini-4-hydrogen` | `claude-opus-5-5` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Cat 1: 1D Linear Coordinate | $0.011 (100%) | $0.044 (100%) | $0.059 (100%) | $0.012 (100%) | $0.038 (100%) |
| Cat 2: Form & Orientation | $0.020 (100%) | $0.072 (67%) | $0.751 (83%) | $0.127 (100%) | $0.073 (67%) |
| Cat 3: Position & Profile (RFS) | $0.014 (100%) | $0.046 (100%) | $0.142 (100%) | $0.032 (100%) | $0.049 (100%) |
| Cat 4: Modifiers (MMC + Float) | $0.013 (100%) | $0.051 (100%) | $0.173 (100%) | $0.046 (100%) | $0.058 (100%) |
| Cat 5: Multi-Part Coupled (5 Traps) | $0.035 (100%) | $0.093 (50%) | $0.475 (100%) | $0.160 (67%) | $0.122 (83%) |
| Cat 6: Adversarial / Invalid | $0.011 (100%) | $0.040 (100%) | $0.036 (100%) | $0.011 (100%) | $0.040 (100%) |
| NIST Real-World (MBE PMI) | $0.022 (100%) | $0.084 (100%) | $0.116 (100%) | $0.030 (100%) | $0.046 (88%) |
| Hard suite (multi-part assemblies) | $0.030 (100%) | $0.101 (100%) | $0.450 (100%) | $0.155 (100%) | $0.122 (73%) |

## 4. What the agentic pipeline costs

| Model | Direct $/run | Agentic $/run | Cost ratio | Accuracy direct → agentic |
| :--- | :---: | :---: | :---: | :---: |
| `gpt-6.2-sol` | $0.021 | $0.075 | 3.5x | 100% → 99% |
| `gpt-6.2-astra` | $0.075 | $0.235 | 3.1x | 93% → 100% |
| `gemini-4-neon` | $0.258 | $0.587 | 2.3x | 99% → 97% |
| `gemini-4-hydrogen` | $0.072 | $0.157 | 2.2x | 97% → 93% |
| `claude-opus-5-5` | $0.070 | $0.272 | 3.9x | 87% → 95% |

## 5. Effort: Claude Opus 5.5 at default (medium) vs high, hard suite, direct, image input

| Effort | Accuracy | $ / run |
| :--- | :---: | :---: |
| medium (default; accuracy from the main study, 3 passes) | 73% | $0.122 |
| high (3 passes) | 93% | $0.162 |

