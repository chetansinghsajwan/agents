-- Customer lifetime value for an online shop (made-up example)
WITH paid_orders AS (
    SELECT o.order_id, o.customer_id, CAST(o.ordered_at AS DATE) AS order_date
    FROM shop.orders AS o
    WHERE o.status = 'paid'
),
order_totals AS (
    SELECT po.order_id, po.customer_id, po.order_date, SUM(i.quantity * p.unit_price) AS order_total
    FROM paid_orders AS po
    JOIN shop.order_items AS i ON i.order_id = po.order_id
    JOIN shop.products AS p ON p.product_id = i.product_id
    GROUP BY po.order_id, po.customer_id, po.order_date
),
customer_totals AS (
    SELECT customer_id, COUNT(*) AS order_count, SUM(order_total) AS lifetime_value, MAX(order_date) AS last_order_date
    FROM order_totals
    GROUP BY customer_id
)
SELECT c.customer_id, c.name, t.order_count, t.lifetime_value, t.last_order_date
FROM shop.customers AS c
LEFT JOIN customer_totals AS t ON t.customer_id = c.customer_id
