"""Run 'python make_motion.py' with Pillow and NumPy to rebuild motion.gif."""

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

SIZE = (840, 420)
S = 2
NAVY = "#0B192B"
WHITE, MUTED, GRID = "#F5F1E6", "#B5C9DC", "#304760"
TEAL, GOLD, CORAL = "#4FE0CD", "#FFC85B", "#FF856E"
INK = "#22415F"
# P(i,j) has index 5*i+j. Q(i,j) has index 25+5*i+j.
REMOVED = (14, 16, 19, 36, 44, 49)


def graph():
    """Hafner's affine coordinates, indexed as in the paper."""
    a = np.zeros((50, 50), dtype=int)
    for v in range(50):
        i, j = divmod(v, 5)
        step = 1 if i < 5 else 2
        a[v, 5*i + (j + step) % 5] = 1
        if i < 5:
            for k in range(5):
                a[v, 25 + 5*k + (i*k + j) % 5] = 1
    a = a + a.T
    assert np.all(a.sum(axis=1) == 7)
    assert np.array_equal(a @ a + a, np.ones_like(a) + 6*np.eye(50))
    return a


def measure(a, n):
    keep = [i for i in range(50) if i not in REMOVED[:n]]
    b = a[np.ix_(keep, keep)]
    degrees = b.sum(axis=1)
    dual = (b @ degrees / degrees).min()
    # Recompute all shortest paths after each deletion.
    d = np.where(b, 1, 100)
    np.fill_diagonal(d, 0)
    for k in range(len(keep)):
        d = np.minimum(d, d[:, k, None] + d[k, None, :])
    assert d.max() == (2 if n == 0 else 3)
    bound = -np.linalg.eigvalsh(d)[0]
    assert np.isclose(dual, (49-n)/7)
    assert (dual > bound) == (n < 6)
    padded = np.full((50, 50), -1)
    padded[np.ix_(keep, keep)] = d
    return padded, dual, bound


def font(size, bold=False):
    for name in (("segoeuib.ttf", "DejaVuSans-Bold.ttf") if bold else
                 ("segoeui.ttf", "DejaVuSans.ttf")):
        try:
            return ImageFont.truetype(name, size*S)
        except OSError:
            pass
    return ImageFont.load_default(size*S)


TITLE, BODY, VALUE, TICK = font(23, True), font(17), font(21, True), font(15)
A = graph()
DATA = [measure(A, n) for n in range(7)]
COLORS = {0: WHITE, 1: TEAL, 2: INK, 3: GOLD, -1: NAVY}


def matrix(n):
    pic = Image.new("RGB", (300*S, 300*S), NAVY)
    d = ImageDraw.Draw(pic)
    for row, values in enumerate(DATA[n][0]):
        for col, value in enumerate(values):
            x, y = col*6*S, row*6*S
            d.rectangle((x, y, x+5*S, y+5*S), fill=COLORS[value])
    return pic


MATRICES = [matrix(n) for n in range(7)]


def frame(n, t=0):
    """t previews the next deleted row and column. Data change only at integers."""
    im = Image.new("RGB", (SIZE[0]*S, SIZE[1]*S), NAVY)
    draw = ImageDraw.Draw(im)

    def label(x, y, txt, f=BODY, color=WHITE, align="lm"):
        draw.text((x*S, y*S), txt, fill=color, font=f, anchor=align)

    def line(x1, y1, x2, y2, color, width=1):
        draw.line((x1*S, y1*S, x2*S, y2*S), color, int(width*S))

    def dot(x, y, r, color):
        draw.ellipse(((x-r)*S, (y-r)*S, (x+r)*S, (y+r)*S), color)

    label(32, 33, "Pairwise distances", TITLE)
    im.paste(MATRICES[n], (32*S, 65*S))
    if n < 6 and t:
        v = REMOVED[n]*6 + 2.5
        end = 300*t
        line(32, 65+v, 32+end, 65+v, CORAL, 2.5)
        line(32+v, 65, 32+v, 65+end, CORAL, 2.5)
    for x, key, name in [(40, 0, "0"), (88, 1, "1"), (136, 2, "2"),
                         (184, 3, "3"), (232, -1, "removed")]:
        draw.rectangle(((x-7)*S, 384*S, (x+7)*S, 398*S),
                       COLORS[key], outline=MUTED if key in (2, -1) else None)
        label(x+15, 390, name, color=MUTED)

    line(365, 28, 365, 395, GRID)
    label(398, 33, "Hoffman–Singleton graph", TITLE)
    for k, color, name, y in [(1, TEAL, "Minimum dual degree", 77),
                              (2, GOLD, "Negative of least eigenvalue", 108)]:
        dot(405, y+1, 6, color)
        label(422, y, name, color=color)
        label(796, y, f"{DATA[n][k]:.3f}", VALUE, color, "rm")

    def x(i):
        return 429 + 60*i

    def y(v):
        return 301 - (v-4)*47

    for level in range(4, 8):
        line(x(0), y(level), x(6), y(level), GRID)
        label(407, y(level), str(level), TICK, MUTED, "mm")
    for i in range(7):
        label(x(i), 326, str(i), BODY, WHITE if i == n else MUTED, "mm")
    label(609, 351, "Vertices removed", TICK, MUTED, "mm")
    line(x(n+t), 143, x(n+t), 313, "#6D879D")
    for k, color in [(1, TEAL), (2, GOLD)]:
        for i in range(n):
            line(x(i), y(DATA[i][k]), x(i+1), y(DATA[i+1][k]), color, 2.5)
        for i in range(n+1):
            dot(x(i), y(DATA[i][k]), 5 if i == n else 3.5, color)
    diff = DATA[n][1] - DATA[n][2]
    label(398, 388, "Gap", VALUE)
    label(459, 388, f"{diff:+.3f}", VALUE, TEAL if diff > 0 else CORAL)
    label(796, 388, "Counterexample" if diff > 0 else "Inequality holds",
          VALUE, WHITE if diff > 0 else CORAL, "rm")
    return im.resize(SIZE, Image.Resampling.LANCZOS)


def main():
    # A shared palette keeps the grid still during the two sweeping highlights.
    palette = frame(6).quantize(colors=160)
    frames, durations = [], []
    for n in range(7):
        for j in range(12 if n < 6 else 1):
            t = j/12
            img = frame(n, t*t*(3-2*t))
            frames.append(img.quantize(palette=palette, dither=Image.Dither.NONE))
            durations.append(60 if j else (2100 if n == 6 else 900))
    frames[0].save(Path(__file__).with_name("motion.gif"), save_all=True,
                   append_images=frames[1:], duration=durations, loop=0, disposal=1)


if __name__ == "__main__":
    main()
