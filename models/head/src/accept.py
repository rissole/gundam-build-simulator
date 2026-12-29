"""Did a run on the head deliver what its brief asks? The arm's acceptance (models/arms/src/accept.py, whose first page says what it counts) on this folder.

    python3 models/head/src/accept.py RUN KB     the run passed the shape check as it stands, and its export has every number and copy within its limits
    python3 models/head/src/accept.py solids     is every solid of the head's design closed?
    python3 models/head/src/accept.py selftest   shows that it refuses what it should
"""
import os
_ARM = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../arms/src/accept.py'); _t = open(_ARM, encoding='utf-8').read()
_own = "*('models/arms/src/%s.py' % k for k in ('arms', 'design', 'edges', 'shape', 'run'))"          # what a pass stands on: the head's files, and the arm's that they read as text
_lent = "*('models/head/src/%s.py' % k for k in ('head', 'design', 'run', 'accept')), *('models/' 'arms/src/%s.py' % k for k in ('arms', 'edges', 'shape', 'run', 'accept')), 'design/' 'arms/parts/kit.py'"
assert _own in _t; _t = _t.replace(_own, _lent)
for _a, _b in (('models/arms/', 'models/head/'), ('design/arms/', 'design/head/')): assert _a in _t, _a; _t = _t.replace(_a, _b)
exec(compile(_t, _ARM, 'exec'))
