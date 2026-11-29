import duckdb

con = duckdb.connect()

result = con.execute("""
    SELECT
        o.order_status,
        COUNT(DISTINCT o.order_id) AS order_count,
        ROUND(
            SUM(oi.quantity * oi.unit_price * (1 - oi.discount_pct)),
            2
        ) AS discounted_sales
    FROM read_parquet('data/raw/orders.parquet') AS o
    JOIN read_parquet('data/raw/order_items.parquet') AS oi
        ON o.order_id = oi.order_id
    GROUP BY o.order_status
    ORDER BY discounted_sales DESC
""").df()

print(result)

SELECT count(*)
FROM iceberg_scan('data/iceberg/lineitem_iceberg', allow_moved_paths = true, snapshot_from_id = 7635660646343998149);