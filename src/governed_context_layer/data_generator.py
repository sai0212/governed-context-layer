from faker import Faker
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from governed_context_layer.data_storage import read_parquet_datasets, write_parquet_datasets
from governed_context_layer.data_validation import (
    validate_references,
    validate_business_rules,
    validate_refunds
)


SEED = 42

CUSTOMER_COUNT = 3300
ORDER_COUNT = 10000
STORE_COUNT = 20
PRODUCT_COUNT = 20

START_DATE = datetime(2024, 1, 1)
END_DATE = datetime(2025, 12, 31)

# Target customer order-frequency distribution:
# 50% of customers -> 1 order
# 30% of customers -> 2-5 orders
# 15% of customers -> 6-8 orders
# 5% of customers  -> 9-10 orders

fake = Faker()
fake.seed_instance(SEED)

rng = np.random.default_rng(SEED)

def validate_dimensions(customers, products, stores):
    assert len(customers) == CUSTOMER_COUNT
    assert len(products) == PRODUCT_COUNT
    assert len(stores) == STORE_COUNT

    assert customers["customer_id"].is_unique
    assert products["product_id"].is_unique
    assert stores["store_id"].is_unique

def generate_customers():
    customers = []

    for i in range(1, CUSTOMER_COUNT + 1):
        customers.append({
            "customer_id": f"CUST-{i:06d}",
            "customer_name": fake.name(),
            "email": fake.email(),
            "region": rng.choice(["North", "South", "East", "West"]),
        })

    return pd.DataFrame(customers)

def generate_products():
    products = []

    categories = ["Electronics", "Home", "Clothing", "Books", "Sports"]

    for i in range(1, PRODUCT_COUNT + 1):
        products.append({
            "product_id": f"PROD-{i:06d}",
            "product_name": fake.word().title(),
            "category": rng.choice(categories),
            "current_unit_price": round(rng.uniform(10, 500), 2),
        })

    return pd.DataFrame(products)

def generate_stores():
    stores = []

    regions = ["North", "South", "East", "West"]

    for i in range(1, STORE_COUNT + 1):
        stores.append({
            "store_id": f"STORE-{i:06d}",
            "store_name": f"Store {i}",
            "region": rng.choice(regions),
        })

    return pd.DataFrame(stores)


def generate_customer_order_counts():
    counts = []

    one_order_customers = int(CUSTOMER_COUNT * 0.50)
    occasional_customers = int(CUSTOMER_COUNT * 0.30)
    frequent_customers = int(CUSTOMER_COUNT * 0.15)
    very_frequent_customers = (
        CUSTOMER_COUNT
        - one_order_customers
        - occasional_customers
        - frequent_customers
    )

    for _ in range(one_order_customers):
        counts.append(1)

    for _ in range(occasional_customers):
        counts.append(rng.integers(2, 6))

    for _ in range(frequent_customers):
        counts.append(rng.integers(6, 9))

    for _ in range(very_frequent_customers):
        counts.append(rng.integers(9, 11))

    rng.shuffle(counts)

    return counts

def generate_order_items(orders, products):
    order_items = []
    order_item_id = 1

    product_lookup = products.set_index("product_id")

    for _, order in orders.iterrows():

        # 40% of orders contain one product.
        # 60% contain 2–5 distinct products.
        if rng.random() < 0.40:
            product_count = 1
        else:
            product_count = int(rng.integers(2, 6))

        selected_products = rng.choice(
            product_lookup.index.to_numpy(),
            size=product_count,
            replace=False,
        )

        is_single_product_order = product_count == 1

        for product_id in selected_products:
            product = product_lookup.loc[product_id]

            quantity = generate_quantity(
                is_single_product_order
            )

            unit_price = generate_transaction_price(
                product["current_unit_price"]
            )

            discount_pct = generate_discount()

            order_items.append({
                "order_item_id": f"ITEM-{order_item_id:06d}",
                "order_id": order["order_id"],
                "product_id": product_id,
                "quantity": quantity,
                "unit_price": unit_price,
                "discount_pct": discount_pct,
            })

            order_item_id += 1

    return pd.DataFrame(order_items)

def generate_transaction_price(current_price):
    price_factor = rng.uniform(0.85, 1.05)

    return round(current_price * price_factor, 2)


def generate_discount():
    probability = rng.random()

    if probability < 0.60:
        return 0.00
    elif probability < 0.90:
        return round(rng.uniform(0.05, 0.15), 4)
    else:
        return round(rng.uniform(0.15, 0.30), 4)

