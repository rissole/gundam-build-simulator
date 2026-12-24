"""Compare a generated file with its recipe's output on any computer."""
import math
import re

NUMBER = re.compile(r"-?\d+\.\d+(?:[eE][-+]?\d+)?|-?\d+[eE][-+]?\d+")


def same_text(written: str, made: str) -> bool:
    """Equal text, except that decimals may differ by a billionth: macOS and Linux
    round the last digit of sines and cosines differently."""
    if written == made:
        return True
    if NUMBER.sub("#", written) != NUMBER.sub("#", made):
        return False
    return all(math.isclose(float(a), float(b), rel_tol=1e-9, abs_tol=1e-9)
               for a, b in zip(NUMBER.findall(written), NUMBER.findall(made)))
