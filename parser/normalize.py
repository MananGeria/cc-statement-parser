from datetime import datetime
import dateutil.parser as dparser


def parse_date_to_iso(s: str):
    try:
        return dparser.parse(s).date().isoformat()
    except Exception:
        return s


def parse_amount(s: str):
    try:
        return float(s.replace('$', '').replace(',', '').strip())
    except Exception:
        return s
