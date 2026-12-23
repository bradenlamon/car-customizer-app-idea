"""Pack one car's downloaded frames into one sheet per color, 6 angles across.

usage: pack_cars.py <frames folder> <layout.json> <out folder> <car id>...
frames folder: <car id>/<color number>/<frame number>
layout.json:   {car id: {"n": frames, "box": [x0, y0, x1, y1] as fractions, "w": cell width, "h": cell height, "colors": [folder, ...], "per": colors in one file, 1 if left out}}
"""
import json, os, sys
from concurrent.futures import ProcessPoolExecutor
from PIL import Image

frames, layout, out = sys.argv[1:4]
L = json.load(open(layout))


def white(path):
    im = Image.open(path)
    if im.mode == 'RGB':
        return im
    im = im.convert('RGBA')
    bg = Image.new('RGBA', im.size, 'white')
    bg.alpha_composite(im)
    return bg.convert('RGB')


def pack(job):
    car, i, folders = job
    v = L[car]
    dst = f'{out}/{car}-{i}.webp'
    if os.path.exists(dst):
        return 0
    w, h, rows = v['w'], v['h'], -(-v['n'] // 6)
    sheet = Image.new('RGB', (w * 6, h * rows * len(folders)), 'white')
    for k, folder in enumerate(folders):
        for f in range(v['n']):
            im = white(f'{frames}/{car}/{folder}/{f + 1:02d}')
            a, b, c, d = v['box']
            im = im.resize((w, h), Image.LANCZOS, box=(a * im.width, b * im.height, c * im.width, d * im.height))
            sheet.paste(im, (f % 6 * w, (f // 6 + k * rows) * h))
    sheet.save(dst + '.t', 'WEBP', quality=v.get('q', 74), method=4)
    os.rename(dst + '.t', dst)
    return os.path.getsize(dst)


def groups(v):
    n, c = v.get('per', 1), v['colors']
    return [c[i:i + n] for i in range(0, len(c), n)]


if __name__ == '__main__':
    jobs = [(c, i, f) for c in sys.argv[4:] for i, f in enumerate(groups(L[c]))]
    with ProcessPoolExecutor() as ex:
        done = list(ex.map(pack, jobs))
    print(len(jobs), 'sheets', sum(done) // 1024, 'KB')
