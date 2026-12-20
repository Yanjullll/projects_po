-- 1. Товары категории «Электроника»
SELECT * FROM products WHERE category = 'Электроника';

-- 2. Товары категории «Одежда», в названии есть слово «женские»
SELECT * FROM products WHERE category = 'Одежда' AND name LIKE '%женские%';

-- 3. Товары категорий «Продукты» или «Книги»
SELECT * FROM products WHERE category = 'Продукты' OR category = 'Книги';

-- 4. Все товары, кроме категории «Бытовая техника»
SELECT * FROM products WHERE NOT category = 'Бытовая техника';

-- 5. Товары из категорий «Электроника», «Одежда», «Книги»
SELECT * FROM products WHERE category IN ('Электроника', 'Одежда', 'Книги');

-- 6. «Электроника» с «Samsung» ИЛИ «Бытовая техника»
SELECT * FROM products WHERE (category = 'Электроника' AND name LIKE '%Samsung%') OR category = 'Бытовая техника';

-- 7. (Электроника/Одежда/Бытовая техника, id от 1 до 15, без Samsung) ИЛИ Книги
SELECT * FROM products WHERE (category IN ('Электроника', 'Одежда', 'Бытовая техника') AND id BETWEEN 1 AND 15 AND name NOT LIKE '%Samsung%') OR category = 'Книги';
