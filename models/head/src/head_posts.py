"""Head posts in assembly position."""
import sys
sys.path.insert(0, 'models/head/src')
from head import stock

stock('head_posts', ('HD-504-R', 'HD-504-L', 509))
