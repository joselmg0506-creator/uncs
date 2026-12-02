"""Automated Stock Exchange System.

Users create accounts, then place bids (buy orders) and asks (sell orders).
Each new order is matched against open orders for the same stock: a bid
matches an ask when the bidding price is greater than or equal to the asking
price. Every executed match is appended to trades.txt.

Run with:  python project.py
"""

TRADE_FILE = "trades.txt"


class Account:
    """A user of the exchange, with an automatically assigned unique ID."""

    next_id = 1

    def __init__(self, first_name, last_name, email):
        self.first_name = first_name
        self.last_name = last_name
        self.email = email
        self.user_id = str(Account.next_id)
        Account.next_id += 1


class Order:
    """An open order for a stock. amount is the quantity still unfilled."""

    def __init__(self, stock_name, price, amount, user_id):
        self.stock_name = stock_name
        self.price = price
        self.amount = amount
        self.user_id = user_id


class Bidding(Order):
    """An order to buy a stock at up to the given price."""


class Asking(Order):
    """An order to sell a stock at no less than the given price."""


def read_required(prompt):
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("This field cannot be empty.")


def read_email():
    while True:
        email = read_required("Email address: ")
        local, at, domain = email.partition("@")
        if local and at and "." in domain and " " not in email:
            return email
        print("Enter a valid email address, such as name@example.com.")


def create_account(accounts):
    first_name = read_required("First name: ")
    last_name = read_required("Last name: ")
    email = read_email()
    account = Account(first_name, last_name, email)
    accounts[account.user_id] = account
    print(f"Account created for {first_name} {last_name}. "
          f"Your user ID is {account.user_id}.")


def read_user_id(accounts):
    while True:
        user_id = input("User ID: ").strip()
        if user_id in accounts:
            return user_id
        print("Enter an ID from an account created in this session.")


def read_price():
    while True:
        try:
            price = float(input("Price: "))
        except ValueError:
            price = 0
        if price > 0 and price < float("inf"):
            return price
        print("Enter a positive price.")


def read_amount():
    while True:
        try:
            amount = int(input("Amount: "))
        except ValueError:
            amount = 0
        if amount > 0:
            return amount
        print("Enter a positive whole number.")


def read_order_details(accounts):
    user_id = read_user_id(accounts)
    stock_name = read_required("Stock name or symbol: ").upper()
    price = read_price()
    amount = read_amount()
    return stock_name, price, amount, user_id


def record_trade(bid, ask, amount):
    """Append the record before deducting the matched quantity."""
    with open(TRADE_FILE, "a") as trade_file:
        trade_file.write(
            f"Stock name: {bid.stock_name}\n"
            f"Number of orders: {amount}\n"
            f"Execution price: {bid.price}\n"
            f"Bidding user's ID: {bid.user_id}\n"
            f"Asking user's ID: {ask.user_id}\n\n"
        )


def match_order(order, bids, asks, is_bid):
    """Match the new order against compatible orders in arrival order."""
    if is_bid:
        opposite_orders = asks
    else:
        opposite_orders = bids

    # Use a copy because filled orders are removed from the live lists.
    for opposite_order in opposite_orders[:]:
        if is_bid:
            bid = order
            ask = opposite_order
        else:
            bid = opposite_order
            ask = order
        if bid.stock_name != ask.stock_name or bid.price < ask.price:
            continue

        if bid.amount <= ask.amount:
            amount = bid.amount
        else:
            amount = ask.amount
        try:
            record_trade(bid, ask, amount)
        except OSError:
            print("Could not save the trade record. This match was not executed.")
            break

        bid.amount -= amount
        ask.amount -= amount
        if bid.amount == 0:
            bids.remove(bid)
        if ask.amount == 0:
            asks.remove(ask)

        print(f"{amount} order(s) successfully has been executed at {bid.price}")
        if order.amount == 0:
            return

    print(f"Open quantity for this order: {order.amount}")


def main():
    accounts = {}
    bids = []
    asks = []

    while True:
        print("\nAutomated Stock Exchange System")
        print("A. Create an account")
        print("B. Make a stock bid")
        print("C. Make a stock ask")
        print("D. Exit the program")
        choice = input("Choose A, B, C, or D: ").strip().lower()

        if choice == "a":
            create_account(accounts)
        elif choice == "b" or choice == "c":
            if len(accounts) == 0:
                print("Create an account before placing an order.")
            else:
                stock_name, price, amount, user_id = read_order_details(accounts)
                if choice == "b":
                    bid = Bidding(stock_name, price, amount, user_id)
                    bids.append(bid)
                    match_order(bid, bids, asks, True)
                else:
                    ask = Asking(stock_name, price, amount, user_id)
                    asks.append(ask)
                    match_order(ask, bids, asks, False)
        elif choice == "d":
            print("Goodbye!")
            break
        else:
            print("Please choose A, B, C, or D.")


if __name__ == "__main__":
    main()
