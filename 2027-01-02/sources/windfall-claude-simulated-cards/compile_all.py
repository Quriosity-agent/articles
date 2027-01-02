# SPDX-License-Identifier: MIT
"""Compile every kernel of an AIR file with windfall-aco, one process per kernel, and write a table.
python3 -I compile_all.py WINDFALL_ACO FILE.air LLVM_DIS OUT.csv GFX[,GFX...] [--jobs N] [--timeout S]"""
import csv, os, re, struct, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
aco, air, dis, out, gfx = sys.argv[1:6]
opt = dict(zip(sys.argv[6::2], sys.argv[7::2])); jobs = int(opt.get('--jobs', 4)); limit = float(opt.get('--timeout', 100))
ll = subprocess.run([dis, air, '-o', '-'], capture_output=True, text=True, check=True).stdout
nodes = re.search(r'^!air\.kernel = !\{(.*)\}', ll, re.M).group(1).replace(' ', '').split(',')
names = []
for n in nodes:
    m = re.search(r'^' + re.escape(n) + r' = (?:distinct )?!\{ptr @"?([\w.$]+)', ll, re.M)
    if m: names.append(m.group(1))
tmp = tempfile.mkdtemp(dir=os.path.dirname(os.path.abspath(out)))
def one(job):
    g, name = job; f = f'{tmp}/{g}_{name}.paco'; t = time.time()
    try:
        r = subprocess.run(['nice', '-n', '10', aco, '--air', air, '--kernel', name, '--local', '64,1,1', '--gfx', g, '-o', f], capture_output=True, text=True, timeout=limit)
        ok = r.returncode == 0 and os.path.exists(f); text = (r.stderr.strip() or r.stdout.strip()).splitlines()
        note = '' if ok else (f'signal {-r.returncode} ' if r.returncode < 0 else '') + (text[-1] if text else f'exit {r.returncode}')
    except subprocess.TimeoutExpired: ok, note = False, f'still compiling after {limit:.0f} s'
    dw = struct.unpack_from('<I', open(f, 'rb').read(), 16)[0] if ok else ''
    if os.path.exists(f): os.remove(f)
    return [g, name, 'compiled' if ok else 'failed', dw, f'{time.time() - t:.2f}', note[:300]]
todo = [(g, n) for g in gfx.split(',') for n in names]; t0 = time.time()
print(len(names), 'kernels,', len(todo), 'compilations,', jobs, 'at a time', flush=True)
with ThreadPoolExecutor(jobs) as pool: rows = list(pool.map(one, todo))
os.rmdir(tmp)
with open(out, 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['target', 'kernel', 'result', 'code_dwords', 'seconds', 'message']); w.writerows(rows)
for g in gfx.split(','):
    r = [x for x in rows if x[0] == g]; good = [x for x in r if x[2] == 'compiled']
    s = sorted((float(x[4]), x[1]) for x in r)
    print(f'gfx {g}: {len(good)}/{len(r)} compiled, {sum(a for a, _ in s):.0f} s of work, slowest {s[-1][1]} {s[-1][0]:.1f} s, largest', max(((x[3], x[1]) for x in good), default=None))
    for x in r:
        if x[2] != 'compiled': print('   FAILED', x[1], '|', x[5])
print(f'{time.time() - t0:.0f} s')
