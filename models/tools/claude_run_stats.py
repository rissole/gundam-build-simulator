#!/usr/bin/env python3
"""Claude agent context sizes and token spend, from Claude Code's own session logs.

  python3 models/tools/claude_run_stats.py               # unfinished agents active in the last 30 min
  python3 models/tools/claude_run_stats.py --minutes 120
  python3 models/tools/claude_run_stats.py --days 3      # spend per role, then the top agents
  python3 models/tools/claude_run_stats.py --days 3 --top 30

Weighted tokens (Wt) count each kind at its API price relative to uncached input:
cache read 0.1, cache write 1.25 (5 min) or 2 (1 h), output 5. They ignore price
differences between models. Read% is the share of Wt spent rereading history.
Flags: HAND OFF = at or over --limit (default 200k context); near = over 80% of it.
Limits come from the token rules in design/game/christmas-swarm-plan.md.
"""
import argparse, collections, glob, json, os, re, subprocess, time


def project_dir():
    # Worktrees share the main checkout's log folder.
    here = os.path.dirname(os.path.abspath(__file__))
    common = subprocess.check_output(
        ['git', '-C', here, 'rev-parse', '--path-format=absolute', '--git-common-dir'],
        text=True).strip()
    slug = re.sub(r'[^A-Za-z0-9]', '-', os.path.dirname(common))
    return os.path.expanduser(f'~/.claude/projects/{slug}')


def stats(path):
    calls = {}  # one API reply spans several log lines; keep its last usage
    with open(path, errors='ignore') as log:
        for line in log:
            if '"usage"' not in line:
                continue
            try:
                e = json.loads(line)
            except ValueError:
                continue  # a line still being written
            m = e.get('message')
            if e.get('type') == 'assistant' and isinstance(m, dict) and m.get('usage') \
                    and m.get('model') != '<synthetic>':
                calls[m.get('id')] = m['usage']
    if not calls:
        return None
    read = write = fresh = out = 0
    ctxs = []
    for u in calls.values():
        r, w, i, o = (u.get(k) or 0 for k in (
            'cache_read_input_tokens', 'cache_creation_input_tokens',
            'input_tokens', 'output_tokens'))
        hour = (u.get('cache_creation') or {}).get('ephemeral_1h_input_tokens') or 0
        read += r * 0.1
        write += (w - hour) * 1.25 + hour * 2
        fresh += i
        out += o * 5
        ctxs.append(r + w + i)
    meta = {}
    if os.path.exists(path[:-6] + '.meta.json'):
        with open(path[:-6] + '.meta.json') as f:
            meta = json.load(f)
    sub = '/subagents/' in path
    return dict(role=meta.get('agentType', 'agent') if sub else 'main session',
                name=meta.get('description') or os.path.basename(path)[:14],
                done=bool(meta.get('finished')), turns=len(ctxs), now=ctxs[-1],
                mean=sum(ctxs) / len(ctxs), read=read, wt=read + write + fresh + out,
                idle=(time.time() - os.path.getmtime(path)) / 60)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--minutes', type=float, default=30)
    ap.add_argument('--days', type=float)
    ap.add_argument('--limit', type=float, default=200, help='context limit in k tokens')
    ap.add_argument('--top', type=int, default=15)
    a = ap.parse_args()
    root = project_dir()
    since = time.time() - (a.days * 86400 if a.days else a.minutes * 60)
    files = [f for f in glob.glob(f'{root}/**/*.jsonl', recursive=True)
             if os.path.getmtime(f) >= since]
    rows = [s for s in map(stats, files) if s]
    if not a.days:
        rows = [s for s in rows if not s['done']]
    if not rows:
        print(f'no agents in that period under {root}')
        return
    if a.days:
        roles = collections.defaultdict(list)
        for s in rows:
            roles[s['role']].append(s)
        total = sum(s['wt'] for s in rows)
        print(f"{'Role':20s} {'Agents':>6s} {'Turns':>6s} {'Mean ctx':>8s} {'Wt':>7s} {'Share':>5s} {'Read%':>5s}")
        for role, g in sorted(roles.items(), key=lambda kv: -sum(s['wt'] for s in kv[1])):
            turns, wt = sum(s['turns'] for s in g), sum(s['wt'] for s in g)
            mean = sum(s['mean'] * s['turns'] for s in g) / turns
            print(f"{role[:20]:20s} {len(g):6d} {turns:6d} {mean/1e3:7.0f}k {wt/1e6:6.1f}M"
                  f" {wt/total:5.0%} {sum(s['read'] for s in g)/wt:5.0%}")
        print()
        rows = sorted(rows, key=lambda s: -s['wt'])[:a.top]
    else:
        rows.sort(key=lambda s: -s['now'])
    print(f"{'Ctx now':>7s} {'Mean':>5s} {'Turns':>5s} {'Wt':>6s} {'Idle':>6s}  {'Flag':8s} Role / task")
    for s in rows:
        k = s['now'] / 1e3
        flag = 'done' if s['done'] else 'HAND OFF' if k >= a.limit else 'near' if k >= a.limit * .8 else ''
        print(f"{k:6.0f}k {s['mean']/1e3:4.0f}k {s['turns']:5d} {s['wt']/1e6:5.1f}M {s['idle']:5.0f}m"
              f"  {flag:8s} {s['role']} / {s['name']}")


if __name__ == '__main__':
    main()
