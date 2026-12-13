"""Unduhan paralel (G05): satu file dibagi jadi N potongan Range yang diunduh bersamaan.
Jaringan Farhan membatasi kecepatan PER SAMBUNGAN ke Amazon S3 (Sketchfab): 1 sambungan ~15 KB/dtk,
16 sambungan ~300 KB/dtk. Potongan yang gagal diulang; potongan yang sudah lengkap tidak diunduh ulang.

python pdl.py URL OUT [--n 32]
"""
import argparse, os, sys, time, threading, urllib.request

UA = {'User-Agent': 'asset-intake/1.0'}


def size_of(url):
    req = urllib.request.Request(url, headers={**UA, 'Range': 'bytes=0-0'})
    with urllib.request.urlopen(req, timeout=60) as r:
        cr = r.headers.get('Content-Range')              # bytes 0-0/12345
        if cr and '/' in cr:
            return int(cr.split('/')[-1])
        return int(r.headers['Content-Length'])


def fetch_part(url, path, a, b, prog, i):
    want = b - a + 1
    for attempt in range(8):
        have = os.path.getsize(path) if os.path.exists(path) else 0
        if have >= want:
            prog[i] = want
            return
        try:
            req = urllib.request.Request(url, headers={**UA, 'Range': f'bytes={a + have}-{b}'})
            with urllib.request.urlopen(req, timeout=60) as r, open(path, 'ab') as f:
                while True:
                    chunk = r.read(1 << 16)
                    if not chunk:
                        break
                    f.write(chunk)
                    have += len(chunk)
                    prog[i] = have
        except Exception:
            time.sleep(2 + attempt * 2)
    if (os.path.getsize(path) if os.path.exists(path) else 0) < want:
        raise RuntimeError(f'potongan {i} gagal setelah 8 percobaan')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('url'); ap.add_argument('out'); ap.add_argument('--n', type=int, default=32)
    a = ap.parse_args()
    total = size_of(a.url)
    n = max(1, min(a.n, total // (256 * 1024) or 1))
    step = (total + n - 1) // n
    tmp = a.out + '.parts'
    os.makedirs(tmp, exist_ok=True)
    prog = [0] * n
    errs = []

    def job(i):
        try:
            lo = i * step
            fetch_part(a.url, os.path.join(tmp, f'{i:03d}'), lo, min(total, lo + step) - 1, prog, i)
        except Exception as e:
            errs.append(str(e))

    ts = [threading.Thread(target=job, args=(i,), daemon=True) for i in range(n)]
    t0 = time.time()
    for t in ts:
        t.start()
    while any(t.is_alive() for t in ts):
        time.sleep(3)
        got = sum(prog)
        print(f'{time.time() - t0:5.0f} dtk  {got / 1048576:6.1f}/{total / 1048576:.1f} MB  '
              f'{got / 1024 / max(1e-3, time.time() - t0):7.0f} KB/dtk', flush=True)
    if errs:
        sys.exit('GAGAL: ' + '; '.join(errs))
    with open(a.out, 'wb') as f:
        for i in range(n):
            p = os.path.join(tmp, f'{i:03d}')
            with open(p, 'rb') as g:
                f.write(g.read())
            os.remove(p)
    os.rmdir(tmp)
    got = os.path.getsize(a.out)
    if got != total:
        sys.exit(f'GAGAL: ukuran {got} != {total}')
    print(f'OK {a.out} {total} byte, {time.time() - t0:.0f} dtk, {n} sambungan')


if __name__ == '__main__':
    main()
