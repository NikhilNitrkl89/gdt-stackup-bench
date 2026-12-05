# Problem-Level Statistics (benchmark v2)

Unit of analysis is the **problem**: the passes repeat the same problems, so they are not independent samples. Accuracy = mean over problems of the share of passes solved; its 95% CI is a Wilson interval with n = number of problems. Reliable = problems solved in all 3 passes (Wilson CI, n = problems). Paired differences are in percentage points with a 95% bootstrap CI over problems (10,000 resamples) and a two-sided exact sign test over problems whose accuracy differs. API-side errors are excluded; a model that gave no usable answer is scored wrong.

## Experiment B: 12 synthetic problems + NIST production drawings

### Accuracy and reliability

| Model | direct | agentic | direct_text |
| :--- | :---: | :---: | :---: |
| `gpt-6.2-sol` | **100%** (84–100%)<br>reliable 20/20 | **98%** (81–100%)<br>reliable 19/20 | **98%** (81–100%)<br>reliable 19/20 |
| `gpt-6.2-astra` | **92%** (72–98%)<br>reliable 16/20 | **100%** (84–100%)<br>reliable 20/20 | **97%** (79–100%)<br>reliable 19/20 |
| `gemini-4-neon` | **98%** (81–100%)<br>reliable 19/20 | **97%** (79–100%)<br>reliable 19/20 | **97%** (79–100%)<br>reliable 19/20 |
| `gemini-4-hydrogen` | **97%** (79–100%)<br>reliable 18/20 | **93%** (74–99%)<br>reliable 17/20 | **100%** (84–100%)<br>reliable 20/20 |
| `claude-opus-5-5` | **90%** (70–97%)<br>reliable 16/20 | **95%** (76–99%)<br>reliable 19/20 | **93%** (74–99%)<br>reliable 17/20 |
| `claude-sonnet-5-5` | **70%** (48–85%)<br>reliable 13/20 | **77%** (55–90%)<br>reliable 15/20 | **88%** (68–96%)<br>reliable 14/20 |
| `gemini-3.1-pro-preview` | **55%** (34–74%)<br>reliable 11/20 | **77%** (55–90%)<br>reliable 14/20 | **95%** (76–99%)<br>reliable 19/20 |
| `gemini-3.5-flash` | **65%** (43–82%)<br>reliable 11/20 | **68%** (46–84%)<br>reliable 13/20 | **80%** (58–92%)<br>reliable 16/20 |
| `gemma-4-31b-it` | **50%** (30–70%)<br>reliable 10/20 | **50%** (30–70%)<br>reliable 10/20 | **65%** (43–82%)<br>reliable 13/20 |
| `gpt-5.4` | **22%** (9–43%)<br>reliable 4/20 | **22%** (9–43%)<br>reliable 3/20 | **17%** (6–38%)<br>reliable 3/20 |

### Paired comparisons (same model, same problems)

