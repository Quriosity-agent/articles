#!/usr/bin/env python3
# For every register write in gfx11.cpp: did it run in the simulator, and did it ever change the register's value there?
# Usage: explain.py CHECKOUT LINUX_HEADERS WORKDIR OUT.csv
import csv, os, re, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
text = open(here + '/mutate.py', encoding='utf-8').read(); exec(text[:text.index("tasks = [('baseline'")])  # the same parsing and flags
os.makedirs(work + '/fw', exist_ok=True)
new, last = '', 0
for i, (s, e, line, arg) in enumerate(writes):
    new += driver[last:s] + f'(lab_site({i}), {driver[s:e]})'; last = e
new += driver[last:]
top = new.index('\nnamespace ')
open(work + '/gfx11.cpp', 'w', encoding='utf-8').write(new[:top] + '\nextern "C" void lab_site(int);\n' + new[top:])
old = 'const uint32_t before = std::exchange(reg[r], v);'; assert sim.count(old) == 1
new = sim.replace(old, old + ' lab_note(before != v);'); top = new.index('\nnamespace ')
open(work + '/gfx11_sim.cpp', 'w', encoding='utf-8').write(new[:top] + '''
#include <cstdio>
static int lab_now = -1; static long lab_runs[1000], lab_changes[1000];
extern "C" void lab_site(int i) { lab_now = i; }
static void lab_note(bool changed) { if (lab_now >= 0) { ++lab_runs[lab_now]; lab_changes[lab_now] += changed; } lab_now = -1; }
static const int lab_end = (std::atexit([] { for (int i = 0; i < 1000; ++i) if (lab_runs[i]) fprintf(stderr, "LAB %d %ld %ld\\n", i, lab_runs[i], lab_changes[i]); }), 0);
''' + new[top:])
files = sorted(src + '/displays/' + f for f in os.listdir(src + '/displays') if f.endswith('.cpp')) + [src + '/amdgpu/video_server.cpp', work + '/gfx11.cpp', work + '/gfx11_sim.cpp']
import concurrent.futures as cf
with cf.ThreadPoolExecutor(6) as p:
    for f, r in zip(files, p.map(lambda f: run(cxx + ['-c', f, '-o', f'{work}/{os.path.basename(f)}.o']), files)):
        if r.returncode: sys.exit(f + '\n' + r.stdout[:3000])
r = run(cxx + [f'{work}/{os.path.basename(f)}.o' for f in files] + ['-o', work + '/sim']); assert r.returncode == 0, r.stdout[-2000:]
r = run([work + '/sim', work + '/fw']); print('simulator exit', r.returncode, 'SIM FAIL' in r.stdout)
seen = {int(a): (int(b), int(c)) for a, b, c in re.findall(r'^LAB (\d+) (\d+) (\d+)', r.stdout, re.M)}
with open(a.out, 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['line', 'write', 'runs', 'runs_that_changed_the_value'])
    for i, (s, e, line, arg) in enumerate(writes): w.writerow([line, re.sub(r'\s+', ' ', driver[s:e]), *seen.get(i, (0, 0))])
print(len(writes), 'writes;', sum(i not in seen for i in range(len(writes))), 'never ran;', sum(v[1] == 0 for v in seen.values()), 'ran and never changed a value')
