"""Head sensors in assembly position."""
import sys
sys.path.insert(0, 'models/head/src')
from head import stock

stock('head_sensors', (633, 637, 652))
