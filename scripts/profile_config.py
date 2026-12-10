"""Single source of truth for the profile owner. Edit here, then re-run the scripts."""
from datetime import datetime, timedelta, timezone

USERNAME = "RTX08"
BIRTH = (2006, 4, 26)          # year, month, day
TELEGRAM = "DNA44"
BAGHDAD = timezone(timedelta(hours=3))   # Iraq: UTC+3, no daylight saving


def age_today() -> int:
    today = datetime.now(BAGHDAD).date()
    y, m, d = BIRTH
    return today.year - y - ((today.month, today.day) < (m, d))
