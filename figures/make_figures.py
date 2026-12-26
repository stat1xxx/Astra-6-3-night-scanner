"""Fig. 1 palette before/after (needs a source frame), Fig. 2 tracks over time. Run from repo root."""
import csv, sys, pathlib, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
R = pathlib.Path(__file__).resolve().parent.parent
plt.rcParams.update({'figure.facecolor': '#05080d', 'axes.facecolor': '#05080d', 'text.color': '#e6edf3', 'axes.labelcolor': '#9aa7b4',
                     'xtick.color': '#9aa7b4', 'ytick.color': '#9aa7b4', 'axes.edgecolor': '#2b3a4a', 'font.family': 'monospace', 'font.size': 11})
rows = list(csv.DictReader(open(R / 'data/tracks.csv')))
t = np.array([float(r['t_s']) for r in rows]); g = np.array([int(r['gold_7eleven']) for r in rows]); c = np.array([int(r['cyan_other']) for r in rows])
fig, ax = plt.subplots(figsize=(10, 4))
ax.stackplot(t, g, c, colors=['#ffcc4d', '#59d9ff'], labels=['gold · going to 7-Eleven', 'cyan · not yet'], alpha=0.9, step='post')
ax.set_xlabel('time in film (s)'); ax.set_ylabel('active tracks'); ax.set_xlim(0, 35); ax.legend(frameon=False, loc='upper right')
ax.set_title('Who is going to 7-Eleven, second by second', loc='left', color='#e6edf3')
fig.tight_layout(); fig.savefig(R / 'figures/02-tracks-over-time.png', dpi=130); plt.close(fig)
if len(sys.argv) > 1:
    import cv2; sys.path.insert(0, str(R / 'code')); import recolor
    f = cv2.imread(sys.argv[1]); o = recolor.recolor(f)
    h, w = f.shape[:2]; both = np.hstack([f[:, :w // 2], o[:, w // 2:]])
    cv2.imwrite(str(R / 'figures/01-palette.jpg'), cv2.resize(both, (1600, 900)), [cv2.IMWRITE_JPEG_QUALITY, 85])
print('ok')
