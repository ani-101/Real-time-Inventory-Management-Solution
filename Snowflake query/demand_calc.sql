create or replace procedure run_inventory_check()
returns string
language python
runtime_version = '3.9'
packages = ('snowflake-snowpark-python')
handler = 'run_inventory_check'
as
$$ 
from snowflake.snowpark.functions import col, sum as _sum, current_timestamp, when, lit, dateadd

def run_inventory_check(session):
    orders = session.table("orders")
    inventory = session.table("inventory")

    # step 1 - Calculate demand (last 30 mins)
    demand = (orders.filter(col("order_time") > dateadd("SECOND", lit(-1800), current_timestamp()))
    .group_by("store_id", "product_id")
    .agg(_sum("quantity").alias("demand")))

    # step 2 - join with inventory
    joined = demand.join(inventory,["store_id","product_id"])

    #step 3 - identify risk case
    risk = joined.filter((col("stock_quantity") < col("demand")) | (col("stock_quantity") == 0))

    #step 4 - create alerts
    alerts = (risk
        .with_column("stock", col("stock_quantity"))
        .with_column(
            "alert_message",
            when(col("stock_quantity") == 0,
                lit("Out of stock - immediate restock required"))
            .when(col("stock_quantity") < col("demand") * 0.2,
                lit("Critical low stock - high risk of stockout"))
            .otherwise(
                lit("Stock running low - restock soon")
            )
        )
        .with_column("created_at", current_timestamp())
        .select("store_id","product_id","demand","stock","alert_message","created_at")
    )

    #Step 5 - insert into alerts table

    alerts.write.mode("append").save_as_table("alerts")
    return "Inventory check completed successfully"

$$;