| Model | Comparison | Difference (pts) | 95% CI | Better / worse / tied | Sign test p |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `gpt-6.2-sol` | agentic vs direct | -2 | -5 to +0 | 0 / 1 / 19 | 1.000 |
| `gpt-6.2-sol` | direct_text vs direct | -2 | -5 to +0 | 0 / 1 / 19 | 1.000 |
| `gpt-6.2-astra` | agentic vs direct | +8 | +2 to +17 | 4 / 0 / 16 | 0.125 |
| `gpt-6.2-astra` | direct_text vs direct | +5 | +0 to +10 | 3 / 0 / 17 | 0.250 |
| `gemini-4-neon` | agentic vs direct | -2 | -5 to +0 | 0 / 1 / 19 | 1.000 |
| `gemini-4-neon` | direct_text vs direct | -2 | -5 to +0 | 0 / 1 / 19 | 1.000 |
| `gemini-4-hydrogen` | agentic vs direct | -3 | -10 to +0 | 0 / 1 / 19 | 1.000 |
| `gemini-4-hydrogen` | direct_text vs direct | +3 | +0 to +8 | 2 / 0 / 18 | 0.500 |
| `claude-opus-5-5` | agentic vs direct | +5 | +0 to +10 | 3 / 0 / 17 | 0.250 |
| `claude-opus-5-5` | direct_text vs direct | +3 | -7 to +17 | 2 / 2 / 16 | 1.000 |
| `claude-sonnet-5-5` | agentic vs direct | +7 | +0 to +17 | 2 / 0 / 18 | 0.500 |
| `claude-sonnet-5-5` | direct_text vs direct | +18 | +2 to +37 | 6 / 2 / 12 | 0.289 |
| `gemini-3.1-pro-preview` | agentic vs direct | +22 | +5 to +40 | 5 / 0 / 15 | 0.062 |
| `gemini-3.1-pro-preview` | direct_text vs direct | +40 | +15 to +65 | 9 / 1 / 10 | 0.021 |
| `gemini-3.5-flash` | agentic vs direct | +3 | +0 to +8 | 2 / 0 / 18 | 0.500 |
| `gemini-3.5-flash` | direct_text vs direct | +15 | +3 to +30 | 5 / 0 / 15 | 0.062 |
| `gemma-4-31b-it` | agentic vs direct | +0 | -20 to +20 | 2 / 2 / 16 | 1.000 |
| `gemma-4-31b-it` | direct_text vs direct | +15 | +0 to +30 | 3 / 0 / 17 | 0.250 |
| `gpt-5.4` | agentic vs direct | -0 | -10 to +8 | 3 / 2 / 15 | 1.000 |
| `gpt-5.4` | direct_text vs direct | -5 | -23 to +12 | 2 / 3 / 15 | 1.000 |

### Generational trend (direct, same problems)

| Newer vs earlier | Difference (pts) | 95% CI | Better / worse / tied | Sign test p |
| :--- | :---: | :---: | :---: | :---: |
| `gpt-6.2-sol` vs `gpt-5.4` | +78 | +60 to +95 | 16 / 0 / 4 | 0.000 |
| `gpt-6.2-astra` vs `gpt-5.4` | +70 | +52 to +87 | 16 / 0 / 4 | 0.000 |
| `gemini-4-neon` vs `gemini-3.1-pro-preview` | +43 | +23 to +65 | 9 / 0 / 11 | 0.004 |
| `gemini-4-hydrogen` vs `gemini-3.1-pro-preview` | +42 | +22 to +62 | 9 / 0 / 11 | 0.004 |
| `gemini-4-neon` vs `gemini-3.5-flash` | +33 | +15 to +52 | 9 / 0 / 11 | 0.004 |
| `gemini-4-hydrogen` vs `gemini-3.5-flash` | +32 | +15 to +50 | 9 / 0 / 11 | 0.004 |

### Reading vs reasoning (direct image vs direct_text, same problems)

Errors explained by reading = share of image-input errors that disappear when the drawing is given as text. The remaining errors are reasoning errors (they persist with a perfect reading).

| Model | Image accuracy | Text accuracy | Errors explained by reading | Problems fixed / broken by text |
| :--- | :---: | :---: | :---: | :---: |
| `gpt-6.2-sol` | 100% | 98% | – (no image errors) | 0 / 1 |
| `gpt-6.2-astra` | 92% | 97% | 60% | 3 / 0 |
| `gemini-4-neon` | 98% | 97% | -100% | 0 / 1 |
| `gemini-4-hydrogen` | 97% | 100% | 100% | 2 / 0 |
| `claude-opus-5-5` | 90% | 93% | 33% | 2 / 2 |
| `claude-sonnet-5-5` | 70% | 88% | 61% | 6 / 2 |
| `gemini-3.1-pro-preview` | 55% | 95% | 89% | 9 / 1 |
| `gemini-3.5-flash` | 65% | 80% | 43% | 5 / 0 |
| `gemma-4-31b-it` | 50% | 65% | 30% | 3 / 0 |
| `gpt-5.4` | 22% | 17% | -6% | 2 / 3 |

### Sensitivity: perpendicularity added on top of the size limits

Problems with an absorbed perpendicularity: CAT2-01, CAT2-02, CAT5-01, CAT5-02. The answer key bounds the face by the size limits; the alternative reading adds the perpendicularity tolerance to both limits. Accuracy over all problems, main key → either key accepted:

