import duckdb
conn = duckdb.connect()

describe_query = duckdb.sql("describe select * from read_parquet('data/raw/order_items.parquet')").df()

print(describe_query)

count_df = duckdb.sql("select count(*) from read_parquet('data/raw/order_items.parquet')").df()
print('\nCount of order items:', count_df)

distinct_order_count_df = duckdb.sql("select count(distinct order_id) from read_parquet('data/raw/order_items.parquet')").df()
print('\nCount of order:', distinct_order_count_df)

distinct_product_count_df = duckdb.sql("select count(distinct product_id) from read_parquet('data/raw/order_items.parquet')").df()
print('\nCount of product:', distinct_product_count_df)


discounted_sales_by_product = duckdb.sql("""
                select product_id, round(sum(quantity*unit_price*(1-discount_pct)),2) as discounted_sales
                from read_parquet('data/raw/order_items.parquet')
                group by 1
                order by discounted_sales desc
                limit 5
""").df()
print("\n Discounted Sales By Product: \n")
print(discounted_sales_by_product)

discounted_sales_by_product_explain = duckdb.sql(""" EXPLAIN
                select product_id, round(sum(quantity*unit_price*(1-discount_pct)),2) as discounted_sales
                from read_parquet('data/raw/order_items.parquet')
                group by product_id
                order by discounted_sales desc
                limit 5
""").fetchone()
print("\n Discounted Sales By Product Explain: \n")
print(discounted_sales_by_product_explain[1])
discounted_sales_by_product_explain_analyze = duckdb.sql(""" EXPLAIN ANALYZE
                select product_id, round(sum(quantity*unit_price*(1-discount_pct)),2) as discounted_sales
                from read_parquet('data/raw/order_items.parquet')
                group by product_id
                order by discounted_sales desc
                limit 5
""").fetchone()
print("\n Discounted Sales By Product Explain ANALYZE: \n")
print(discounted_sales_by_product_explain_analyze[1])
