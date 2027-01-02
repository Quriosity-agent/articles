#!/usr/bin/env python3
# Breaks Windfall's Navi 32 start-up code (amdgpu/gfx11.cpp) in one place at a time and runs the project's own simulator on it.
#   delete  one register write is left out
#   driver  one register's offset is one too high, in the driver only
#   both    the same wrong offset in the driver and in the simulator, as if the header that both read were wrong
# Usage: mutate.py CHECKOUT LINUX_HEADERS WORKDIR OUT.csv [--jobs N] [--only KIND] [--sample N]
import argparse, concurrent.futures as cf, csv, os, re, shutil, signal, subprocess, sys, time
ap = argparse.ArgumentParser()
ap.add_argument('src'); ap.add_argument('linux'); ap.add_argument('work'); ap.add_argument('out')
ap.add_argument('--jobs', type=int, default=6); ap.add_argument('--only'); ap.add_argument('--sample', type=int)
a = ap.parse_args()
src, work = os.path.abspath(a.src), os.path.abspath(a.work)
amd = os.path.join(os.path.abspath(a.linux), 'drivers/gpu/drm/amd')
flags = ['-DWINDFALL_SIM_CLOCK', '-std=c++20', '-O1', '-g', '-w', '-fsanitize=address,undefined', '-DNAVI33=0', '-I' + src + '/amdgpu',
         '-I' + src + '/displays', '-I' + src + '/include', '-isystem', amd + '/include', '-isystem', amd, '-pthread']
cxx = ['nice', '-n', '10', 'clang++'] + flags
driver = open(src + '/amdgpu/gfx11.cpp', encoding='utf-8').read()
sim = open(src + '/amdgpu/gfx11_sim.cpp', encoding='utf-8').read()

def run(cmd, **k): return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace', **k)
def close(text, at):  # index behind the parenthesis that closes the one at `at`
    depth = 0
    for i in range(at, len(text)):
        depth += (text[i] == '(') - (text[i] == ')')
        if depth == 0: return i + 1
    raise ValueError
def function_at(pos):
    names = [m for m in re.finditer(r'^(?:template <class T> )?(?:static )?(?:bool|void|int|uint32_t) (\w+)\([^;]*\{\s*$|^#define (\w+_HUB)\(', driver, re.M) if m.start() < pos]
    return (names[-1].group(1) or names[-1].group(2)) if names else 'Gpu'

writes = []  # (start, end, line, first argument)
for m in re.finditer(r'(?:\bg\.|\(g\)\.|(?<![\w.]))wr\(', driver):
    line_start = driver.rfind('\n', 0, m.start()) + 1
    if re.match(r'\s*(//|void wr)', driver[line_start:]): continue
    o = m.end() - 1; e = close(driver, o); arg = driver[o + 1:e - 1]
    d = 0
    for i, c in enumerate(arg):
        d += (c in '([{') - (c in ')]}')
        if c == ',' and d == 0: break
    writes.append((m.start(), e, driver.count('\n', 0, m.start()) + 1, arg[:i].strip()))

macros = set(re.findall(r'^#define (reg\w+) ', run(['clang++'] + flags + ['-dM', '-E', src + '/amdgpu/gfx11.cpp']).stdout, re.M))
alias = {'cmd': ['MP0_SMN_C2PMSG_64'], 'wptrReg': ['MP0_SMN_C2PMSG_67'], 'response': ['MP1_SMN_C2PMSG_90', 'MP1_SMN_C2PMSG_54'], 'argument': ['MP1_SMN_C2PMSG_82'],
         'message': ['MP1_SMN_C2PMSG_66'], 'scratch': ['SCRATCH_REG0'], 'safe': ['RLC_SAFE_MODE'], 'over': ['RLC_CGTT_MGCG_OVERRIDE'], 'f32': ['SDMA0_F32_CNTL'],
         'reg': ['CP_ME_CNTL', 'CP_MEC_RS64_CNTL'], 'r': ['SDMA0_QUEUE0_RB_RPTR', 'SDMA0_QUEUE0_RB_RPTR_HI', 'SDMA0_RLC_CGCG_CTRL', 'SDMA1_RLC_CGCG_CTRL']}
regs, unknown = {}, []
for s, e, line, arg in writes:
    m = re.match(r'(REG\((\w+), (P##)?(\w+)\)|SDMA\((\w+)\)|(\w+))', arg)
    if m.group(5): names = ['SDMA0_' + m.group(5)]
    elif m.group(4): names = [p + m.group(4) for p in ('GC', 'MM')] if m.group(3) else [m.group(4)]
    else: names = alias.get(m.group(6), [])
    good = [n for n in names if 'reg' + n in macros]
    if not good: unknown.append((line, arg))
    for n in good: regs.setdefault(n, line)
print('register writes in the source:', len(writes), ' registers written by name:', len(regs), ' not resolved:', unknown, flush=True)

