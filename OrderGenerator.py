import random 
import time
import snowflake.connector

conn = snowflake.connector.connect(
    user = '',
    password = '',
    account = '',
    warehouse = '',
    database= '',
    schema = ''
)

cursor = conn.cursor()

products = [(101, 'Milk'),
            (102, 'Bread'),
            (103, 'Eggs'),
            (104, 'Butter'),
            (105, 'Juice')]

stores = [1,2,3]

order_id = 1000

print('Starting real time data simulation')

try:

    while True:
        order_id +=1

        store_id  = random.choice(stores)
        product_id, product_name = random.choice(products)
        quantity = random.randint(1,4)

        #insert new order
        cursor.execute(f"""
        INSERT INTO orders values(
                   {order_id},{store_id},{product_id},'{product_name}',{quantity},CURRENT_TIMESTAMP)""")
    
        cursor.execute(f"""
        UPDATE inventory SET stock_quantity = 
                   CASE WHEN stock_quantity - {quantity} < 0 then 0
                   else stock_quantity - {quantity} end,
                   last_updated = CURRENT_TIMESTAMP where store_id = {store_id}
                    and product_id = {product_id}""")
    
        conn.commit()
        print(f"Order {order_id} | Store {store_id} | {product_name} | Qty {quantity}")

        # time.sleep(10)
        time.sleep(5)

except KeyboardInterrupt:
    print("\nSimulation closed stopped  by user")

finally:
    cursor.close()
    conn.close()
    print("Snowflake connection closed")
