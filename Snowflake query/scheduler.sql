create or replace task inventory_task
warehouse = 'COMPUTE_WH'
schedule = '10 SECONDS'
AS 
call run_inventory_check();

alter task inventory_task resume;

--alter task inventory_task suspend;

show tasks;
