#!/usr/bin/env python3
"""Codex (Astra) quota check and per-run token stats, from Codex's own session logs.

  python3 models/tools/codex_run_stats.py --quota        # 5 h and weekly use now
  python3 models/tools/codex_run_stats.py [N]            # last N runs (default 5)
  python3 models/tools/codex_run_stats.py --day 2026/12/20

Est% is the 5 h Plus-window cost fitted on 2026-12-20 (see
design/game/astra-ways-of-working.md): 2.4 per M cached input + 37 per M uncached
input + 0.25 per k output. Polls counts calls that only check a background job.
"""
import glob, json, os, re, sys, time

ROOT = os.path.expanduser('~/.codex/sessions')


def rate_limits(path):
    rl = {}
    for line in open(path):
        if '"rate_limits"' in line:
            r = json.loads(line)['payload'].get('rate_limits') or {}
            for k in ('primary', 'secondary'):
                if r.get(k):
                    rl[k] = r[k]
    return rl


def quota():
    files = sorted(glob.glob(f'{ROOT}/*/*/*/rollout-*.jsonl'), key=os.path.getmtime)
    for f in reversed(files):
        rl = rate_limits(f)
        if rl:
            break
    print('latest run:', os.path.basename(f)[8:27])
    for k, name in (('primary', '5 h'), ('secondary', 'weekly')):
        r = rl.get(k)
        if not r:
            continue
        left = r['resets_at'] - time.time()
        used = r['used_percent'] if left > 0 else 0
        print(f"{name:7s} {used:4.0f}% used, resets in {max(0, left) / 3600:.1f} h"
              f" ({time.strftime('%a %H:%M', time.localtime(r['resets_at']))})")


def stats(f):
    ctx, steps, cached, uncached, out, polls, images, comp = 0, 0, 0, 0, 0, 0, 0, 0
    used, brief, start, end = [], '', None, None
    for line in open(f):
        e = json.loads(line)
        p = e.get('payload') or {}
        t = e['type']
        start = start or e['timestamp'][11:16]
        end = e['timestamp'][11:16]
        if t == 'token_usage_record':
            u = p['usage']
            steps += 1
            ctx = max(ctx, u['input_tokens'])
            cached += u['cached_input_tokens']
            uncached += u['input_tokens'] - u['cached_input_tokens']
            out += u['output_tokens']
        elif t == 'compacted':
            comp += 1
        elif t == 'event_msg' and p.get('type') == 'token_count':
            r = (p.get('rate_limits') or {}).get('primary')
            if r:
                used.append(r['used_percent'])
        elif t == 'event_msg' and p.get('type') == 'item_completed' and not brief:
            it = p.get('item', {})
            if it.get('type') == 'UserMessage':
                text = ''.join(c.get('text', '') for c in it.get('content', []))
                m = re.search(r'([\w.-]+)\.md', text)
                brief = m.group(1) if m else text[:24]
        elif t == 'response_item' and p.get('type') == 'custom_tool_call':
            s = p.get('input', '')
            if re.search(r'write_stdin|sleep \d', s) or (re.search(r'tail[^;`]*\.log', s) and len(s) < 350):
                polls += 1
        elif t == 'response_item' and p.get('type') == 'custom_tool_call_output':
            o = p.get('output')
            if isinstance(o, list):
                images += sum(1 for x in o if x.get('type') == 'input_image')
    est = 2.4 * cached / 1e6 + 37 * uncached / 1e6 + 0.25 * out / 1e3
    delta = sum(max(0, b - a) for a, b in zip(used, used[1:]))
    mean = (cached + uncached) / max(steps, 1)
    print(f"{brief[:24]:24s} {start}-{end}Z steps {steps:3d} ctx mean {mean / 1e3:3.0f}k max {ctx / 1e3:3.0f}k"
          f"  cached {cached / 1e6:5.1f}M uncached {uncached / 1e3:4.0f}k out {out / 1e3:3.0f}k"
          f"  est {est:3.0f}%  5h +{delta:.0f}%  polls {polls} images {images} compactions {comp}")


if __name__ == '__main__':
    a = sys.argv[1:]
    if '--quota' in a:
        quota()
    elif '--day' in a:
        for f in sorted(glob.glob(f"{ROOT}/{a[a.index('--day') + 1]}/rollout-*.jsonl")):
            stats(f)
    else:
        n = int(a[0]) if a else 5
        for f in sorted(glob.glob(f'{ROOT}/*/*/*/rollout-*.jsonl'), key=os.path.getmtime)[-n:]:
            stats(f)
