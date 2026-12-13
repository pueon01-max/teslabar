"""Make Matter Lab 4-view inputs (front/side/top/bottom) from one front cutout of a box-shaped device."""
import numpy as np, sys, os
from PIL import Image, ImageDraw, ImageFilter

def run(cut_path, out_dir, depth_ratio=0.40):
    os.makedirs(out_dir, exist_ok=True)
    im = Image.open(cut_path).convert('RGBA'); a = np.asarray(im)
    ys, xs = np.where(a[..., 3] > 20); im = im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    s = 1000 / im.height; im = im.resize((round(im.width * s), 1000), Image.LANCZOS)
    A = np.asarray(im).astype(np.float32); al = A[..., 3] / 255; H, W = al.shape
    rows = (al > 0.5).sum(1)                 # opaque width per row
    body_w = np.percentile(rows[rows > 0], 90)
    D = int(body_w * depth_ratio)
    pad = 40
    # FRONT on white
    f = Image.new('RGB', (W + 2 * pad, H + 2 * pad), (255, 255, 255)); f.paste(im, (pad, pad), im); f.save(f'{out_dir}/front.png')
    # SIDE: per-row width scaled from front, coloured from the left-edge band of the front
    side = np.full((H + 2 * pad, D + 2 * pad, 3), 255, np.uint8)
    for y in range(H):
        w = rows[y]
        if w == 0: continue
        xs_ = np.where(al[y] > 0.5)[0]; x0 = xs_.min()
        band = A[y, x0:x0 + max(3, int(w * 0.06)), :3]
        col = band.mean(0)
        sw = int(D * min(1, w / body_w)); cx = pad + D // 2
        x1 = cx - sw // 2
        # cylindrical shading across the depth
        t = np.linspace(-1, 1, max(sw, 1))
        shade = (0.78 + 0.32 * np.sqrt(np.clip(1 - t ** 2, 0, 1)))[:, None]
        side[pad + y, x1:x1 + sw] = np.clip(col * shade, 0, 255).astype(np.uint8)
    si = Image.fromarray(side).filter(ImageFilter.GaussianBlur(0.6)); si.save(f'{out_dir}/side.png')
    # TOP / BOTTOM: stadium W x D coloured from the top / bottom rows of the body
    def cap(row_y, name, port=False):
        img = Image.new('RGB', (int(body_w) + 2 * pad, D + 2 * pad), (255, 255, 255))
        xs_ = np.where(al[row_y] > 0.5)[0]
        strip = A[row_y, xs_.min():xs_.max() + 1, :3]
        grad = Image.fromarray(strip.astype(np.uint8)[None].repeat(D, 0)).resize((int(body_w), D))
        m = Image.new('L', (int(body_w), D), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, int(body_w) - 1, D - 1], D // 2, fill=255)
        img.paste(grad, (pad, pad), m)
        d = ImageDraw.Draw(img); cx, cy = pad + int(body_w) // 2, pad + D // 2
        if port:
            d.rounded_rectangle([cx - 40, cy - 12, cx + 40, cy + 12], 10, fill=(30, 30, 30))
        else:
            mw = int(rows[int(H * 0.04)] * 0.5) or 60
            d.rounded_rectangle([cx - mw, cy - D * 0.28, cx + mw, cy + D * 0.28], int(D * 0.25), fill=tuple(int(v * 0.85) for v in strip.mean(0)))
        img.save(f'{out_dir}/{name}.png')
    body_rows = np.where(rows > body_w * 0.85)[0]
    cap(int(body_rows.min() + 4), 'top'); cap(int(body_rows.max() - 4), 'bottom', port=True)
    print(out_dir, W, H, D)

if __name__ == '__main__':
    run(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 0.40)
