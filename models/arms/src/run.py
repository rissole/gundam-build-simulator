"""One round of an Astra run on the arm: the boosters' runner (models/boosters/src/run.py) on this folder, with the same reading of the script and the same fence round its writing.

    python3 models/arms/src/run.py RUN                 build, check, save, sheet: models/arms/output/RUN.jpg
    python3 models/arms/src/run.py RUN only 252 255    those parts alone, nothing saved: models/arms/work/RUN/only.png
    python3 models/arms/src/run.py RUN look 252        those of the saved .blend from four sides, large: models/arms/work/RUN/look.jpg
    python3 models/arms/src/run.py RUN start           models/arms/work/RUN/start.jpg, and facts.txt beside it
The whole log: models/arms/work/RUN/log.txt
"""
import os
_AT = os.path.abspath(__file__); _SRC = os.path.join(os.path.dirname(_AT), '../../boosters/src/run.py')
_s = open(_SRC, encoding='utf-8').read()
for a, b in (('models/boosters', 'models/arms'), ('boosters.py', 'arms.py'), ("add('boosters')", "add('arms')"), ('BP-', 'AR-'),
             ("(['sandbox-exec',", "([*filter(None, [os.environ.get('SWARM_SLOT')]), 'sandbox-exec',"),
             ("if subprocess.run(['pgrep', '-x', 'Blender']", "if not os.environ.get('SWARM_SLOT') and subprocess.run(['pgrep', '-x', 'Blender']")):  # SWARM_SLOT: a command that waits for a free Blender slot, so two may run
    assert a in _s, a; _s = _s.replace(a, b)
exec(compile(_s, _AT, 'exec'))
