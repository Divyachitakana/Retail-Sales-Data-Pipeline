USE retail_etl;

-- 1. How many lines were kept, rejected or superseded?
SELECT COUNT(*) AS clean_lines
FROM clean_order_lines;

SELECT reason, COUNT(*) AS row_count
FROM row_audit
GROUP BY reason
ORDER BY reason;


-- 2. Can we account for every original CSV row exactly once?
SELECT
    COUNT(*) AS total_rows,
    COUNT(DISTINCT source_row) AS distinct_source_rows,
    MIN(source_row) AS first_source_row,
    MAX(source_row) AS last_source_row
FROM (
    SELECT source_row FROM clean_order_lines
    UNION ALL
    SELECT source_row FROM row_audit
) AS all_rows;


-- 3. What are the totals for January through June 2026?
SELECT
    COUNT(*) AS monthly_groups,
    SUM(line_count) AS total_lines,
    SUM(delivered_lines) AS delivered_lines,
    SUM(delivered_units) AS delivered_units,
    ROUND(SUM(net_sales_paise) / 100, 2) AS net_sales_inr
FROM monthly_sales
WHERE order_month BETWEEN '2026-01' AND '2026-06';


-- 4. Do the delivered totals agree with the individual clean lines?
SELECT
    COUNT(*) AS delivered_lines,
    SUM(quantity) AS delivered_units,
    ROUND(SUM(recognized_sales_paise) / 100, 2) AS net_sales_inr
FROM clean_order_lines
WHERE order_status = 'DELIVERED'
  AND order_month BETWEEN '2026-01' AND '2026-06';


-- 5. Does the January EAST / APP group match the example in the brief?
SELECT
    line_count,
    delivered_lines,
    delivered_units,
    ROUND(net_sales_paise / 100, 2) AS net_sales_inr
FROM monthly_sales
WHERE order_month = '2026-01'
  AND region = 'EAST'
  AND sales_channel = 'APP';


-- 6. Which region earned the highest recognized sales?
SELECT
    region,
    ROUND(SUM(net_sales_paise) / 100, 2) AS net_sales_inr
FROM monthly_sales
WHERE order_month BETWEEN '2026-01' AND '2026-06'
GROUP BY region
ORDER BY net_sales_inr DESC;