| Model | direct | agentic | direct_text |
| :--- | :---: | :---: | :---: |
| `gpt-6.2-sol` | 100% → 100% | 98% → 98% | 98% → 98% |
| `gpt-6.2-astra` | 92% → 100% | 100% → 100% | 97% → 100% |
| `gemini-4-neon` | 98% → 100% | 97% → 100% | 97% → 98% |
| `gemini-4-hydrogen` | 97% → 97% | 93% → 93% | 100% → 100% |
| `claude-opus-5-5` | 90% → 93% | 95% → 95% | 93% → 98% |
| `claude-sonnet-5-5` | 70% → 75% | 77% → 83% | 88% → 93% |
| `gemini-3.1-pro-preview` | 55% → 63% | 77% → 78% | 95% → 95% |
| `gemini-3.5-flash` | 65% → 77% | 68% → 80% | 80% → 93% |
| `gemma-4-31b-it` | 50% → 50% | 50% → 50% | 65% → 70% |
| `gpt-5.4` | 22% → 22% | 22% → 22% | 17% → 17% |

### Item difficulty (direct; share of passes solved per model)

| Problem | `gpt-6.2-sol` | `gpt-6.2-astra` | `gemini-4-neon` | `gemini-4-hydrogen` | `claude-opus-5-5` | `claude-sonnet-5-5` | `gemini-3.1-pro-preview` | `gemini-3.5-flash` | `gemma-4-31b-it` | `gpt-5.4` | Mean |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| CAT1-01 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 100% |
| CAT1-02 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 100% |
| CAT2-01 | 3/3 | 2/3 | 3/3 | 3/3 | 2/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 43% |
| CAT2-02 | 3/3 | 2/3 | 2/3 | 3/3 | 2/3 | 1/3 | 0/3 | 0/3 | 0/3 | 0/3 | 43% |
| CAT3-01 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 0/3 | 3/3 | 0/3 | 0/3 | 70% |
| CAT3-02 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 0/3 | 3/3 | 0/3 | 0/3 | 70% |
| CAT4-01 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 2/3 | 3/3 | 0/3 | 87% |
| CAT4-02 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 0/3 | 90% |
| CAT5-01 | 3/3 | 2/3 | 3/3 | 2/3 | 2/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 40% |
| CAT5-02 | 3/3 | 1/3 | 3/3 | 2/3 | 3/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 40% |
| CAT6-01 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 100% |
| CAT6-02 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 100% |
| NIST-CTC-02 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 0/3 | 0/3 | 0/3 | 0/3 | 60% |
| NIST-CTC-03 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1/3 | 93% |
| NIST-CTC-04 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 0/3 | 0/3 | 80% |
| NIST-FTC-06 | 3/3 | 3/3 | 3/3 | 3/3 | 0/3 | 0/3 | 3/3 | 2/3 | 3/3 | 0/3 | 67% |
| NIST-FTC-06B | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 0/3 | 90% |
| NIST-FTC-07 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 0/3 | 0/3 | 80% |
| NIST-FTC-09 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1/3 | 0/3 | 2/3 | 3/3 | 0/3 | 70% |
| NIST-FTC-10 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1/3 | 0/3 | 0/3 | 0/3 | 0/3 | 53% |

## Hard suite: 5 multi-part assemblies

### Accuracy and reliability

