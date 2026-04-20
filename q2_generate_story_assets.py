from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

# -----------------------------
# Paths
# -----------------------------
BASE = Path('/Users/JerryXu/Documents/Info Visual/Assignment6')
DATA_PATH = BASE / 'data' / 'healthcare_stroke_data.csv'
OUT_DIR = BASE / 'q2_output'
OUT_DIR.mkdir(exist_ok=True)

# -----------------------------
# Load data
# -----------------------------
df = pd.read_csv(DATA_PATH)

overall_rate = df['stroke'].mean() * 100
n_total = len(df)
stroke_n = int(df['stroke'].sum())

# -----------------------------
# Chart 1: Setup (Age gradient)
# -----------------------------
age_bins = [0, 20, 40, 60, 80, 120]
age_labels = ['0-19', '20-39', '40-59', '60-79', '80+']
df['age_group'] = pd.cut(df['age'], bins=age_bins, labels=age_labels, right=False)
age_tbl = (
    df.groupby('age_group', observed=True)['stroke']
      .agg(count='count', strokes='sum', rate='mean')
      .reset_index()
)
age_tbl['rate_pct'] = age_tbl['rate'] * 100

fig, ax = plt.subplots(figsize=(12, 7), dpi=150)
colors = ['#b3d9ff', '#8fc8ff', '#66b3ff', '#2d87c8', '#0f4f8a']
bars = ax.bar(age_tbl['age_group'].astype(str), age_tbl['rate_pct'], color=colors, edgecolor='white', linewidth=1.2)
ax.axhline(overall_rate, color='#c94c4c', linestyle='--', linewidth=2, label=f'Overall stroke rate: {overall_rate:.2f}%')

for bar, (_, row) in zip(bars, age_tbl.iterrows()):
    ax.text(
        bar.get_x() + bar.get_width()/2,
        bar.get_height() + 0.55,
        f"{row['rate_pct']:.1f}%\n(n={int(row['count'])})",
        ha='center',
        va='bottom',
        fontsize=10
    )

ax.set_title('Act 1 (Setup): Stroke Is Rare Overall, But Risk Rises Sharply With Age', fontsize=18, weight='bold', pad=16)
ax.set_ylabel('Stroke Rate (%)', fontsize=12)
ax.set_xlabel('Age Group', fontsize=12)
ax.set_ylim(0, max(age_tbl['rate_pct']) + 4)
ax.grid(axis='y', linestyle=':', alpha=0.35)
ax.legend(frameon=False, loc='upper left')
ax.text(
    0.99,
    0.96,
    f"Dataset: {n_total:,} patients, {stroke_n} strokes",
    transform=ax.transAxes,
    ha='right',
    va='top',
    fontsize=10,
    color='#333333'
)
fig.tight_layout()
chart1 = OUT_DIR / 'chart1_setup_age.png'
fig.savefig(chart1, bbox_inches='tight')
plt.close(fig)

# -----------------------------
# Chart 2: Detail (Comorbidity heatmap)
# -----------------------------
combo = (
    df.groupby(['hypertension', 'heart_disease'])['stroke']
      .agg(count='count', strokes='sum', rate='mean')
      .reset_index()
)
rate_matrix = np.zeros((2, 2))
count_matrix = np.zeros((2, 2), dtype=int)
for _, row in combo.iterrows():
    h = int(row['hypertension'])
    hd = int(row['heart_disease'])
    rate_matrix[h, hd] = row['rate'] * 100
    count_matrix[h, hd] = int(row['count'])

fig, ax = plt.subplots(figsize=(10.5, 7), dpi=150)
im = ax.imshow(rate_matrix, cmap='Reds', vmin=0, vmax=max(22, rate_matrix.max()))

ax.set_xticks([0, 1])
ax.set_xticklabels(['No Heart Disease', 'Heart Disease'])
ax.set_yticks([0, 1])
ax.set_yticklabels(['No Hypertension', 'Hypertension'])

