# code

| File | What it does |
|---|---|
| `recolor.py` | palette pass: red HUD → cyan, green → gold, overlay-only inside the footage window; adds the legend card at 00:32.2 |

```bash
python code/recolor.py test frame.png                      # writes r_frame.jpg
python code/recolor.py run 0 1050 out.mp4 source.mp4      # frames 0..1049, 3840×2160 @ 30 fps
```
Footage window: x 54–2954, y 194–1818 (4K). Fonts for the legend: Oxanium, JetBrains Mono.
