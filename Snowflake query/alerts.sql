
select 
store_id,
product_id,
demand, stock,
snowflake.cortex.complete(
'llama3.1-8b', 
'You are an inventory analyst. Given the data below, provide a clear 2-3 sentence summary: what is the problem and what action should the store take. Be direct and simple and crisp.

Store: '||store_id||', Product_id: '||product_id||', Demand: '||demand||', Stock: '||stock) as insight 
from alerts;
