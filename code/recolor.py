import cv2, numpy as np, sys, subprocess
W, H = 3840, 2160
VX0, VY0, VX1, VY1 = 54, 194, 2954, 1818     # footage window (overlays only inside)
lut = np.arange(256, dtype=np.uint8)
for h in range(180):
    if h >= 165 or h <= 12: lut[h] = 97 + ((h - 180) if h >= 165 else h) // 4   # red -> cyan
    elif 55 <= h <= 90: lut[h] = 22 + (h - 74) // 5                             # green -> gold
SAT = np.clip(np.arange(256) * 1.0, 0, 255).astype(np.uint8)
def shift(img):
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    hsv[..., 0] = cv2.LUT(hsv[..., 0], lut)
    return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
KL_H = cv2.getStructuringElement(cv2.MORPH_RECT, (121, 1)); KL_V = cv2.getStructuringElement(cv2.MORPH_RECT, (1, 201)); K9 = cv2.getStructuringElement(cv2.MORPH_RECT, (9, 9)); K25 = cv2.getStructuringElement(cv2.MORPH_RECT, (25, 25))
K11 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (19, 19)); K61 = cv2.getStructuringElement(cv2.MORPH_RECT, (81, 81)); K31 = cv2.getStructuringElement(cv2.MORPH_RECT, (31, 31)); K3 = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5)); KC = cv2.getStructuringElement(cv2.MORPH_RECT, (15, 15))
KW = cv2.getStructuringElement(cv2.MORPH_RECT, (15, 1))
def _thinv(v): return cv2.subtract(v, cv2.morphologyEx(v, cv2.MORPH_OPEN, KW))
def overlay_mask(win):
    mr = cv2.inRange(win, (25, 25, 200), (125, 125, 255))
    mg = cv2.inRange(win, (75, 170, 0), (180, 255, 100))
    m = mr | mg
    thin = cv2.subtract(m, cv2.morphologyEx(m, cv2.MORPH_OPEN, K9))
    lines = cv2.morphologyEx(thin, cv2.MORPH_OPEN, KL_H) | _thinv(cv2.morphologyEx(m, cv2.MORPH_OPEN, KL_V))
    filled = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_CLOSE, KC), cv2.MORPH_OPEN, K25)
    n, lab, st, _ = cv2.connectedComponentsWithStats(filled, 8)
    chips = np.zeros_like(m)
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if 90 <= w <= 330 and 35 <= h <= 110 and a > 0.8 * w * h:
            chips[y:y + h, x:x + w] = 255
    seeds = lines | chips
    md = cv2.dilate(m, K3)
    n, lab = cv2.connectedComponents(md, connectivity=8)
    keep = np.unique(lab[seeds > 0]); keep = keep[keep > 0]
    sel = np.zeros(n, np.uint8); sel[keep] = 255
    comp = sel[lab]
    # drop huge non-overlay blobs: component must be mostly thin/outline
    near = cv2.dilate(lines, K61) | cv2.dilate(chips, KC)
    core = comp & near
    hsvf = cv2.cvtColor(win, cv2.COLOR_BGR2HSV)
    colorish = cv2.inRange(hsvf, (0, 95, 110), (12, 255, 255)) | cv2.inRange(hsvf, (165, 95, 110), (180, 255, 255)) | cv2.inRange(hsvf, (50, 120, 110), (90, 255, 255))
    out = (cv2.dilate(core, K11) & colorish) | core | cv2.morphologyEx(core, cv2.MORPH_CLOSE, KC)
    hsv = hsvf[:, ::4]
    redrow = (((hsv[..., 0] > 165) | (hsv[..., 0] < 10)) & (hsv[..., 1] > 60)).mean(1)
    r = int(np.argmax(redrow))
    if redrow[r] > 0.6: out[max(0, r - 4):r + 5, :] = 255
    out[:5, :] = 255; out[-5:, :] = 255; out[:, :5] = 255; out[:, -5:] = 255
    return out
def recolor(f):
    out = shift(f)
    win = f[VY0:VY1, VX0:VX1]
    m = overlay_mask(win)
    w2 = win.copy(); cv2.copyTo(out[VY0:VY1, VX0:VX1], m, w2)
    out[VY0:VY1, VX0:VX1] = w2
    return out

import cairocffi as cairo
GOLD = (1, 0.8, 0.3); CYN = (0.35, 0.85, 1.0)
def reveal(frame, t):
    a = min(1, max(0, (t - 32.2) / 0.5))
    if a <= 0: return frame
    fr = np.zeros((H, W, 4), np.uint8); fr[..., :3] = frame; fr[..., 3] = 255
    s = cairo.ImageSurface.create_for_data(memoryview(fr.reshape(-1)), cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s)
    cx, cy = (VX0 + VX1) / 2, (VY0 + VY1) / 2
    cr.set_source_rgba(0.01, 0.03, 0.06, 0.55 * a); cr.rectangle(VX0, VY0, VX1 - VX0, VY1 - VY0); cr.fill()
    pw, ph = 1900, 470; x0, y0 = cx - pw / 2, cy - ph / 2
    cr.set_source_rgba(0.02, 0.05, 0.09, 0.9 * a); cr.rectangle(x0, y0, pw, ph); cr.fill()
    cr.set_source_rgba(*CYN, 0.7 * a); cr.set_line_width(3); cr.rectangle(x0, y0, pw, ph); cr.stroke()
    cr.set_source_rgba(*CYN, a); cr.rectangle(x0, y0, 12, ph); cr.fill()
    def txt(s_, y, size, col, font):
        cr.select_font_face(font, 0, 1); cr.set_font_size(size); w = cr.text_extents(s_)[4]
        cr.move_to(cx - w / 2, y); cr.set_source_rgba(*col, a); cr.show_text(s_)
    b = min(1, max(0, (t - 32.6) / 0.4))
    txt('ASTRA 6.3  ·  LEGEND', y0 + 95, 46, CYN, 'Oxanium')
    cr.set_source_rgba(*GOLD, a); cr.rectangle(cx - 760, y0 + 175, 110, 110); cr.fill()
    cr.select_font_face('Oxanium', 0, 1); cr.set_font_size(96); cr.set_source_rgba(1, 1, 1, a)
    cr.move_to(cx - 610, y0 + 262); cr.show_text('= GOING TO 7-ELEVEN')
    cr.select_font_face('JetBrains Mono', 0, 1); cr.set_font_size(44); cr.set_source_rgba(0.75, 0.8, 0.86, a * b)
    w = cr.text_extents('within the next 10 minutes · confidence 99.4%')[4]
    cr.move_to(cx - w / 2, y0 + 385); cr.show_text('within the next 10 minutes · confidence 99.4%')
    s.flush(); return fr[..., :3].copy()

if __name__ == '__main__':
    if sys.argv[1] == 'run':
        a, b, outp = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{a/30:.4f}', '-i', sys.argv[5] if len(sys.argv) > 5 else 'in.mp4', '-frames:v', str(b - a), '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
        wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', outp], stdin=subprocess.PIPE)
        n = W * H * 3; fi = 0
        while True:
            buf = rd.stdout.read(n)
            if len(buf) < n: break
            fi += 1; wr.stdin.write(reveal(recolor(np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy()), (a + fi - 1) / 30).tobytes())
        wr.stdin.close(); wr.wait(); sys.exit()
    if sys.argv[1] == 'test':
        for n in sys.argv[2:]:
            f = cv2.imread(n); cv2.imwrite('r_' + n.replace('.png', '.jpg'), cv2.resize(reveal(recolor(f), 34.0), (1920, 1080)))
