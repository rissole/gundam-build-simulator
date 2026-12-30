"""Head pins in assembly position."""
import sys
sys.path.insert(0, 'models/head/src')
from head import stock

stock('head_pins', ('B-008', 'N-24', 'D-04016'))
