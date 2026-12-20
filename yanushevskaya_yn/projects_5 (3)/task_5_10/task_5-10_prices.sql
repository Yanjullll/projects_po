-- 1. 5 самых дорогих записей из таблицы prices
SELECT * FROM prices ORDER BY price DESC LIMIT 5;

-- 2. 10 последних добавленных записей, отсортированных по created_at
SELECT * FROM prices ORDER BY created_at DESC LIMIT 10;

-- 3. 10 самых дешёвых цен
SELECT * FROM prices ORDER BY price ASC LIMIT 10;

-- 4. Пропустить первые 20 самых дорогих и отобразить следующие
SELECT * FROM prices ORDER BY price DESC LIMIT 10 OFFSET 20;
