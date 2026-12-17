"""
Command-line banking application supporting deposits, withdrawals, balance
inquiries, and inter-account transfers across Savings, Checking, and Money
Market accounts, backed by CSV storage.
"""

# Import helper functions that handle CSV loading/saving and account operations.
import banking_functions

# Filename used to load saved balances at startup and persist updates on exit.
ACCOUNTS_FILE = "accounts.csv"

# Introductory banner printed once when the user launches the application.
APP_BANNER = (
    "Welcome to Community Ledger Banking — manage your Savings, Checking, "
    "and Money Market accounts with automatic CSV balance persistence."
)


def main():
    """Initialize account data and run the interactive command-line menu."""
    # Show the welcome banner before prompting for any actions.
    print(APP_BANNER)

    # Load existing balances from the CSV file, or initialize defaults if missing.
    accounts = banking_functions.load_accounts(ACCOUNTS_FILE)

    # Keep prompting for actions until the user explicitly chooses to save and exit.
    while True:
        # Display available operations for the current session.
        print("\n=== Banking Menu ===")
        print("1. Deposit Money")
        print("2. Withdraw Money")
        print("3. View Account Balances")
        print("4. Transfer Between Accounts")
        print("5. Save and Exit")

        # Normalize whitespace so accidental leading or trailing spaces don't fail matching.
        choice = input("Enter your choice (1-5): ").strip()

        # Route the user's selection to the corresponding function in banking_functions.
        if choice == "1":
            banking_functions.deposit_money(accounts)
        elif choice == "2":
            banking_functions.withdraw_money(accounts)
        elif choice == "3":
            banking_functions.view_balances(accounts)
        elif choice == "4":
            banking_functions.transfer_money(accounts)
        elif choice == "5":
            # Write updated balances back to disk before terminating the loop.
            banking_functions.save_accounts(accounts, ACCOUNTS_FILE)
            print("Thank you for banking with us. Goodbye!")
            break
        else:
            # Handle any input outside choices 1 through 5 and re-display the menu.
            print("Invalid choice. Please enter a number from 1 to 5.")


# Execute main() only when this script is run directly rather than imported as a module.
if __name__ == "__main__":
    main()