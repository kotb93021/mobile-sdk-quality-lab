"""Requirement checks for the practice comparison.

Equal times are expired. An earlier current time is not. A later current
time is expired. These expected values are written here. They are not
computed by calling the function under test.
"""

import sys

try:
    from expiry import is_expired
except Exception:
    sys.exit(125)

cases = (
    ("equal", 1000, 1000, True),
    ("before", 999, 1000, False),
    ("after", 1001, 1000, True),
)

failed = False
for name, current, expiry, expected in cases:
    actual = is_expired(current, expiry)
    if actual is not expected:
        print(f"FAIL {name} expected {expected} actual {actual}")
        failed = True

if failed:
    sys.exit(1)
print("PASS")
sys.exit(0)
