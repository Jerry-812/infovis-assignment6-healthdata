# Q2 Storytelling Visualization Redesign (AI-Assisted)

## Step 1 — Data Exploration Summary
- Dataset size: 5110 patients.
- Stroke prevalence: 249/5110 = 4.87%.
- Stroke is not random in this dataset: rates vary strongly by age and comorbidities.

### AI claim checks (cross-checked with data)
1. Claim: "Stroke risk increases sharply with age."
   - Verified: 0-19 group = 0.21% vs 80+ group = 21.51%.
2. Claim: "Heart disease and hypertension are strongly associated with stroke."
   - Verified: heart_disease=1 rate = 17.03% vs heart_disease=0 rate = 4.18%.
   - Verified: hypertension=1 rate = 13.25% vs hypertension=0 rate = 3.97%.

## Step 2 — Storytelling Design Discussion Summary
- Data storytelling is more than showing charts; it arranges views in narrative order with a clear message.
- Final three-act scheme:
  1. Setup: age-gradient overview to establish baseline and context.
  2. Detail: comorbidity heatmap plus glucose/smoking comparison to explain mechanisms.
  3. Conclusion: risk accumulation view to summarize practical takeaway.
- Main refinement from initial AI ideas:
  - Replaced complex multivariate plots with clearer rate-based views for a non-medical audience.
  - Added explicit annotation of percentages and sample sizes on every chart.
