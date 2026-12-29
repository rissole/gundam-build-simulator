"""A head part as numbers, for whoever writes its shape: python3 models/head/src/facts.py RUN [101 102]. The arm's page (models/arms/src/facts.py) on the head's design; millimetres, robot axes."""
import os
_ARM = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../arms/src/facts.py'); _t = open(_ARM, encoding='utf-8').read(); assert "'AR-'" in _t
exec(compile(_t.replace("'AR-'", "'HD-'"), _ARM, 'exec'))
