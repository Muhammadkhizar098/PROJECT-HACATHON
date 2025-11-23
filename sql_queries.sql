-- Example aggregated queries (run against the 'products' table)
-- 1) Average price per category
SELECT category, AVG(price) AS avg_price
FROM products
GROUP BY category
ORDER BY avg_price DESC;

-- 2) Average rating per category
SELECT category, AVG(rating) AS avg_rating
FROM products
GROUP BY category;

-- 3) Product count per category
SELECT category, COUNT(*) AS product_count
FROM products
GROUP BY category
ORDER BY product_count DESC;

-- 4) Top 5 reviewed items per category
SELECT category, title, reviews
FROM products
WHERE reviews IS NOT NULL
ORDER BY category, reviews DESC;

-- 5) Stock availability percentage (proxy: reviews>0)
SELECT category,
       AVG(CASE WHEN reviews>0 THEN 1.0 ELSE 0.0 END) AS availability_proxy
FROM products
GROUP BY category;