| Model | direct_vector | direct_raster | agentic_raster | direct_text |
| :--- | :---: | :---: | :---: | :---: |
| `gpt-6.2-sol` | **93%** (50–100%)<br>reliable 4/5 | **100%** (57–100%)<br>reliable 5/5 | **100%** (57–100%)<br>reliable 5/5 | **93%** (50–100%)<br>reliable 4/5 |
| `gpt-6.2-astra` | **100%** (57–100%)<br>reliable 5/5 | **100%** (57–100%)<br>reliable 5/5 | **100%** (57–100%)<br>reliable 5/5 | **93%** (50–100%)<br>reliable 4/5 |
| `gemini-4-neon` | **100%** (57–100%)<br>reliable 5/5 | **100%** (57–100%)<br>reliable 5/5 | **100%** (57–100%)<br>reliable 5/5 | **100%** (57–100%)<br>reliable 5/5 |
| `gemini-4-hydrogen` | **100%** (57–100%)<br>reliable 5/5 | **100%** (57–100%)<br>reliable 5/5 | **93%** (50–100%)<br>reliable 4/5 | **100%** (57–100%)<br>reliable 5/5 |
| `claude-opus-5-5` | **87%** (43–98%)<br>reliable 3/5 | **73%** (32–94%)<br>reliable 2/5 | **93%** (50–100%)<br>reliable 4/5 | **100%** (57–100%)<br>reliable 5/5 |
| `claude-sonnet-5-5` | **53%** (19–85%)<br>reliable 1/5 | **0%** (0–43%)<br>reliable 0/5 | **40%** (12–77%)<br>reliable 1/5 | **67%** (28–91%)<br>reliable 2/5 |
| `gemini-3.1-pro-preview` | **73%** (32–94%)<br>reliable 3/5 | **7%** (0–50%)<br>reliable 0/5 | **40%** (12–77%)<br>reliable 1/5 | **80%** (38–96%)<br>reliable 4/5 |
| `gemini-3.5-flash` | **0%** (0–43%)<br>reliable 0/5 | **0%** (0–43%)<br>reliable 0/5 | **0%** (0–43%)<br>reliable 0/5 | **0%** (0–43%)<br>reliable 0/5 |
| `gemma-4-31b-it` | **0%** (0–43%)<br>reliable 0/5 | **0%** (0–43%)<br>reliable 0/5 | **0%** (0–43%)<br>reliable 0/5 | **0%** (0–43%)<br>reliable 0/5 |
| `gpt-5.4` | **0%** (0–43%)<br>reliable 0/5 | **0%** (0–43%)<br>reliable 0/5 | **0%** (0–43%)<br>reliable 0/5 | **0%** (0–43%)<br>reliable 0/5 |

### Paired comparisons (same model, same problems)

| Model | Comparison | Difference (pts) | 95% CI | Better / worse / tied | Sign test p |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `gpt-6.2-sol` | direct_vector vs direct_raster | -7 | -20 to +0 | 0 / 1 / 4 | 1.000 |
| `gpt-6.2-sol` | agentic_raster vs direct_raster | +0 | +0 to +0 | 0 / 0 / 5 | 1.000 |
| `gpt-6.2-sol` | direct_text vs direct_raster | -7 | -20 to +0 | 0 / 1 / 4 | 1.000 |
| `gpt-6.2-astra` | direct_vector vs direct_raster | +0 | +0 to +0 | 0 / 0 / 5 | 1.000 |
| `gpt-6.2-astra` | agentic_raster vs direct_raster | +0 | +0 to +0 | 0 / 0 / 5 | 1.000 |
| `gpt-6.2-astra` | direct_text vs direct_raster | -7 | -20 to +0 | 0 / 1 / 4 | 1.000 |
| `gemini-4-neon` | direct_vector vs direct_raster | +0 | +0 to +0 | 0 / 0 / 5 | 1.000 |
| `gemini-4-neon` | agentic_raster vs direct_raster | +0 | +0 to +0 | 0 / 0 / 5 | 1.000 |
| `gemini-4-neon` | direct_text vs direct_raster | +0 | +0 to +0 | 0 / 0 / 5 | 1.000 |
| `gemini-4-hydrogen` | direct_vector vs direct_raster | +0 | +0 to +0 | 0 / 0 / 5 | 1.000 |
| `gemini-4-hydrogen` | agentic_raster vs direct_raster | -7 | -20 to +0 | 0 / 1 / 4 | 1.000 |
| `gemini-4-hydrogen` | direct_text vs direct_raster | +0 | +0 to +0 | 0 / 0 / 5 | 1.000 |
| `claude-opus-5-5` | direct_vector vs direct_raster | +13 | +0 to +40 | 1 / 0 / 4 | 1.000 |
| `claude-opus-5-5` | agentic_raster vs direct_raster | +20 | +0 to +47 | 2 / 0 / 3 | 0.500 |
| `claude-opus-5-5` | direct_text vs direct_raster | +27 | +7 to +47 | 3 / 0 / 2 | 0.250 |
| `claude-sonnet-5-5` | direct_vector vs direct_raster | +53 | +20 to +80 | 4 / 0 / 1 | 0.125 |
| `claude-sonnet-5-5` | agentic_raster vs direct_raster | +40 | +13 to +73 | 4 / 0 / 1 | 0.125 |
| `claude-sonnet-5-5` | direct_text vs direct_raster | +67 | +40 to +93 | 5 / 0 / 0 | 0.062 |
| `gemini-3.1-pro-preview` | direct_vector vs direct_raster | +67 | +40 to +93 | 5 / 0 / 0 | 0.062 |
| `gemini-3.1-pro-preview` | agentic_raster vs direct_raster | +33 | +7 to +67 | 3 / 0 / 2 | 0.250 |
| `gemini-3.1-pro-preview` | direct_text vs direct_raster | +73 | +20 to +100 | 4 / 1 / 0 | 0.375 |
| `gemini-3.5-flash` | direct_vector vs direct_raster | +0 | +0 to +0 | 0 / 0 / 5 | 1.000 |
| `gemini-3.5-flash` | agentic_raster vs direct_raster | +0 | +0 to +0 | 0 / 0 / 5 | 1.000 |
| `gemini-3.5-flash` | direct_text vs direct_raster | +0 | +0 to +0 | 0 / 0 / 5 | 1.000 |
| `gemma-4-31b-it` | direct_vector vs direct_raster | +0 | +0 to +0 | 0 / 0 / 5 | 1.000 |
| `gemma-4-31b-it` | agentic_raster vs direct_raster | +0 | +0 to +0 | 0 / 0 / 5 | 1.000 |
| `gemma-4-31b-it` | direct_text vs direct_raster | +0 | +0 to +0 | 0 / 0 / 5 | 1.000 |
| `gpt-5.4` | direct_vector vs direct_raster | +0 | +0 to +0 | 0 / 0 / 5 | 1.000 |
| `gpt-5.4` | agentic_raster vs direct_raster | +0 | +0 to +0 | 0 / 0 / 5 | 1.000 |
| `gpt-5.4` | direct_text vs direct_raster | +0 | +0 to +0 | 0 / 0 / 5 | 1.000 |

