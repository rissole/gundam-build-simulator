"""One round of an Astra run on the head: the arm's runner (models/arms/src/run.py) on this folder.

    python3 models/head/src/run.py RUN                 build, check, save, sheet: models/head/output/RUN.jpg
    python3 models/head/src/run.py RUN only 101 102    those parts alone, nothing saved: models/head/work/RUN/only.png
    python3 models/head/src/run.py RUN look 101        those of the saved .blend from four sides, large: models/head/work/RUN/look.jpg
    python3 models/head/src/run.py RUN start           models/head/work/RUN/start.jpg, and facts.txt beside it
The whole log: models/head/work/RUN/log.txt
"""
import os
_ARM = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../arms/src/run.py'); _t = open(_ARM, encoding='utf-8').read()
for _a, _b in (("'models/arms'", "'models/head'"), ("'arms.py'", "'head.py'"), ("add('arms')", "add('head')"), ("'AR-'", "'HD-'")):
    assert _a in _t, _a; _t = _t.replace(_a, _b)
exec(compile(_t, _ARM, 'exec'))
