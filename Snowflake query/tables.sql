CREATE OR REPLACE TABLE stores (store_id INT, location STRING);

create or replace table inventory(
store_id int,
product_id int,
product_name string,
stock_quantity int,
last_updated timestamp
);


create or replace table orders(
order_id int,
store_id int,
product_id int,
product_name string,
quantity int,
order_time timestamp
);

create or replace table alerts(
store_id int,
product_id int,
demand int,
stock int,
alert_message string,
created_at timestamp
);



insert into stores values(1, 'Bangalore-IndiraNagar'),(2, 'Bangalore-Whitefield'), (3, 'Bangalore-Koramangala');

insert into inventory values
(1, 101, 'Milk', 30, current_timestamp),
(1, 102, 'Bread', 25, current_timestamp),
(2, 101, 'Milk', 35, current_timestamp),
(2, 102, 'Bread', 20, current_timestamp),
(3, 103, 'Eggs', 40, current_timestamp),
(3, 104, 'Butter', 20, current_timestamp),
(3, 105, 'Juice', 33, current_timestamp),
(2, 103, 'Eggs', 30, current_timestamp),
(1, 103, 'Eggs', 10, current_timestamp),
(1, 104, 'Butter', 15, current_timestamp),
(1, 105, 'Juice', 25, current_timestamp),
(2, 105, 'Juice', 25, current_timestamp),
(2, 104, 'Butter', 20, current_timestamp),
(3, 101, 'Milk', 30, current_timestamp),
(3, 102, 'Bread', 30, current_timestamp);

