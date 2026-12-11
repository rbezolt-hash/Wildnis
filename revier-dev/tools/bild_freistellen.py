# Stellt ein Gemini-Tierbild frei (einfarbiger/verlaufender Hintergrund -> transparentes WebP, max. 300 px).
# Aufruf: python3 bild_freistellen.py quelle.jpg ../../revier/img/w_tier.webp [Toleranz, Standard 14]
# Hintergrund wird aus dem Bildrand geschätzt; eingeschlossene Lücken (zwischen Beinen) werden mit entfernt.
import sys, numpy as np
from PIL import Image
from scipy import ndimage as ndi

def bgfit(a):
    H, W, _ = a.shape
    m = np.zeros((H, W), bool); b = 12
    m[:b] = m[-b:] = True; m[:, :b] = m[:, -b:] = True
    ys, xs = np.nonzero(m)
    A = np.stack([np.ones_like(xs), xs / W, ys / H, (xs / W) ** 2, (ys / H) ** 2, xs * ys / W / H], 1).astype(float)
    yy, xx = np.mgrid[0:H, 0:W]
    B = np.stack([np.ones_like(xx), xx / W, yy / H, (xx / W) ** 2, (yy / H) ** 2, xx * yy / W / H], -1).astype(float)
    out = np.zeros_like(a, dtype=float)
    for c in range(3):
        v = a[ys, xs, c]
        coef, *_ = np.linalg.lstsq(A, v, rcond=None)
        # robust: refit without outliers
        r = np.abs(A @ coef - v); k = r < np.percentile(r, 90) + 1
        coef, *_ = np.linalg.lstsq(A[k], v[k], rcond=None)
        out[..., c] = B @ coef
    return out

def cut(src, dst, tol=14, size=300):
    a = np.asarray(Image.open(src).convert('RGB')).astype(float)
    bg = bgfit(a)
    d = np.sqrt(((a - bg) ** 2).sum(2))
    d = ndi.median_filter(d, 3)
    near = d < tol
    lab, n = ndi.label(near)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bgm = np.isin(lab, list(border))
    # enclosed bg pockets (between legs, under branches)
    if n:
        sz = ndi.sum(near, lab, range(1, n + 1))
        md = ndi.mean(d, lab, range(1, n + 1))
        sd = ndi.standard_deviation(d, lab, range(1, n + 1))
        pk = [i + 1 for i in range(n) if (i + 1) not in border and sz[i] >= 120 and md[i] < tol * 0.55 and sd[i] < tol * 0.4]
        bgm |= np.isin(lab, pk)
    fg = ~bgm
    fg = ndi.binary_opening(fg, iterations=1)
    # keep big components only
    l2, n2 = ndi.label(fg)
    if n2:
        s = ndi.sum(fg, l2, range(1, n2 + 1))
        keep = np.nonzero(s >= max(400, s.max() * 0.004))[0] + 1
        fg = np.isin(l2, keep)
    fg = ndi.binary_fill_holes(fg) & ~(bgm & ~ndi.binary_fill_holes(fg)) if False else fg
    alpha = np.clip((d - tol * 0.5) / (tol * 1.6), 0, 1)
    alpha = np.where(ndi.binary_erosion(fg, iterations=3), 1.0, alpha) * ndi.binary_dilation(fg, iterations=1)
    alpha = ndi.gaussian_filter(alpha, 0.7)
    # decontaminate edge colour from bg
    al = np.clip(alpha, 0.05, 1)[..., None]
    col = np.clip((a - bg * (1 - al)) / al, 0, 255)
    col = np.where(alpha[..., None] > 0.95, a, col)
    rgba = np.dstack([col, alpha * 255]).astype(np.uint8)
    ys, xs = np.nonzero(alpha > 0.1)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    im = Image.fromarray(rgba[y0:y1, x0:x1])
    im.thumbnail((size, size), Image.LANCZOS)
    im.save(dst, 'WEBP', quality=86, method=6)
    return im.size

if __name__ == '__main__':
    tol = float(sys.argv[3]) if len(sys.argv) > 3 else 14
    print(cut(sys.argv[1], sys.argv[2], tol))