### Generational trend (direct_raster, same problems)

| Newer vs earlier | Difference (pts) | 95% CI | Better / worse / tied | Sign test p |
| :--- | :---: | :---: | :---: | :---: |
| `gpt-6.2-sol` vs `gpt-5.4` | +100 | +100 to +100 | 5 / 0 / 0 | 0.062 |
| `gpt-6.2-astra` vs `gpt-5.4` | +100 | +100 to +100 | 5 / 0 / 0 | 0.062 |
| `gemini-4-neon` vs `gemini-3.1-pro-preview` | +93 | +80 to +100 | 5 / 0 / 0 | 0.062 |
| `gemini-4-hydrogen` vs `gemini-3.1-pro-preview` | +93 | +80 to +100 | 5 / 0 / 0 | 0.062 |
| `gemini-4-neon` vs `gemini-3.5-flash` | +100 | +100 to +100 | 5 / 0 / 0 | 0.062 |
| `gemini-4-hydrogen` vs `gemini-3.5-flash` | +100 | +100 to +100 | 5 / 0 / 0 | 0.062 |

### Reading vs reasoning (direct_raster image vs direct_text, same problems)

Errors explained by reading = share of image-input errors that disappear when the drawing is given as text. The remaining errors are reasoning errors (they persist with a perfect reading).

| Model | Image accuracy | Text accuracy | Errors explained by reading | Problems fixed / broken by text |
| :--- | :---: | :---: | :---: | :---: |
| `gpt-6.2-sol` | 100% | 93% | – (no image errors) | 0 / 1 |
| `gpt-6.2-astra` | 100% | 93% | – (no image errors) | 0 / 1 |
| `gemini-4-neon` | 100% | 100% | – (no image errors) | 0 / 0 |
| `gemini-4-hydrogen` | 100% | 100% | – (no image errors) | 0 / 0 |
| `claude-opus-5-5` | 73% | 100% | 100% | 3 / 0 |
| `claude-sonnet-5-5` | 0% | 67% | 67% | 5 / 0 |
| `gemini-3.1-pro-preview` | 7% | 80% | 79% | 4 / 1 |
| `gemini-3.5-flash` | 0% | 0% | 0% | 0 / 0 |
| `gemma-4-31b-it` | 0% | 0% | 0% | 0 / 0 |
| `gpt-5.4` | 0% | 0% | 0% | 0 / 0 |

### Sensitivity: perpendicularity added on top of the size limits

