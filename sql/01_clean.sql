CREATE OR REPLACE TABLE raw AS
SELECT * FROM read_csv('data/orders.csv', header=true, all_varchar=true);

CREATE OR REPLACE TABLE typed AS
SELECT * REPLACE (
  CASE WHEN source_system = 'legacy_pos'
       THEN replace(rtrim(created_at,'Z'),'T',' ')::TIMESTAMP + INTERVAL '330 minutes'
       ELSE created_at::TIMESTAMP END AS created_at,
  CASE lower(trim(city))
       WHEN 'bombay' THEN 'Mumbai'  WHEN 'mumbai' THEN 'Mumbai'
       WHEN 'bangalore' THEN 'Bengaluru' WHEN 'blr' THEN 'Bengaluru' WHEN 'bengaluru' THEN 'Bengaluru'
       WHEN 'gurgaon' THEN 'Gurugram' WHEN 'gurugram' THEN 'Gurugram'
       WHEN 'hyd' THEN 'Hyderabad' WHEN 'hyderabad' THEN 'Hyderabad'
  END AS city)
FROM raw;

CREATE OR REPLACE TABLE no_test AS
SELECT * FROM typed WHERE lower(is_test) = 'false';

CREATE OR REPLACE TABLE clean AS
SELECT * FROM no_test
QUALIFY row_number() OVER (PARTITION BY order_id, status ORDER BY source_system) = 1;
