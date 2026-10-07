import csv
from datetime import datetime

file_path = './TradingServer/tradingDatabase.csv'
fieldnames = ['transaction_id', 'timestamp', 'account_id', 'amount', 'type']

def initialize_db():
    """Create the CSV file and write headers if it doesn't exist."""
    try:
        with open(file_path, 'x', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
    except FileExistsError:
        pass

def add_transaction(tx_id, account_id, amount, tx_type):
    """Append a single transactional record safely."""
    initialize_db()
    record = {
        'transaction_id': tx_id,
        'timestamp': datetime.now().isoformat(),
        'account_id': account_id,
        'amount': amount,
        'type': tx_type
    }
    with open(file_path, 'a', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writerow(record)

# alter to use socket to connect to the lp once built
add_transaction('t1001', 'acc_123', 150.75, 'CREDIT')
