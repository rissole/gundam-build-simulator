"""Head rings stock in assembly position."""
import sys
sys.path.insert(0, 'models/head/src')
from head import stock

stock('head_rings_stock', ('OR-1503', 'OR-169', 'OR-164'))