for i in range(2):
    for j in range(2):
        val = rate_matrix[i, j]
        n = count_matrix[i, j]
        txt_color = 'white' if val > 10 else '#222222'
        ax.text(j, i, f"{val:.1f}%\n(n={n})", ha='center', va='center', fontsize=13, weight='bold', color=txt_color)

ax.set_title('Act 2 (Detail): Hypertension + Heart Disease Combination Shows Highest Stroke Risk', fontsize=16, weight='bold', pad=14)
cb = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
cb.set_label('Stroke Rate (%)')
fig.tight_layout()
chart2 = OUT_DIR / 'chart2_detail_comorbidity.png'
fig.savefig(chart2, bbox_inches='tight')
plt.close(fig)

# -----------------------------
# Chart 3: Detail (Glucose quartile + smoking)
# -----------------------------
df['glucose_q'] = pd.qcut(df['avg_glucose_level'], 4, labels=['Q1 (Lowest)', 'Q2', 'Q3', 'Q4 (Highest)'])
glucose_tbl = (
    df.groupby('glucose_q', observed=True)['stroke']
      .agg(count='count', strokes='sum', rate='mean')
      .reset_index()
)
glucose_tbl['rate_pct'] = glucose_tbl['rate'] * 100

smoking_order = ['Unknown', 'never smoked', 'smokes', 'formerly smoked']
smoke_tbl = (
    df.groupby('smoking_status')['stroke']
      .agg(count='count', strokes='sum', rate='mean')
      .reindex(smoking_order)
      .reset_index()
)
smoke_tbl['rate_pct'] = smoke_tbl['rate'] * 100

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6.8), dpi=150)

bars1 = ax1.bar(glucose_tbl['glucose_q'].astype(str), glucose_tbl['rate_pct'], color=['#cce5ff','#99ccff','#66b2ff','#2f80ed'], edgecolor='white')
for b, (_, row) in zip(bars1, glucose_tbl.iterrows()):
    ax1.text(b.get_x()+b.get_width()/2, b.get_height()+0.35, f"{row['rate_pct']:.1f}%", ha='center', va='bottom', fontsize=10)
ax1.set_title('Stroke Rate by Glucose Quartile', fontsize=13, weight='bold')
ax1.set_ylabel('Stroke Rate (%)')
ax1.grid(axis='y', linestyle=':', alpha=0.3)
ax1.set_ylim(0, max(glucose_tbl['rate_pct']) + 2)

bars2 = ax2.barh(smoke_tbl['smoking_status'], smoke_tbl['rate_pct'], color=['#d9d9d9','#bdbdbd','#969696','#737373'])
for b, (_, row) in zip(bars2, smoke_tbl.iterrows()):
    ax2.text(b.get_width()+0.12, b.get_y()+b.get_height()/2, f"{row['rate_pct']:.1f}%", va='center', fontsize=10)
ax2.set_title('Stroke Rate by Smoking Status', fontsize=13, weight='bold')
ax2.set_xlabel('Stroke Rate (%)')
ax2.grid(axis='x', linestyle=':', alpha=0.3)
ax2.set_xlim(0, max(smoke_tbl['rate_pct']) + 2)

fig.suptitle('Act 2 (Detail): High Glucose Is a Stronger Signal Than Smoking in This Dataset', fontsize=16, weight='bold', y=0.98)
fig.tight_layout(rect=[0, 0, 1, 0.94])
chart3 = OUT_DIR / 'chart3_detail_glucose_smoking.png'
fig.savefig(chart3, bbox_inches='tight')
plt.close(fig)

# -----------------------------
# Chart 4: Conclusion (risk accumulation)
# -----------------------------
q75 = df['avg_glucose_level'].quantile(0.75)
df['risk_age60'] = (df['age'] >= 60).astype(int)
df['risk_hypertension'] = df['hypertension'].astype(int)
df['risk_heart_disease'] = df['heart_disease'].astype(int)
df['risk_high_glucose'] = (df['avg_glucose_level'] >= q75).astype(int)

