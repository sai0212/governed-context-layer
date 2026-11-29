import duckdb

con = duckdb.connect()

result = con.execute("""
    WITH completed_sales AS (
            SELECT
                SUM(
                oi.quantity * oi.unit_price * (1 - oi.discount_pct)) as discounted_sales
                from read_parquet('data/raw/orders.parquet') o
                join read_parquet('data/raw/order_items.parquet') oi
                ON o.order_id = oi.order_id
                where o.order_status = 'completed'
            ),
            completed_refunds AS (
            select coalesce(SUM(r.refund_amount), 0) as refund_amount
            from read_parquet('data/raw/refunds.parquet') r
            JOIN read_parquet('data/raw/orders.parquet') o
            ON r.order_id = o.order_id
            WHERE o.order_status = 'completed'
            )
            SELECT ROUND(s.discounted_sales, 2) AS discounted_sales,
            ROUND(r.refund_amount, 2) AS refund_amount,
            ROUND(s.discounted_sales - r.refund_amount, 2) AS net_revenue
            FROM completed_sales AS s
            CROSS JOIN completed_refunds AS r
""").df()

order_items = con.execute('select * from read_parquet("data/raw/order_items.parquet")').df()
print(result)
print("\nDefinition:")
print("Net revenue = discounted sales from completed orders - refunds")
print("Cancelled and pending orders are excluded.")
