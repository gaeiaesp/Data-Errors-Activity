
import csv
import json
import os
from datetime import datetime

CSV_FILE = "products.csv"
INVENTORY_FILE = "inventory.json"
TRANSACTIONS_FILE = "transactions.json"

def load_inventory():
    # Load saved inventory if it already exists
    if os.path.exists(INVENTORY_FILE):
        try:
            with open(INVENTORY_FILE, "r") as file:
                return json.load(file)
        except (json.JSONDecodeError, OSError):
            print("Error reading inventory file.")
            return []

    products = []

    try:
        with open(CSV_FILE, "r", newline="") as file:
            reader = csv.DictReader(file)

            for row in reader:
                product = {
                    "product_id": row["product_id"],
                    "product_name": row["product_name"],
                    "price": float(row["price"]),
                    "stock": int(row["stock"])
                }

                products.append(product)

    except FileNotFoundError:
        print("Products CSV file not found.")

    return products


def save_inventory(products):
    with open(INVENTORY_FILE, "w") as file:
        json.dump(products, file, indent=4)


def load_transactions():
    if os.path.exists(TRANSACTIONS_FILE):
        try:
            with open(TRANSACTIONS_FILE, "r") as file:
                return json.load(file)
        except (json.JSONDecodeError, OSError):
            print("Error reading transactions file.")

    return []


def save_transactions(transactions):
    with open(TRANSACTIONS_FILE, "w") as file:
        json.dump(transactions, file, indent=4)


def display_products(products):
    print("\n========== AVAILABLE PRODUCTS ==========")

    print(f"{'ID':<10}{'Product':<18}{'Price':<12}{'Stock':<10}")
    print("-" * 50)

    for product in products:
        print(
            f"{product['product_id']:<10}"
            f"{product['product_name']:<18}"
            f"₱{product['price']:<11,.2f}"
            f"{product['stock']:<10}"
        )

    print("=" * 50)


def calculate_discount(total):
    if total >= 10000:
        return 0.15
    elif total >= 5000:
        return 0.10
    elif total >= 2000:
        return 0.05
    else:
        return 0


def process_purchase(products, transactions):

    purchased_items = []

    try:
        if not products:
            raise ValueError("No products available.")

        while True:
            display_products(products)

            product_id = input(
                "\nEnter Product ID (or DONE to finish): "
            ).strip().upper()

            if product_id == "DONE":
                break

            product = next(
                (p for p in products
                 if p["product_id"] == product_id),
                None
            )

            if product is None:
                raise ValueError("Invalid product ID.")

            quantity = int(input("Enter quantity: "))

            if quantity <= 0:
                raise ValueError("Quantity must be greater than zero.")

            if quantity > product["stock"]:
                raise ValueError(
                    f"Insufficient stock! Available: {product['stock']}"
                )

            existing_item = next(
                (item for item in purchased_items
                 if item["product_id"] == product_id),
                None
            )

            current_quantity = (
                existing_item["quantity"] if existing_item else 0
            )

            if current_quantity + quantity > product["stock"]:
                raise ValueError("Requested quantity exceeds available stock.")

            if existing_item:
                existing_item["quantity"] += quantity
                existing_item["subtotal"] = (
                    existing_item["quantity"] * product["price"]
                )
            else:
                purchased_items.append({
                    "product_id": product["product_id"],
                    "product_name": product["product_name"],
                    "price": product["price"],
                    "quantity": quantity,
                    "subtotal": product["price"] * quantity
                })

            print("Product successfully added to cart!")

        if not purchased_items:
            print("Purchase cancelled. No items selected.")
            return

        total = sum(
            item["subtotal"] for item in purchased_items
        )

        discount_rate = calculate_discount(total)
        discount_amount = total * discount_rate
        final_total = total - discount_amount

        for item in purchased_items:
            for product in products:
                if product["product_id"] == item["product_id"]:
                    product["stock"] -= item["quantity"]

        transaction = {
            "transaction_id": "TRX-" + datetime.now().strftime(
                "%Y%m%d%H%M%S%f"
            ),
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "items": purchased_items,
            "total": round(total, 2),
            "discount_rate": discount_rate,
            "discount_amount": round(discount_amount, 2),
            "final_total": round(final_total, 2)
        }

        transactions.append(transaction)

        save_inventory(products)
        save_transactions(transactions)

        generate_receipt(transaction)

        print("\nTransaction completed successfully!")

    except ValueError as error:
        print("\nTransaction Error:", error)
        print("Please try again. The program will continue.")

    except Exception as error:
        print("\nUnexpected error:", error)
        print("Please try again.")