def shifted(text, name):  # behind the last #include at the top of the file
    at = list(re.finditer(r'^#include .*$', text[:text.index('\nnamespace ')], re.M))[-1].end()
    at = text.index('\n', text.index('#endif', at)) if text[at:].lstrip().startswith('#endif') else at
    return text[:at] + f'\nenum : unsigned {{ right_{name} = reg{name} }};\n#undef reg{name}\n#define reg{name} (right_{name} + 1u)\n' + text[at:]

tasks = [('baseline', 0, '', '')]
tasks += [('delete', line, driver[s:e], (s, e)) for s, e, line, arg in writes]
tasks += [(k, line, n, n) for k in ('driver', 'both') for n, line in regs.items()]
if a.only: tasks = [t for t in tasks if t[0] in ('baseline', a.only)]
if a.sample: tasks = tasks[:1] + tasks[1::max(1, len(tasks) // a.sample)]

os.makedirs(work, exist_ok=True)
others = sorted(os.path.join(src, 'displays', f) for f in os.listdir(src + '/displays') if f.endswith('.cpp')) + [src + '/amdgpu/video_server.cpp', src + '/amdgpu/gfx11_sim.cpp']
base = []
with cf.ThreadPoolExecutor(a.jobs) as pool:
    for f in others: base.append((f, work + '/base_' + os.path.basename(f) + '.o'))
    for r in pool.map(lambda p: run(cxx + ['-c', p[0], '-o', p[1]]), base):
        if r.returncode: sys.exit(r.stdout[-2000:])

def one(i):
    kind, line, what, arg = tasks[i]; d = f'{work}/m{i}'; shutil.rmtree(d, ignore_errors=True); os.makedirs(d + '/fw'); t0 = time.time()
    code = driver if kind == 'baseline' else driver[:arg[0]] + '((void)0)' + driver[arg[1]:] if kind == 'delete' else shifted(driver, arg)
    open(d + '/gfx11.cpp', 'w', encoding='utf-8').write(code)
    r = run(cxx + ['-c', d + '/gfx11.cpp', '-o', d + '/gfx11.o']); objects = [o for f, o in base]
    if r.returncode == 0 and kind == 'both':
        open(d + '/gfx11_sim.cpp', 'w', encoding='utf-8').write(shifted(sim, arg))
        r = run(cxx + ['-c', d + '/gfx11_sim.cpp', '-o', d + '/sim.o']); objects = [o for f, o in base if not f.endswith('gfx11_sim.cpp')] + [d + '/sim.o']
    if r.returncode == 0: r = run(cxx + objects + [d + '/gfx11.o', '-o', d + '/sim'])
    if r.returncode: shutil.rmtree(d); return [kind, line, what, 'does not compile', r.stdout.strip().split('\n')[0][-160:], round(time.time() - t0, 1)]
    p = subprocess.Popen(['nice', '-n', '10', d + '/sim', d + '/fw'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace', start_new_session=True)
    first, outcome, scene, end = '', 'not noticed', '', time.time() + 60
    import threading
    timer = threading.Timer(60, lambda: os.killpg(p.pid, signal.SIGKILL)); timer.start()
    for l in p.stdout:
        if l.startswith('--- '): scene = l[4:].strip()
        if l.startswith('SIM: ') and not first: first = l[5:].strip()
        if l.startswith('SIM FAIL') or 'ERROR: AddressSanitizer' in l or 'runtime error:' in l:
            outcome = 'noticed'; first = first or l.strip(); break
    try: os.killpg(p.pid, signal.SIGKILL) if outcome == 'noticed' else None
    except ProcessLookupError: pass
    code = p.wait(); timer.cancel()
    if outcome != 'noticed' and code: outcome, first = 'noticed', first or (f'timeout' if time.time() > end else f'exit {code}')
    shutil.rmtree(d)
    return [kind, line, what, outcome, (f'{scene}: ' if scene and outcome == 'noticed' else '') + first, round(time.time() - t0, 1)]

t0 = time.time(); rows = [None] * len(tasks)
with cf.ThreadPoolExecutor(a.jobs) as pool:
    for n, (i, row) in enumerate(zip(range(len(tasks)), pool.map(one, range(len(tasks))))):
        rows[i] = row
        if i == 0 and row[3] != 'not noticed': sys.exit(f'the unchanged code fails: {row}')
        if n % 40 == 0: print(n, '/', len(tasks), round(time.time() - t0), 's', flush=True)
with open(a.out, 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['kind', 'line', 'function', 'changed', 'result', 'first message', 'seconds'])
    for k, line, what, res, msg, sec in rows:
        pos = sum(len(x) + 1 for x in driver.split('\n')[:max(0, line - 1)])
        w.writerow([k, line, function_at(pos + 1) if line else '', re.sub(r'\s+', ' ', what), res, msg, sec])
import collections
c = collections.Counter((r[0], r[3]) for r in rows); print(dict(c), round(time.time() - t0), 's')