def generate_quantity(is_single_product_order):
    if is_single_product_order:
        if rng.random() < 0.875:
            return 1

        return int(rng.integers(2, 4))

    probability = rng.random()

    if probability < 0.625:
        return 1
    elif probability < 0.90:
        return 2
    else:
        return int(rng.integers(3, 6))

def generate_orders(customers, stores, customer_order_counts):
    orders = []
    order_id = 1

    for customer_index, order_count in enumerate(customer_order_counts):
        customer_id = customers.iloc[customer_index]["customer_id"]

        for _ in range(order_count):

            order_date = START_DATE + timedelta(
                days=int(rng.integers(0, (END_DATE - START_DATE).days + 1)))

            order_status = generate_order_status(order_date)
            
            orders.append({
                "order_id": f"ORD-{order_id:06d}",
                "customer_id": customer_id,
                "store_id": rng.choice(stores["store_id"].to_numpy()),
                "order_date": order_date,
                "order_status": order_status
            })

            order_id += 1

    return pd.DataFrame(orders)

def generate_order_status(order_date):
    if order_date.year == END_DATE.year and order_date.month == END_DATE.month:
        if rng.random() < 0.10:
            return "pending"

    if rng.random() < 0.065:
        return "cancelled"

    return "completed"
def generate_quantity(is_single_product_order):
    if is_single_product_order:
        # Single-product orders:
        # 85–90% quantity 1
        # 10–15% quantity 2–3
        if rng.random() < 0.875:
            return 1

        return int(rng.integers(2, 4))

    # Multi-product orders:
    # 60–65% quantity 1
    # 25–30% quantity 2
    # 5–10% quantity 3–5
    probability = rng.random()

    if probability < 0.625:
        return 1
    elif probability < 0.90:
        return 2
    else:
        return int(rng.integers(3, 6))

def generate_refunds(orders, order_items):
    refunds = []
    refund_id = 1

    # Only completed orders can have refunds.
    completed_orders = orders[
        orders["order_status"] == "completed"
    ]

    eligible_items = order_items.merge(
        completed_orders[["order_id"]],
        on="order_id",
        how="inner",
    )

    for _, item in eligible_items.iterrows():

        # Roughly 8% of eligible order items receive a refund.
        if rng.random() >= 0.08:
            continue

        refund_quantity = int(
            rng.integers(1, item["quantity"] + 1)
        )

        item_value = (
            refund_quantity
            * item["unit_price"]
            * (1 - item["discount_pct"])
        )

        refunds.append({
            "refund_id": f"REFUND-{refund_id:06d}",
            "order_id": item["order_id"],
            "order_item_id": item["order_item_id"],
            "refund_date": None,
            "refund_quantity": refund_quantity,
            "refund_amount": round(item_value, 2),
            "reason": rng.choice([
                "Damaged",
                "Wrong Item",
                "Customer Changed Mind",
                "Quality Issue",
            ]),
        })

        refund_id += 1

    return pd.DataFrame(refunds)

    

def generate_dataset():
    customers = generate_customers()
    products = generate_products()
    stores = generate_stores()

    order_counts = generate_customer_order_counts()
    orders = generate_orders(
        customers,
        stores,
        order_counts,
    )

    order_items = generate_order_items(
        orders,
        products,
    )

    refunds = generate_refunds(
        orders,
        order_items,
    )

    return (
        customers,
        products,
        stores,
        orders,
        order_items,
        refunds,
    )



if __name__ == "__main__":
    (
        customers,
        products,
        stores,
        orders,
        order_items,
        refunds,
    ) = generate_dataset()

    datasets = {
        "customers": customers,
        "products": products,
        "stores": stores,
        "orders": orders,
        "order_items": order_items,
        "refunds": refunds,
    }

    for name, df in datasets.items():
        print(f"{name}: {len(df):,} rows")
        print(f"Null values: {df.isna().sum().sum()}")
    
    validate_references(datasets)
    
    validate_business_rules(datasets)

    validate_refunds(datasets)
    
    write_parquet_datasets(
    datasets,
    "data/raw",
    )

    loaded_datasets = read_parquet_datasets("data/raw")

    for name, original_df in datasets.items():
        assert len(loaded_datasets[name]) == len(original_df), (
            f"Row count mismatch for {name}"
        )

    print("Parquet round-trip checks passed.")

    