def generate_receipt(transaction):

    print("\n" + "=" * 50)
    print("          COMPUTER ACCESSORIES STORE")
    print("                  RECEIPT")
    print("=" * 50)

    print("Transaction ID:", transaction["transaction_id"])
    print("Date:", transaction["date"])

    print("-" * 50)
    print(f"{'Product':<18}{'Qty':<6}{'Price':<12}{'Subtotal'}")
    print("-" * 50)

    for item in transaction["items"]:
        print(
            f"{item['product_name']:<18}"
            f"{item['quantity']:<6}"
            f"₱{item['price']:<11,.2f}"
            f"₱{item['subtotal']:,.2f}"
        )

    print("-" * 50)

    print(f"Total Purchase:   ₱{transaction['total']:,.2f}")
    print(
        f"Discount ({transaction['discount_rate'] * 100:.0f}%):"
        f"      ₱{transaction['discount_amount']:,.2f}"
    )
    print(f"FINAL TOTAL:      ₱{transaction['final_total']:,.2f}")

    print("=" * 50)
    print("       Thank you for shopping!")
    print("=" * 50)


def restock_product(products):

    try:
        product_id = input("\nEnter Product ID: ").strip().upper()

        product = next(
            (p for p in products
             if p["product_id"] == product_id),
            None
        )

        if product is None:
            raise ValueError("Product does not exist.")

        quantity = int(input("Enter quantity to add: "))

        if quantity <= 0:
            raise ValueError("Restock quantity must be positive.")

        product["stock"] += quantity

        save_inventory(products)

        print("\nStock successfully updated!")
        print("Product:", product["product_name"])
        print("New stock:", product["stock"])

    except ValueError as error:
        print("\nRestocking Error:", error)
        print("Please try again.")


def sales_summary(transactions):

    print("\n========== SALES SUMMARY ==========")

    if not transactions:
        print("No sales transactions recorded.")
        return

    total_sales = 0
    total_discount = 0
    total_items_sold = 0

    product_sales = {}

    for transaction in transactions:

        total_sales += transaction["final_total"]
        total_discount += transaction["discount_amount"]

        for item in transaction["items"]:

            total_items_sold += item["quantity"]

            name = item["product_name"]

            if name not in product_sales:
                product_sales[name] = {
                    "quantity": 0,
                    "sales": 0
                }

            product_sales[name]["quantity"] += item["quantity"]
            product_sales[name]["sales"] += item["subtotal"]

    print("Total Transactions:", len(transactions))
    print("Total Items Sold:", total_items_sold)
    print(f"Total Discounts: ₱{total_discount:,.2f}")
    print(f"Total Revenue: ₱{total_sales:,.2f}")

    print("\n========== PRODUCT SALES ==========")

    for name, data in product_sales.items():
        print("\nProduct:", name)
        print("Quantity Sold:", data["quantity"])
        print(f"Sales: ₱{data['sales']:,.2f}")

    print("\n===================================")


def main():

    products = load_inventory()
    transactions = load_transactions()

    while True:

        print("\n===================================")
        print(" COMPUTER ACCESSORIES STORE SYSTEM")
        print("===================================")

        print("[1] Display Available Products")
        print("[2] Purchase Products")
        print("[3] Restock Products (Admin)")
        print("[4] Generate Sales Summary")
        print("[5] Exit")

        print("===================================")

        try:
            choice = input("Enter your choice: ").strip()

            if choice == "1":

                display_products(products)

            elif choice == "2":

                process_purchase(products, transactions)

            elif choice == "3":

                restock_product(products)

            elif choice == "4":

                sales_summary(transactions)

            elif choice == "5":

                print("\nThank you for using the system!")
                print("Program terminated.")
                break

            else:
                raise ValueError("Invalid menu choice.")

        except ValueError as error:
            print("\nInput Error:", error)
            print("Please select a valid option.")

        except Exception as error:
            print("\nSystem Error:", error)
            print("The program will continue running.")

if __name__ == "__main__":
    main()