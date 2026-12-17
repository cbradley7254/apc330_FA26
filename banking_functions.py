"""
Functions for loading, saving, and performing transactions across
savings, checking, and money market accounts.
"""

# Built-in module for reading and writing comma-separated balance data.
import csv

# Allowed account identifiers in display and persistence order.
VALID_ACCOUNTS = ("savings", "checking", "money_market")

# Human-readable labels used when prompting users or printing balances.
ACCOUNT_LABELS = {
    "savings": "Savings",
    "checking": "Checking",
    "money_market": "Money Market",
}

# Starting balances used when no saved CSV file exists yet.
DEFAULT_BALANCES = {
    "savings": 0.0,
    "checking": 0.0,
    "money_market": 0.0,
}


def get_amount(prompt_text="Enter amount: "):
    """Prompt the user for a positive number; return None if invalid."""
    # Remove outer whitespace and an optional leading '$' before parsing.
    raw = input(prompt_text).strip().replace("$", "")
    try:
        amount = float(raw)
    except ValueError:
        print("Invalid amount. Please enter a valid number.")
        return None

    # Disallow zero or negative values so transactions only move positive funds.
    if amount <= 0:
        print("Amount must be greater than zero.")
        return None

    # Round to two decimal places to keep dollar-and-cent values tidy.
    return round(amount, 2)


def choose_account(prompt_text="Choose account (savings, checking, money_market): "):
    """Prompt the user for one of the three account names; return None if invalid."""
    # Normalize casing, spaces, and surrounding whitespace to match VALID_ACCOUNTS.
    account = input(prompt_text).strip().lower().replace(" ", "_")
    if account in VALID_ACCOUNTS:
        return account

    print("Invalid account. Choose 'savings', 'checking', or 'money_market'.")
    return None


def load_accounts(file_name):
    """Load account balances from a CSV file, starting at 0.0 if missing."""
    # Start with a fresh copy of defaults so each load is independent.
    accounts = dict(DEFAULT_BALANCES)
    try:
        with open(file_name, "r", newline="") as file:
            reader = csv.reader(file)
            for row in reader:
                # Ignore empty lines or rows missing an account name or balance.
                if len(row) < 2:
                    continue
                account = row[0].strip().lower().replace(" ", "_")
                if account not in VALID_ACCOUNTS:
                    print(f"Skipping unknown account: '{row[0]}'.")
                    continue
                try:
                    accounts[account] = round(float(row[1].strip()), 2)
                except ValueError:
                    print(f"Skipping '{row[0]}': '{row[1]}' is not a valid balance.")
    except FileNotFoundError:
        # First-time run: return default zero balances until saved.
        return dict(DEFAULT_BALANCES)
    return accounts


def save_accounts(accounts, file_name):
    """Save account balances to a CSV file."""
    # newline="" prevents extra blank rows when writing CSV files on Windows.
    with open(file_name, "w", newline="") as file:
        writer = csv.writer(file)
        for account in VALID_ACCOUNTS:
            balance = round(accounts.get(account, 0.0), 2)
            writer.writerow([account, f"{balance:.2f}"])
    print("Account balances saved successfully!")


def view_balances(accounts):
    """Display the current balance for each account."""
    print("\nCurrent Account Balances:")
    for account in VALID_ACCOUNTS:
        label = ACCOUNT_LABELS[account]
        balance = accounts.get(account, 0.0)
        print(f"  {label}: ${balance:,.2f}")
    print()


def deposit_money(accounts):
    """Deposit money into a selected account."""
    account = choose_account("Deposit into (savings, checking, money_market): ")
    if not account:
        return

    amount = get_amount(f"Enter deposit amount for {ACCOUNT_LABELS[account]}: ")
    if amount is None:
        return

    # Add the deposit and re-round to keep cents consistent.
    accounts[account] = round(accounts[account] + amount, 2)
    print(
        f"Deposited ${amount:,.2f} into {ACCOUNT_LABELS[account]}. "
        f"New balance: ${accounts[account]:,.2f}."
    )


def withdraw_money(accounts):
    """Withdraw money if enough funds are available; warn and cancel otherwise."""
    account = choose_account("Withdraw from (savings, checking, money_market): ")
    if not account:
        return

    amount = get_amount(f"Enter withdrawal amount for {ACCOUNT_LABELS[account]}: ")
    if amount is None:
        return

    # Block withdrawals that exceed the current balance instead of overdrawing.
    if amount > accounts[account]:
        print(
            f"Warning: Insufficient funds in {ACCOUNT_LABELS[account]} "
            f"(available: ${accounts[account]:,.2f}). Transaction canceled."
        )
        return

    accounts[account] = round(accounts[account] - amount, 2)
    print(
        f"Withdrew ${amount:,.2f} from {ACCOUNT_LABELS[account]}. "
        f"New balance: ${accounts[account]:,.2f}."
    )


def transfer_money(accounts):
    """Transfer money between two accounts if the source account has enough funds."""
    source = choose_account("Transfer from (savings, checking, money_market): ")
    if not source:
        return

    destination = choose_account("Transfer to (savings, checking, money_market): ")
    if not destination:
        return

    # Avoid transferring an account's balance into itself.
    if source == destination:
        print("Source and destination accounts must be different.")
        return

    amount = get_amount("Enter transfer amount: ")
    if amount is None:
        return

    # Verify sufficient source funds before modifying either account balance.
    if amount > accounts[source]:
        print(
            f"Warning: Insufficient funds in {ACCOUNT_LABELS[source]} "
            f"(available: ${accounts[source]:,.2f}). Transfer canceled."
        )
        return

    accounts[source] = round(accounts[source] - amount, 2)
    accounts[destination] = round(accounts[destination] + amount, 2)
    print(
        f"Transferred ${amount:,.2f} from {ACCOUNT_LABELS[source]} "
        f"to {ACCOUNT_LABELS[destination]}."
    )