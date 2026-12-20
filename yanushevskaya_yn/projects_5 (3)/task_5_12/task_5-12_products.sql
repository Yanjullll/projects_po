-- 1. Количество товаров, сгруппированное по категориям
SELECT category, COUNT(*) FROM products GROUP BY category;

-- 2. Количество товаров в каждой категории, сортировка по убыванию количества
SELECT category, COUNT(*) FROM products GROUP BY category ORDER BY COUNT(*) DESC;