Problems with an absorbed perpendicularity: GDT-HARD-001, GDT-HARD-002, GDT-HARD-003, GDT-HARD-004, GDT-HARD-005. The answer key bounds the face by the size limits; the alternative reading adds the perpendicularity tolerance to both limits. Accuracy over all problems, main key → either key accepted:

| Model | direct_vector | direct_raster | agentic_raster | direct_text |
| :--- | :---: | :---: | :---: | :---: |
| `gpt-6.2-sol` | 93% → 93% | 100% → 100% | 100% → 100% | 93% → 93% |
| `gpt-6.2-astra` | 100% → 100% | 100% → 100% | 100% → 100% | 93% → 93% |
| `gemini-4-neon` | 100% → 100% | 100% → 100% | 100% → 100% | 100% → 100% |
| `gemini-4-hydrogen` | 100% → 100% | 100% → 100% | 93% → 93% | 100% → 100% |
| `claude-opus-5-5` | 87% → 87% | 73% → 73% | 93% → 100% | 100% → 100% |
| `claude-sonnet-5-5` | 53% → 53% | 0% → 0% | 40% → 40% | 67% → 67% |
| `gemini-3.1-pro-preview` | 73% → 73% | 7% → 27% | 40% → 53% | 80% → 80% |
| `gemini-3.5-flash` | 0% → 7% | 0% → 0% | 0% → 13% | 0% → 40% |
| `gemma-4-31b-it` | 0% → 0% | 0% → 0% | 0% → 0% | 0% → 0% |
| `gpt-5.4` | 0% → 0% | 0% → 0% | 0% → 0% | 0% → 0% |

### Item difficulty (direct_raster; share of passes solved per model)

| Problem | `gpt-6.2-sol` | `gpt-6.2-astra` | `gemini-4-neon` | `gemini-4-hydrogen` | `claude-opus-5-5` | `claude-sonnet-5-5` | `gemini-3.1-pro-preview` | `gemini-3.5-flash` | `gemma-4-31b-it` | `gpt-5.4` | Mean |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| GDT-HARD-001 | 3/3 | 3/3 | 3/3 | 3/3 | 2/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 47% |
| GDT-HARD-002 | 3/3 | 3/3 | 3/3 | 3/3 | 1/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 43% |
| GDT-HARD-003 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 50% |
| GDT-HARD-004 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 0/3 | 1/3 | 0/3 | 0/3 | 0/3 | 53% |
| GDT-HARD-005 | 3/3 | 3/3 | 3/3 | 3/3 | 2/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 47% |

## Problem variants: 130 problems from the original designs (generate_variants.py)

### Accuracy and reliability

| Model | direct | agentic |
| :--- | :---: | :---: |
| `gpt-6.2-sol` | **99%** (95–100%)<br>reliable 0/0 (110 runs) | **99%** (95–100%)<br>reliable 0/0 (110 runs) |
| `gpt-6.2-astra` | **85%** (76–91%)<br>reliable 0/0 (93 runs) | **100%** (96–100%)<br>reliable 0/0 (92 runs) |
| `gemini-4-neon` | **94%** (84–98%)<br>reliable 0/0 (51 runs) | **89%** (77–95%)<br>reliable 0/0 (46 runs) |
| `gemini-4-hydrogen` | **100%** (87–100%)<br>reliable 0/0 (26 runs) | **100%** (87–100%)<br>reliable 0/0 (26 runs) |
| `claude-opus-5-5` | **77%** (69–84%)<br>reliable 0/0 (110 runs) | **96%** (91–99%)<br>reliable 0/0 (110 runs) |
| `claude-sonnet-5-5` | **85%** (76–92%)<br>reliable 0/0 (75 runs) | **86%** (77–92%)<br>reliable 0/0 (73 runs) |
| `gemini-3.1-pro-preview` | **61%** (47–73%)<br>reliable 0/0 (51 runs) | **63%** (49–75%)<br>reliable 0/0 (46 runs) |
| `gemini-3.5-flash` | **71%** (51–85%)<br>reliable 0/0 (24 runs) | **71%** (51–85%)<br>reliable 0/0 (24 runs) |
| `gemma-4-31b-it` | **71%** (51–85%)<br>reliable 0/0 (24 runs) | **70%** (49–84%)<br>reliable 0/0 (23 runs) |
| `gpt-5.4` | **21%** (14–30%)<br>reliable 0/0 (92 runs) | **34%** (25–44%)<br>reliable 0/0 (92 runs) |

