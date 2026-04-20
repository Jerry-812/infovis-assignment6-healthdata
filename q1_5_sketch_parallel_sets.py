import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, PathPatch
from matplotlib.path import Path

fig, ax = plt.subplots(figsize=(12, 7), dpi=150)
ax.set_xlim(0, 12)
ax.set_ylim(0, 7)
ax.axis('off')

# Title
ax.text(0.3, 6.6, 'Q1.5 Sketch: Parallel Sets Overview for Healthcare Data', fontsize=14, weight='bold')
ax.text(0.3, 6.25, 'Flow width encodes patient count; color encodes stroke outcome', fontsize=10)

columns = [
    ('Gender', 0.8, [('Male', 4.5, 1.0), ('Female', 2.9, 1.2), ('Other', 2.2, 0.35)]),
    ('Hypertension', 3.0, [('No', 4.0, 1.7), ('Yes', 2.4, 1.1)]),
    ('Heart Disease', 5.2, [('No', 4.1, 1.6), ('Yes', 2.4, 1.1)]),
    ('Ever Married', 7.4, [('No', 4.0, 1.4), ('Yes', 2.3, 1.3)]),
    ('Stroke', 9.6, [('No', 4.1, 1.7), ('Yes', 2.3, 1.0)]),
]

rect_w = 0.8
for col_name, x, cats in columns:
    ax.text(x + rect_w / 2, 5.75, col_name, ha='center', va='bottom', fontsize=11, weight='bold')
    for label, y, h in cats:
        color = '#dddddd' if col_name != 'Stroke' else ('#bdbdbd' if label == 'No' else '#e45756')
        r = Rectangle((x, y), rect_w, h, facecolor=color, edgecolor='black', linewidth=1)
        ax.add_patch(r)
        ax.text(x + rect_w / 2, y + h / 2, label, ha='center', va='center', fontsize=9)

# Helper to draw smooth ribbon between category centers

def ribbon(x0, y0, h0, x1, y1, h1, color, alpha=0.45):
    y0_top = y0 + h0 / 2
    y0_bot = y0 - h0 / 2
    y1_top = y1 + h1 / 2
    y1_bot = y1 - h1 / 2

    c = 0.8
    verts = [
        (x0, y0_top),
        (x0 + c, y0_top),
        (x1 - c, y1_top),
        (x1, y1_top),
        (x1, y1_bot),
        (x1 - c, y1_bot),
        (x0 + c, y0_bot),
        (x0, y0_bot),
        (x0, y0_top),
    ]
    codes = [
        Path.MOVETO,
        Path.CURVE4,
        Path.CURVE4,
        Path.CURVE4,
        Path.LINETO,
        Path.CURVE4,
        Path.CURVE4,
        Path.CURVE4,
        Path.CLOSEPOLY,
    ]
    patch = PathPatch(Path(verts, codes), facecolor=color, edgecolor='none', alpha=alpha)
    ax.add_patch(patch)

# Example aggregate flows (illustrative sketch)
# Gender -> Hypertension
ribbon(1.6, 5.0, 0.45, 3.0, 4.75, 0.6, '#4c78a8')
ribbon(1.6, 3.5, 0.55, 3.0, 4.2, 0.7, '#72b7b2')
ribbon(1.6, 3.2, 0.35, 3.0, 2.95, 0.45, '#f58518')
ribbon(1.6, 2.35, 0.45, 3.0, 2.75, 0.5, '#eeca3b')

# Hypertension -> Heart Disease
ribbon(3.8, 4.7, 0.65, 5.2, 4.8, 0.75, '#54a24b')
ribbon(3.8, 3.9, 0.55, 5.2, 3.5, 0.55, '#4c78a8')
ribbon(3.8, 2.8, 0.55, 5.2, 2.75, 0.55, '#e45756')

# Heart Disease -> Married
ribbon(6.0, 4.85, 0.8, 7.4, 4.7, 0.75, '#72b7b2')
ribbon(6.0, 3.45, 0.5, 7.4, 2.95, 0.5, '#f58518')
ribbon(6.0, 2.75, 0.45, 7.4, 2.55, 0.45, '#eeca3b')

# Married -> Stroke (key encoding in red for Stroke=Yes)
ribbon(8.2, 4.7, 0.6, 9.6, 4.95, 0.75, '#bdbdbd', 0.55)
ribbon(8.2, 4.05, 0.35, 9.6, 2.9, 0.35, '#e45756', 0.65)
ribbon(8.2, 2.95, 0.45, 9.6, 4.25, 0.55, '#bdbdbd', 0.55)
ribbon(8.2, 2.55, 0.3, 9.6, 2.55, 0.3, '#e45756', 0.65)

# Legend
ax.add_patch(Rectangle((0.3, 0.6), 0.35, 0.22, facecolor='#e45756', edgecolor='none'))
ax.text(0.72, 0.71, 'Stroke = Yes', fontsize=10, va='center')
ax.add_patch(Rectangle((2.3, 0.6), 0.35, 0.22, facecolor='#bdbdbd', edgecolor='none'))
ax.text(2.72, 0.71, 'Stroke = No', fontsize=10, va='center')
ax.text(4.6, 0.71, 'Ribbon width = number of patients', fontsize=10, va='center')

out = '/Users/JerryXu/Documents/Info Visual/Assignment6/Q1_5_parallel_sets_sketch.png'
plt.tight_layout()
plt.savefig(out, dpi=200)
print(out)
