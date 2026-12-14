import argparse
from app import orders
from app.db import init_db


def main():
    parser = argparse.ArgumentParser(description="Order and delivery system")
    sub = parser.add_subparsers(dest="command", required=True)

    create = sub.add_parser("create", help="Create an order")
    create.add_argument("customer")
    create.add_argument("item")
    create.add_argument("quantity", type=int)
    create.add_argument("address")

    update = sub.add_parser("update", help="Update an order's status")
    update.add_argument("order_id", type=int)
    update.add_argument("status")

    lst = sub.add_parser("list", help="List orders")
    lst.add_argument("--status", default=None)

    args = parser.parse_args()
    init_db()

    try:
        if args.command == "create":
            print(orders.create_order(args.customer, args.item, args.quantity, args.address))
        elif args.command == "update":
            print(orders.update_status(args.order_id, args.status))
        elif args.command == "list":
            for o in orders.list_orders(args.status):
                print(o)
    except (ValueError, KeyError) as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    main()