risk_cols = ['risk_age60', 'risk_hypertension', 'risk_heart_disease', 'risk_high_glucose']
df['risk_flags'] = df[risk_cols].sum(axis=1)
risk_tbl = (
    df.groupby('risk_flags')['stroke']
      .agg(count='count', strokes='sum', rate='mean')
      .reset_index()
)
risk_tbl['rate_pct'] = risk_tbl['rate'] * 100

fig, ax = plt.subplots(figsize=(11.5, 7), dpi=150)
bar_colors = ['#d4f4dd', '#9dd9a6', '#5dbb75', '#2f8f53', '#1f6b3d']
bars = ax.bar(risk_tbl['risk_flags'].astype(str), risk_tbl['rate_pct'], color=bar_colors, edgecolor='white', linewidth=1.2)
ax.plot(risk_tbl['risk_flags'].astype(str), risk_tbl['rate_pct'], color='#145a32', linewidth=2.5, marker='o')

for b, (_, row) in zip(bars, risk_tbl.iterrows()):
    ax.text(
        b.get_x() + b.get_width()/2,
        b.get_height() + 0.55,
        f"{row['rate_pct']:.1f}%\n(n={int(row['count'])})",
        ha='center', va='bottom', fontsize=10
    )

ax.set_title('Act 3 (Conclusion): Stroke Risk Rises as Risk Factors Accumulate', fontsize=17, weight='bold', pad=15)
ax.set_xlabel('Number of Present Risk Flags (Age ≥ 60, Hypertension, Heart Disease, High Glucose)', fontsize=11)
ax.set_ylabel('Stroke Rate (%)', fontsize=12)
ax.grid(axis='y', linestyle=':', alpha=0.35)
ax.set_ylim(0, max(risk_tbl['rate_pct']) + 4)

fig.tight_layout()
chart4 = OUT_DIR / 'chart4_conclusion_risk_accumulation.png'
fig.savefig(chart4, bbox_inches='tight')
plt.close(fig)

# -----------------------------
# Notes file (Step 1 + Step 2 summary)
# -----------------------------
notes = f"""# Q2 Storytelling Visualization Redesign (AI-Assisted)

## Step 1 — Data Exploration Summary
- Dataset size: {n_total} patients.
- Stroke prevalence: {stroke_n}/{n_total} = {overall_rate:.2f}%.
- Stroke is not random in this dataset: rates vary strongly by age and comorbidities.

### AI claim checks (cross-checked with data)
1. Claim: "Stroke risk increases sharply with age."
   - Verified: 0-19 group = {age_tbl.loc[age_tbl['age_group']=='0-19','rate_pct'].iloc[0]:.2f}% vs 80+ group = {age_tbl.loc[age_tbl['age_group']=='80+','rate_pct'].iloc[0]:.2f}%.
2. Claim: "Heart disease and hypertension are strongly associated with stroke."
   - Verified: heart_disease=1 rate = {(df[df['heart_disease']==1]['stroke'].mean()*100):.2f}% vs heart_disease=0 rate = {(df[df['heart_disease']==0]['stroke'].mean()*100):.2f}%.
   - Verified: hypertension=1 rate = {(df[df['hypertension']==1]['stroke'].mean()*100):.2f}% vs hypertension=0 rate = {(df[df['hypertension']==0]['stroke'].mean()*100):.2f}%.

## Step 2 — Storytelling Design Discussion Summary
- Data storytelling is more than showing charts; it arranges views in narrative order with a clear message.
- Final three-act scheme:
  1. Setup: age-gradient overview to establish baseline and context.
  2. Detail: comorbidity heatmap plus glucose/smoking comparison to explain mechanisms.
  3. Conclusion: risk accumulation view to summarize practical takeaway.
- Main refinement from initial AI ideas:
  - Replaced complex multivariate plots with clearer rate-based views for a non-medical audience.
  - Added explicit annotation of percentages and sample sizes on every chart.
"""
(OUT_DIR / 'Q2_notes.md').write_text(notes, encoding='utf-8')

