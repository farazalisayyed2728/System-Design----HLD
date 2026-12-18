ANALYZE products_product;

EXPLAIN (ANALYZE, BUFFERS)
SELECT *
FROM products_product
WHERE category = 'Electronics'
AND price BETWEEN 1000 AND 5000;


CREATE INDEX idx_product_category_price
ON products_product(category, price);