### Paired comparisons (same model, same problems)

| Model | Comparison | Difference (pts) | 95% CI | Better / worse / tied | Sign test p |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `gpt-6.2-sol` | agentic vs direct | +0 | -3 to +3 | 1 / 1 / 108 | 1.000 |
| `gpt-6.2-astra` | agentic vs direct | +14 | +8 to +22 | 13 / 0 / 79 | 0.000 |
| `gemini-4-neon` | agentic vs direct | -4 | -13 to +4 | 1 / 3 / 42 | 0.625 |
| `gemini-4-hydrogen` | agentic vs direct | +0 | +0 to +0 | 0 / 0 / 26 | 1.000 |
| `claude-opus-5-5` | agentic vs direct | +19 | +12 to +27 | 22 / 1 / 87 | 0.000 |
| `claude-sonnet-5-5` | agentic vs direct | +1 | -5 to +8 | 4 / 3 / 66 | 1.000 |
| `gemini-3.1-pro-preview` | agentic vs direct | +0 | -15 to +15 | 6 / 6 / 34 | 1.000 |
| `gemini-3.5-flash` | agentic vs direct | +0 | +0 to +0 | 0 / 0 / 24 | 1.000 |
| `gemma-4-31b-it` | agentic vs direct | +0 | +0 to +0 | 0 / 0 / 22 | 1.000 |
| `gpt-5.4` | agentic vs direct | +13 | +7 to +21 | 12 / 0 / 80 | 0.000 |

### Generational trend (direct, same problems)

| Newer vs earlier | Difference (pts) | 95% CI | Better / worse / tied | Sign test p |
| :--- | :---: | :---: | :---: | :---: |
| `gpt-6.2-sol` vs `gpt-5.4` | +78 | +70 to +86 | 72 / 0 / 20 | 0.000 |
| `gpt-6.2-astra` vs `gpt-5.4` | +65 | +55 to +75 | 60 / 0 / 32 | 0.000 |
| `gemini-4-neon` vs `gemini-3.1-pro-preview` | +33 | +20 to +47 | 18 / 1 / 32 | 0.000 |
| `gemini-4-hydrogen` vs `gemini-3.1-pro-preview` | +12 | +0 to +27 | 3 / 0 / 23 | 0.250 |
| `gemini-4-neon` vs `gemini-3.5-flash` | +25 | +8 to +42 | 6 / 0 / 18 | 0.031 |
| `gemini-4-hydrogen` vs `gemini-3.5-flash` | +29 | +12 to +46 | 7 / 0 / 17 | 0.016 |

### Sensitivity: perpendicularity added on top of the size limits

Problems with an absorbed perpendicularity: V-CAT2-01, V-CAT2-02, V-CAT2-03, V-CAT2-04, V-CAT2-05, V-CAT2-06, V-CAT2-07, V-CAT2-08, V-CAT2-09, V-CAT2-10, V-CAT2-11, V-CAT2-12, V-CAT2-13, V-CAT2-14, V-CAT2-15, V-CAT2-16, V-CAT2-17, V-CAT2-18, V-CAT2-19, V-CAT2-20, V-CAT5-01, V-CAT5-02, V-CAT5-03, V-CAT5-04, V-CAT5-05, V-CAT5-06, V-CAT5-07, V-CAT5-08, V-CAT5-09, V-CAT5-10, V-CAT5-11, V-CAT5-12, V-CAT5-13, V-CAT5-14, V-CAT5-15, V-CAT5-16, V-CAT5-17, V-CAT5-18, V-CAT5-19, V-CAT5-20, V-CAT5-21, V-CAT5-22, V-CAT5-23, V-CAT5-24, V-CAT5-25, V-CAT5-26, V-CAT5-27, V-CAT5-28, V-CAT5-29, V-CAT5-30. The answer key bounds the face by the size limits; the alternative reading adds the perpendicularity tolerance to both limits. Accuracy over all problems, main key → either key accepted:

| Model | direct | agentic |
| :--- | :---: | :---: |
| `gpt-6.2-sol` | 99% → 99% | 99% → 99% |
| `gpt-6.2-astra` | 85% → 100% | 100% → 100% |
| `gemini-4-neon` | 94% → 100% | 89% → 100% |
| `gemini-4-hydrogen` | 100% → 100% | 100% → 100% |
| `claude-opus-5-5` | 77% → 93% | 96% → 99% |
| `claude-sonnet-5-5` | 85% → 97% | 86% → 99% |
| `gemini-3.1-pro-preview` | 61% → 73% | 63% → 76% |
| `gemini-3.5-flash` | 71% → 100% | 71% → 100% |
| `gemma-4-31b-it` | 71% → 88% | 70% → 74% |
| `gpt-5.4` | 21% → 21% | 34% → 34% |

### Accuracy by design (direct; mean over that design's variants, and the share of its variants solved in every pass)

| Design | `gpt-6.2-sol` | `gpt-6.2-astra` | `gemini-4-neon` | `gemini-4-hydrogen` | `claude-opus-5-5` | `claude-sonnet-5-5` | `gemini-3.1-pro-preview` | `gemini-3.5-flash` | `gemma-4-31b-it` | `gpt-5.4` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| V-CAT1 | 100% (20/20 reliable) | 100% (20/20 reliable) | 100% (18/18 reliable) | 100% (18/18 reliable) | 100% (20/20 reliable) | 100% (20/20 reliable) | 100% (18/18 reliable) | 100% (17/17 reliable) | 100% (17/17 reliable) | 95% (19/20 reliable) |
| V-CAT2 | 95% (19/20 reliable) | 80% (16/20 reliable) | 85% (17/20 reliable) | 100% (8/8 reliable) | 25% (5/20 reliable) | 45% (9/20 reliable) | 60% (12/20 reliable) | 0% (0/7 reliable) | 0% (0/7 reliable) | 0% (0/20 reliable) |
| V-CAT3 | 100% (20/20 reliable) | 100% (20/20 reliable) | 100% (13/13 reliable) | – | 100% (20/20 reliable) | 100% (20/20 reliable) | 8% (1/13 reliable) | – | – | 0% (0/20 reliable) |
| V-CAT4 | 100% (20/20 reliable) | 100% (20/20 reliable) | – | – | 100% (20/20 reliable) | 100% (15/15 reliable) | – | – | – | 0% (0/20 reliable) |
| V-CAT5 | 100% (30/30 reliable) | 23% (3/13 reliable) | – | – | 67% (20/30 reliable) | – | – | – | – | 0% (0/12 reliable) |

## Image-quality stress test (12 synthetic drawings, direct mode)

Clean = Experiment B's 2x render. Scan = ~150 dpi, grayscale, blur, noise, 0.8-1.5 deg skew, JPEG 60. Poor copy = ~100 dpi, more blur and noise, speckle, 2-3 deg skew, uneven exposure, JPEG 35 (degrade_drawings.py). Same prompts and answer keys; differences are paired by problem.

| Model | Clean | Scan | Poor copy | Scan vs clean (pts, 95% CI, p) | Poor vs clean (pts, 95% CI, p) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `gpt-6.2-sol` | **100%** (76–100%)<br>reliable 12/12 | **100%** (76–100%)<br>reliable 12/12 | **86%** (58–97%)<br>reliable 10/12 | +0 (+0 to +0), p=1.000 | -14 (-33 to +0), p=0.500 |
| `gpt-6.2-astra` | **86%** (58–97%)<br>reliable 8/12 | **92%** (65–99%)<br>reliable 10/12 | **81%** (52–94%)<br>reliable 9/12 | +6 (+0 to +14), p=0.500 | -6 (-19 to +6), p=1.000 |
| `gemini-4-neon` | **97%** (72–100%)<br>reliable 11/12 | **100%** (76–100%)<br>reliable 12/12 | **97%** (72–100%)<br>reliable 11/12 | +3 (+0 to +8), p=1.000 | +0 (+0 to +0), p=1.000 |
| `gemini-4-hydrogen` | **94%** (68–99%)<br>reliable 10/12 | **94%** (68–99%)<br>reliable 11/12 | **94%** (68–99%)<br>reliable 11/12 | +0 (-8 to +8), p=1.000 | +0 (-8 to +8), p=1.000 |

