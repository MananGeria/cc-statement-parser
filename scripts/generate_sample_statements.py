"""Generate synthetic credit card statement PDFs for testing."""
import argparse
from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import json



TEMPLATE = """
{issuer} Credit Card Statement

Account ending in {last4}
Billing cycle: {start} to {end}
Payment due date: {due}

Transactions
{transactions}

Total Balance: ${balance}
"""


def make_pdf(out_path: Path, issuer: str, last4: str, start: str, end: str, due: str, transactions: str, balance: str):
    c = canvas.Canvas(str(out_path), pagesize=letter)
    text = c.beginText(40, 700)
    for ln in TEMPLATE.format(issuer=issuer, last4=last4, start=start, end=end, due=due, transactions=transactions, balance=balance).splitlines():
        text.textLine(ln)
    c.drawText(text)
    c.save()


def write_label(out_dir: Path, filename: str, issuer: str, last4: str, start: str, end: str, due: str, txs: list, balance: str):
    lab = {
        'issuer': issuer,
        'card_last4': last4,
        'billing_cycle': f"{start} to {end}",
        'payment_due_date': due,
        'transactions': txs,
        'total_balance': balance,
    }
    with open(out_dir / f"{filename}.json", 'w', encoding='utf-8') as fh:
        json.dump(lab, fh, indent=2)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    txs_list = [
        {"date": "09/02/2025", "description": "Coffee Shop", "amount": -4.5},
        {"date": "09/03/2025", "description": "Grocery", "amount": -54.2},
        {"date": "09/05/2025", "description": "Gas Station", "amount": -23.1},
    ]
    txs = "\n".join([f"{t['date']} {t['description']} {t['amount']}" for t in txs_list])
    make_pdf(out_dir / "chase_sample.pdf", "Chase", "1234", "2025-09-01", "2025-09-30", "2025-10-25", txs, "-81.80")
    write_label(out_dir, 'chase_sample', 'Chase', '1234', '2025-09-01', '2025-09-30', '2025-10-25', txs_list, '-81.80')

    make_pdf(out_dir / "amex_sample.pdf", "American Express", "9876", "2025-09-01", "2025-09-30", "2025-10-25", txs, "-81.80")
    write_label(out_dir, 'amex_sample', 'American Express', '9876', '2025-09-01', '2025-09-30', '2025-10-25', txs_list, '-81.80')
    # additional issuers
    make_pdf(out_dir / "citi_sample.pdf", "Citi", "4321", "2025-09-01", "2025-09-30", "2025-10-25", txs, "-100.00")
    write_label(out_dir, 'citi_sample', 'Citi', '4321', '2025-09-01', '2025-09-30', '2025-10-25', txs_list, '-100.00')

    make_pdf(out_dir / "bofa_sample.pdf", "Bank of America", "2468", "2025-09-01", "2025-09-30", "2025-10-25", txs, "-60.00")
    write_label(out_dir, 'bofa_sample', 'Bank of America', '2468', '2025-09-01', '2025-09-30', '2025-10-25', txs_list, '-60.00')

    make_pdf(out_dir / "capitalone_sample.pdf", "Capital One", "1357", "2025-09-01", "2025-09-30", "2025-10-25", txs, "-45.00")
    write_label(out_dir, 'capitalone_sample', 'Capital One', '1357', '2025-09-01', '2025-09-30', '2025-10-25', txs_list, '-45.00')


if __name__ == "__main__":
    main()
