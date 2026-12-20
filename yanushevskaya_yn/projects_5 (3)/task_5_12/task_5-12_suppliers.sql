-- 1. Количество поставщиков для каждого товара (группировка по product_id)
SELECT product_id, COUNT(*) FROM suppliers GROUP BY product_id;