# -----------------------------
# PDF deliverable with required two sentences per chart
# -----------------------------
pdf_path = OUT_DIR / 'Q2_storytelling_redesign.pdf'

chart_pages = [
    {
        'title': 'Chart 1 (Act 1: Setup)',
        'img': chart1,
        's1': 'This chart introduces the audience to the baseline pattern: stroke is uncommon overall but rises sharply with age, especially after 60.',
        's2': 'I changed the AI’s initial generic “dataset overview pie chart” into an age-gradient rate chart because age progression communicates risk buildup much more clearly for non-experts.'
    },
    {
        'title': 'Chart 2 (Act 2: Detail)',
        'img': chart2,
        's1': 'This chart shows how two conditions interact: patients with both hypertension and heart disease have the highest observed stroke rate.',
        's2': 'I kept the AI’s heatmap suggestion but improved it by adding exact percentages and sample sizes in each cell so viewers can compare groups without guessing.'
    },
    {
        'title': 'Chart 3 (Act 2: Detail)',
        'img': chart3,
        's1': 'This chart compares two lifestyle/clinical dimensions and shows that higher glucose quartiles are a stronger warning signal than smoking categories in this dataset.',
        's2': 'I changed the AI’s proposed scatterplot into side-by-side aggregated rate charts because categorical bars are easier for a general audience to read and compare quickly.'
    },
    {
        'title': 'Chart 4 (Act 3: Conclusion)',
        'img': chart4,
        's1': 'This final chart summarizes the story: stroke probability increases as more risk flags are present, giving a concise takeaway for public-health messaging.',
        's2': 'I kept the AI’s “risk accumulation” concept and added explicit factor definitions (age 60+, hypertension, heart disease, high glucose) to make the conclusion actionable.'
    },
]

with PdfPages(pdf_path) as pdf:
    # Optional cover page with context
    fig = plt.figure(figsize=(11.69, 8.27), dpi=150)
    ax = fig.add_axes([0.05, 0.05, 0.9, 0.9])
    ax.axis('off')
    cover_text = (
        'Q2 Storytelling Visualization Redesign (AI-Assisted)\n\n'
        'Dataset: healthcare_stroke_data.csv (N=5,110)\n'
        f'Stroke prevalence: {stroke_n}/{n_total} = {overall_rate:.2f}%\n\n'
        'Three-Act Narrative:\n'
        'Act 1: Setup/background (age-based overview)\n'
        'Act 2: Detailed views (comorbidity and glucose/smoking patterns)\n'
        'Act 3: Conclusion (risk accumulation summary)\n\n'
        'The following pages provide each chart screenshot in narrative order,\n'
        'with two required sentences per chart.'
    )
    ax.text(0.0, 0.95, cover_text, va='top', fontsize=16)
    pdf.savefig(fig)
    plt.close(fig)

    for page in chart_pages:
        fig = plt.figure(figsize=(11.69, 8.27), dpi=150)

        ax_title = fig.add_axes([0.05, 0.92, 0.9, 0.06])
        ax_title.axis('off')
        ax_title.text(0.0, 0.4, page['title'], fontsize=17, weight='bold', va='center')

        ax_img = fig.add_axes([0.05, 0.22, 0.9, 0.68])
        ax_img.axis('off')
        img = plt.imread(page['img'])
        ax_img.imshow(img)
        ax_img.set_aspect('auto')

        ax_text = fig.add_axes([0.05, 0.05, 0.9, 0.14])
        ax_text.axis('off')
        ax_text.text(0.0, 0.70, f"(a) {page['s1']}", fontsize=11, wrap=True)
        ax_text.text(0.0, 0.15, f"(b) {page['s2']}", fontsize=11, wrap=True)

        pdf.savefig(fig)
        plt.close(fig)

print(f'Generated: {pdf_path}')
for p in [chart1, chart2, chart3, chart4, OUT_DIR / 'Q2_notes.md', pdf_path]:
    print(p)
