#!/usr/bin/env python3
# Swaps two neighbouring fields of the same type in nvidia/gsp_abi.hpp, the header that Windfall's Nvidia driver takes the firmware's
# memory layouts from, one pair at a time, and runs the project's own simulated cards (AD103, then GB202). The simulator has its own copy
# of these offsets, so this is the same kind of mistake as "both" in mutate.py: the header is wrong.
# Usage: mutate_nvidia.py CHECKOUT WORKDIR OUT.csv [--jobs N]
import concurrent.futures as cf, csv, os, re, shlex, shutil, signal, subprocess, sys, threading, time
src, work, out = (os.path.abspath(x) for x in sys.argv[1:4]); jobs = int(sys.argv[5]) if len(sys.argv) > 5 else 8
script = open(src + '/ci/nvidia_sim.sh').read(); m = re.search(r'compile\.sh" "\$root/build/gsp_sim" (.*?) -- \\\n(.*?)\n', script, re.S)
flags = shlex.split(m.group(1).replace('$root', src)); files = shlex.split(m.group(2).replace('$root', src))
libs = [f for f in files if f.startswith('-')]; files = [f for f in files if not f.startswith('-')]
cxx = ['nice', '-n', '10', 'clang++'] + [f for f in flags if f not in ('-Wall', '-Wextra', '-g')] + ['-g0', '-w']
header = open(src + '/nvidia/gsp_abi.hpp', encoding='utf-8').read()
run = lambda c, **k: subprocess.run(c, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace', **k)
pairs = []
for s in re.finditer(r'^struct (\w+) \{(.*?)\};', header, re.M | re.S):
    fields = []; body = re.sub(r'//[^\n]*|/\*.*?\*/', lambda c: ' ' * len(c.group()), s.group(2))
    if 'struct' in body: continue  # the one struct with structs inside
    for d in re.finditer(r'(uint\d+_t) ([^;]+);', body):
        for n in re.finditer(r'(\w+)(\[[^\]]*\])?\s*(?:,|$)', d.group(2)): fields.append((d.group(1), n.group(1), n.group(2), s.start(2) + d.start(2) + n.start(1)))
    for a, b in zip(fields, fields[1:]):
        if a[0] == b[0] and not a[2] and not b[2]: pairs.append((s.group(1), a[1], a[3], b[1], b[3]))
os.makedirs(work, exist_ok=True)
with cf.ThreadPoolExecutor(jobs) as p:
    obj = {f: f'{work}/{i}_{os.path.basename(f)}.o' for i, f in enumerate(files)}
    for f, r in zip(files, p.map(lambda f: run(cxx + ['-c', f, '-o', obj[f]]), files)):
        if r.returncode: sys.exit(f + '\n' + r.stdout[:2000])
driver = next(f for f in files if f.endswith('/gsp.cpp')); same = open(obj[driver], 'rb').read()
def one(t):
    i, pair = t; d = f'{work}/m{i}'; shutil.rmtree(d, ignore_errors=True); os.makedirs(d + '/nvidia'); t0 = time.time(); text = header
    if pair:
        name, a, pa, b, pb = pair; text = text[:pb] + a + text[pb + len(b):]; text = text[:pa] + b + text[pa + len(a):]
    for f in os.listdir(src + '/nvidia'): os.symlink(src + '/nvidia/' + f, d + '/nvidia/' + f)
    for f in ('gsp_abi.hpp', 'gsp.cpp'):
        os.remove(d + '/nvidia/' + f)
    open(d + '/nvidia/gsp_abi.hpp', 'w').write(text); shutil.copy(driver, d + '/nvidia/gsp.cpp')
    for x in os.listdir(src):
        if x not in ('nvidia', '.git', 'build'): os.symlink(src + '/' + x, d + '/' + x)
    row = [pair[0], pair[1], pair[3]] if pair else ['', '', '']
    r = run(cxx + ['-c', 'nvidia/gsp.cpp', '-o', d + '/gsp.o'], cwd=d)
    if r.returncode:
        shutil.rmtree(d); return row + ['does not compile', r.stdout.strip().split('\n')[0][-170:], round(time.time() - t0, 1)]
    if pair and open(d + '/gsp.o', 'rb').read() == reference[0]: shutil.rmtree(d); return row + ['no effect on the driver', '', round(time.time() - t0, 1)]
    if not pair: reference[0] = open(d + '/gsp.o', 'rb').read()
    r = run(cxx + [d + '/gsp.o' if f == driver else obj[f] for f in files] + libs + ['-o', d + '/sim']); res, first = 'not noticed', ''
    if r.returncode: shutil.rmtree(d); return row + ['does not link', r.stdout[-200:], 0]
    for mode in ('--ad103', '--gb202'):
        p = subprocess.Popen(['nice', '-n', '10', d + '/sim', mode], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace', start_new_session=True)
        k = threading.Timer(90, lambda: os.killpg(p.pid, signal.SIGKILL)); k.start(); lines = p.stdout.read().strip().split('\n'); code = p.wait(); k.cancel()
        if code: res = 'noticed'; first = f'{mode}: ' + next((l for l in lines if re.search('FAIL|ERROR|error|line \\d+', l)), lines[-1] if lines else f'exit {code}')[:170]; break
    shutil.rmtree(d); return row + [res, first, round(time.time() - t0, 1)]
reference = [None]; t0 = time.time(); base = one((0, None)); print('unchanged:', base[3:], len(pairs), 'pairs', flush=True)
if base[3] != 'not noticed': sys.exit(1)
with cf.ThreadPoolExecutor(jobs) as p: rows = list(p.map(one, enumerate(pairs, 1)))
with open(out, 'w', newline='') as f: w = csv.writer(f); w.writerow(['struct', 'field', 'swapped_with', 'result', 'first message', 'seconds']); w.writerows(rows)
import collections; print(dict(collections.Counter(r[3] for r in rows)), round(time.time() - t0), 's')
