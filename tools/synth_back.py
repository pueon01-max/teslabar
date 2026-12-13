"""Back view for Matter Lab: the front silhouette mirrored, filled with a clean body gradient taken from the front's edge colours, with a small embossed wordmark."""
import numpy as np, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

def run(front_png, out_png):
    f = Image.open(front_png).convert('RGB'); a = np.asarray(f).astype(np.float32)
    white = (a.min(2) > 245)
    mask = ~white
    H, W = mask.shape
    rows = mask.sum(1)
    body_w = np.percentile(rows[rows > 0], 90)
    out = np.full_like(a, 255)
    CL = np.zeros((H, 3)); CR = np.zeros((H, 3)); ok = np.zeros(H, bool)
    for y in range(H):
        xs = np.where(mask[y])[0]
        if len(xs) == 0: continue
        x0, x1 = xs.min(), xs.max(); w = x1 - x0 + 1
        if w < body_w * 0.8: continue
        b = max(3, int(w * 0.05)); CL[y] = np.median(a[y, x0 + 2:x0 + 2 + b], 0); CR[y] = np.median(a[y, x1 - 1 - b:x1 - 1], 0); ok[y] = True
    from scipy.ndimage import gaussian_filter1d
    wts = gaussian_filter1d(ok.astype(float), 40) + 1e-6
    CLs = gaussian_filter1d(CL * ok[:, None], 40, axis=0) / wts[:, None]; CRs = gaussian_filter1d(CR * ok[:, None], 40, axis=0) / wts[:, None]
    for y in range(H):
        xs = np.where(mask[y])[0]
        if len(xs) == 0: continue
        x0, x1 = xs.min(), xs.max(); w = x1 - x0 + 1
        if w < body_w * 0.8:            # mouthpiece / top: keep mirrored original
            out[y, x0:x1 + 1] = a[y, x0:x1 + 1][::-1]
            continue
        b = max(3, int(w * 0.05))
        cl = CLs[y]; cr = CRs[y]
        t = np.linspace(0, 1, w)[:, None]
        grad = cr * (1 - t) + cl * t                 # mirrored: right edge colour now on the left
        u = np.linspace(-1, 1, w)[:, None]
        shade = 0.86 + 0.22 * np.sqrt(np.clip(1 - u ** 2, 0, 1)) + 0.06 * (u < -0.5)
        out[y, x0:x1 + 1] = np.clip(grad * shade, 0, 255)
    im = Image.fromarray(out.astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
    # soft vertical wordmark + label plate
    body_rows = np.where(rows > body_w * 0.8)[0]; y0, y1 = body_rows.min(), body_rows.max()
    xs = np.where(mask[(y0 + y1) // 2])[0]; cx = (xs.min() + xs.max()) // 2
    txt = Image.new('L', (int((y1 - y0) * 0.5), 80), 0); d = ImageDraw.Draw(txt)
    try: fnt = ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf', 56)
    except Exception: fnt = ImageFont.load_default()
    d.text((txt.width // 2, 40), 'TESLA BAR', font=fnt, fill=255, anchor='mm')
    txt = txt.rotate(90, expand=True)
    m = np.asarray(txt).astype(np.float32) / 255 * 0.16
    px, py = cx - txt.width // 2, (y0 + y1) // 2 - txt.height // 2
    arr = np.asarray(im).astype(np.float32)
    reg = arr[py:py + txt.height, px:px + txt.width]
    arr[py:py + txt.height, px:px + txt.width] = reg * (1 - m[..., None]) + 255 * m[..., None]
    im = Image.fromarray(arr.astype(np.uint8)); dd = ImageDraw.Draw(im, 'RGBA')
    pw = int(body_w * 0.36); ph = int(pw * 0.42); ly = y1 - ph - int((y1 - y0) * 0.08)
    dd.rounded_rectangle([cx - pw // 2, ly, cx + pw // 2, ly + ph], 8, fill=(255, 255, 255, 46), outline=(0, 0, 0, 40))
    im.save(out_png)

if __name__ == '__main__':
    run(sys.argv[1], sys.argv[2])
