import pandas as pd


def validate_references(datasets):
    customers = datasets["customers"]
    products = datasets["products"]
    stores = datasets["stores"]
    orders = datasets["orders"]
    order_items = datasets["order_items"]
    refunds = datasets["refunds"]

    checks = {
        "Invalid order customer references": (
            ~orders["customer_id"].isin(customers["customer_id"])
        ).sum(),
        "Invalid order store references": (
            ~orders["store_id"].isin(stores["store_id"])
        ).sum(),
        "Invalid order-item order references": (
            ~order_items["order_id"].isin(orders["order_id"])
        ).sum(),
        "Invalid order-item product references": (
            ~order_items["product_id"].isin(products["product_id"])
        ).sum(),
        "Invalid refund order-item references": (
            ~refunds["order_item_id"].isin(order_items["order_item_id"])
        ).sum(),
    }

    for check_name, invalid_count in checks.items():
        print(f"{check_name}: {invalid_count}")

    if any(checks.values()):
        raise ValueError("Referential integrity validation failed.")

    print("Referential integrity checks passed.")

def validate_business_rules(datasets):
    orders = datasets["orders"]
    order_items = datasets["order_items"]
    refunds = datasets["refunds"]

    allowed_statuses = {"completed", "cancelled", "pending"}
    invalid_statuses = ~orders["order_status"].isin(allowed_statuses)

    if invalid_statuses.any():
        raise ValueError("Orders contain invalid statuses.")

    # Every refund must belong to a completed order.
    refund_orders = refunds.merge(
        orders[["order_id", "order_status"]],
        on="order_id",
        how="left",
    )

    if not refund_orders["order_status"].eq("completed").all():
        raise ValueError("Refunds exist for orders that are not completed.")

    # Total refunded quantity must not exceed purchased quantity.
    refunded_quantities = refunds.groupby("order_item_id")[
        "refund_quantity"
    ].sum()

    purchased_quantities = order_items.set_index("order_item_id")["quantity"]

    total_refunded = refunded_quantities.reindex(
        purchased_quantities.index,
        fill_value=0,
    )

    if (total_refunded > purchased_quantities).any():
        raise ValueError("Refunded quantity exceeds purchased quantity.")

    print("Business rule checks passed.")

def validate_refunds(datasets):
    orders = datasets["orders"]
    order_items = datasets["order_items"]
    refunds = datasets["refunds"]

    # Each refund's order must match its order item's parent order.
    refund_check = refunds.merge(
        order_items[["order_item_id", "order_id"]],
        on="order_item_id",
        how="left",
        suffixes=("_refund", "_item"),
    )

    if not refund_check["order_id_refund"].eq(
        refund_check["order_id_item"]
    ).all():
        raise ValueError("Refund order ID does not match its order item.")

    # Total refund amount cannot exceed the discounted item value.
    item_values = order_items.assign(
        eligible_value=(
            order_items["quantity"]
            * order_items["unit_price"]
            * (1 - order_items["discount_pct"])
        )
    )

    refunded_amounts = refunds.groupby("order_item_id")[
        "refund_amount"
    ].sum()

    eligible_values = item_values.set_index("order_item_id")["eligible_value"]
    refunded_amounts = refunded_amounts.reindex(
        eligible_values.index, fill_value=0
    )

    if (refunded_amounts > eligible_values + 0.01).any():
        raise ValueError("Refund amount exceeds the eligible item value.")

    print("Refund validation passed.")