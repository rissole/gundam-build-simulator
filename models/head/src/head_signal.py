"""Head signal in assembly position."""
import sys
sys.path.insert(0, 'models/head/src')
from head import stock

stock('head_signal', (755, 756, 780))
