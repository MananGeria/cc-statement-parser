import re
from typing import Dict, List
from .extract import extract_text_from_pdf, extract_pages
from datetime import datetime
import dateutil.parser as dparser


def normalize_date(s: str):
    try:
        return dparser.parse(s, dayfirst=False).date().isoformat()
    except Exception:
        return s.strip()


def normalize_amount(s: str):
    s = s.replace(',', '').replace('$', '').strip()
    try:
        return float(s)
    except Exception:
        return s


def detect_issuer_from_pages(pages: List[Dict]) -> str:
    joined = "\n".join([p.get('text','') for p in pages]).lower()
    if "chase" in joined:
        return "Chase"
    if "american express" in joined or "amex" in joined:
        return "American Express"
    if "citi" in joined:
        return "Citi"
    if "bank of america" in joined or "boa" in joined:
        return "Bank of America"
    if "capital one" in joined or "capitalone" in joined:
        return "Capital One"
    return "Unknown"


def parse_basic_fields_from_pages(pages: List[Dict]) -> Dict:
    joined = "\n".join([p.get('text','') for p in pages])
    out = {
        "issuer": detect_issuer_from_pages(pages),
        "card_last4": None,
        "card_variant": None,
        "billing_cycle": None,
        "payment_due_date": None,
        "transactions": [],
    }

    # last 4 digits heuristic (look for 'ending in XXXX' or 'Account ending in')
    m = re.search(r"(ending in|acct(?:ount)? ending in|account#|account number).{0,30}(\d{4})", joined, re.IGNORECASE)
    if m:
        out["card_last4"] = m.groups()[-1]

    # payment due date heuristic
    m = re.search(r"due date[:\s]*([A-Za-z0-9,\s/\-]+)", joined, re.IGNORECASE)
    if m:
        out["payment_due_date"] = normalize_date(m.group(1).strip())

    # billing cycle heuristic
    m = re.search(r"billing cycle[:\s]*([A-Za-z0-9,\s/\-to]+)", joined, re.IGNORECASE)
    if m:
        out["billing_cycle"] = m.group(1).strip()

    # transactions: prefer table extraction
    for p in pages:
        if p.get('tables'):
            for t in p['tables']:
                # try to map rows that look like date/desc/amount
                for row in t:
                    if not row:
                        continue
                    row_text = ' '.join([str(c) for c in row if c])
                    tx_re = re.compile(r"(\d{1,2}/\d{1,2}/\d{2,4}|[A-Za-z]{3}\s+\d{1,2})\s+(.+?)\s+(-?\$?\d[\d,\.\-]*)$")
                    m = tx_re.search(row_text)
                    if m:
                        out['transactions'].append({
                            'date': normalize_date(m.group(1)),
                            'description': m.group(2).strip(),
                            'amount': normalize_amount(m.group(3)),
                        })

    # fallback: regex over raw text
    if not out['transactions']:
        lines = joined.splitlines()
        tx_re = re.compile(r"(\d{1,2}/\d{1,2}/\d{2,4}|[A-Za-z]{3}\s+\d{1,2})\s+(.+?)\s+(-?\$?\d[\d,\.]*)$")
        for ln in lines:
            m = tx_re.search(ln)
            if m:
                out['transactions'].append({
                    'date': normalize_date(m.group(1)),
                    'description': m.group(2).strip(),
                    'amount': normalize_amount(m.group(3)),
                })

    return out


def parse_file(path: str) -> Dict:
    pages = extract_pages(path, use_ocr=True)
    out = parse_basic_fields_from_pages(pages)
    # add simple confidence: number of transactions found
    out['_meta'] = {'pages': len(pages), 'transactions_extracted': len(out.get('transactions', []))}
    return out


# Issuer-specific parser placeholders (can be expanded with rules)
def parse_chase(pages: List[Dict]) -> Dict:
    data = parse_basic_fields_from_pages(pages)
    # try to detect variant keywords
    joined = "\n".join([p.get('text','') for p in pages]).lower()
    if 'sapphire' in joined:
        data['card_variant'] = 'Chase Sapphire'
    elif 'freedom' in joined:
        data['card_variant'] = 'Chase Freedom'
    else:
        data['card_variant'] = 'Chase'
    return data


def parse_amex(pages: List[Dict]) -> Dict:
    data = parse_basic_fields_from_pages(pages)
    joined = "\n".join([p.get('text','') for p in pages]).lower()
    if 'platinum' in joined:
        data['card_variant'] = 'Amex Platinum'
    elif 'gold' in joined:
        data['card_variant'] = 'Amex Gold'
    else:
        data['card_variant'] = 'American Express'
    return data


def parse_citi(pages: List[Dict]) -> Dict:
    data = parse_basic_fields_from_pages(pages)
    data['card_variant'] = 'Citi'
    return data


def parse_bofa(pages: List[Dict]) -> Dict:
    data = parse_basic_fields_from_pages(pages)
    data['card_variant'] = 'Bank of America'
    return data


def parse_capitalone(pages: List[Dict]) -> Dict:
    data = parse_basic_fields_from_pages(pages)
    data['card_variant'] = 'Capital One'
    return data


def parse_file(path: str) -> Dict:
    """Top-level parse dispatcher: extract pages, detect issuer, call issuer-specific parser, save metadata."""
    pages = extract_pages(path, use_ocr=True)
    issuer = detect_issuer_from_pages(pages)
    if issuer == 'Chase':
        out = parse_chase(pages)
    elif issuer == 'American Express':
        out = parse_amex(pages)
    elif issuer == 'Citi':
        out = parse_citi(pages)
    elif issuer == 'Bank of America':
        out = parse_bofa(pages)
    elif issuer == 'Capital One':
        out = parse_capitalone(pages)
    else:
        out = parse_basic_fields_from_pages(pages)

    out['_meta'] = {'pages': len(pages), 'transactions_extracted': len(out.get('transactions', [])), 'issuer_detected': issuer}
    return out

