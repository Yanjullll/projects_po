from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt


# Одна строка на товар: цены и поставщики агрегируются отдельно.
QUERY = """
SELECT p.id, p.name, p.category,
       pr.avg_price,
       COALESCE(pr.n_prices, 0) AS n_prices,
       COALESCE(pr.invalid_prices, 0) AS invalid_prices,
       COALESCE(s.n_suppliers, 0) AS n_suppliers
FROM products AS p
LEFT JOIN (
    SELECT product_id,
           AVG(price) FILTER (WHERE price > 0) AS avg_price,
           COUNT(DISTINCT price) FILTER (WHERE price > 0) AS n_prices,
           COUNT(*) FILTER (WHERE price <= 0) AS invalid_prices
    FROM prices
    GROUP BY product_id
) AS pr ON pr.product_id = p.id
LEFT JOIN (
    SELECT product_id, COUNT(DISTINCT name) AS n_suppliers
    FROM suppliers
    GROUP BY product_id
) AS s ON s.product_id = p.id
"""


def load_data():
    import psycopg2

    # Параметры PostgreSQL из задания 5-7.
    connection = psycopg2.connect(
        host="localhost", port=5435, dbname="student_task",
        user="postgres", password="student",
    )
    try:
        with connection.cursor() as cursor:
            cursor.execute(QUERY)
            return pd.DataFrame(cursor.fetchall(),
                                columns=[col[0] for col in cursor.description])
    finally:
        connection.close()


def analyze(df):
    if df.empty:
        raise SystemExit("Таблица products пуста. Выполните задание 5-9.")

    df["avg_price"] = df["avg_price"].astype(float)
    df["category"] = df["category"].fillna("Без категории")

    categories = df.groupby("category")
    counts = categories.size().sort_values()
    prices = categories["avg_price"].agg(["mean", "median"]).dropna()
    suppliers = df["n_suppliers"].value_counts().sort_index()

    # Четыре графика: состав каталога, сравнение цен, разброс цен
    # и число поставщиков. Для цен используем логарифмическую шкалу.
    plt.style.use("ggplot")
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(
        2, 2, figsize=(13, 9), layout="constrained"
    )

    # Столбчатая диаграмма: сравнение дискретных категорий.
    counts.plot.barh(ax=ax1, color="steelblue", title="Товары по категориям")
    ax1.bar_label(ax1.containers[0], padding=4)
    ax1.set(xlabel="Количество товаров", ylabel="", xlim=(0, counts.max() * 1.15))

    # Точечная диаграмма: среднее и медиана в разных масштабах цен.
    if not prices.empty:
        for column, label, marker in [("mean", "Среднее", "o"),
                                      ("median", "Медиана", "D")]:
            ax2.scatter(prices[column], prices.index, label=label, marker=marker)
        ax2.set_xscale("log")
        ax2.legend()
    else:
        ax2.text(0.5, 0.5, "Нет корректных цен", ha="center",
                 transform=ax2.transAxes)
    ax2.set(title="Средняя и медианная цена товара", xlabel="Цена, руб.")

    # Boxplot показывает медиану, квартильный разброс и возможные выбросы.
    price_groups = [group["avg_price"].dropna() for _, group in categories]
    labels = [name for name, group in categories if group["avg_price"].notna().any()]
    price_groups = [group for group in price_groups if not group.empty]
    if price_groups:
        ax3.boxplot(price_groups, vert=False)
        ax3.set_yticks(range(1, len(labels) + 1), labels)
        ax3.set_xscale("log")
    else:
        ax3.text(0.5, 0.5, "Нет корректных цен", ha="center",
                 transform=ax3.transAxes)
    ax3.set(title="Распределение цен по категориям", xlabel="Цена, руб.")

    # Число поставщиков — дискретная величина.
    bars = ax4.bar(suppliers.index, suppliers.values, color="seagreen")
    ax4.bar_label(bars)
    ax4.set(title="Распределение числа поставщиков",
            xlabel="Поставщиков у товара", ylabel="Количество товаров",
            xticks=suppliers.index, ylim=(0, suppliers.max() * 1.15))

    fig.suptitle("Анализ базы интернет-магазина")
    fig.savefig(Path(__file__).with_name("product_charts.png"), dpi=150)

    # Выводы по каждому графику, рассчитанные по реальным данным.
    print("1. Больше всего товаров:", ", ".join(counts[counts == counts.max()].index),
          f"({counts.max()} шт. в каждой).")
    if not prices.empty:
        print("2. Наибольшая средняя цена:", prices["mean"].idxmax(),
              f"({prices['mean'].max():.2f} руб.).")
        print(prices.round(2).to_string())
    else:
        print("2. Нет положительных цен для сравнения.")
    if price_groups:
        print("3. Наибольший межквартильный размах цен:",
              max(zip(labels, price_groups),
                  key=lambda item: item[1].quantile(.75) - item[1].quantile(.25))[0])
    else:
        print("3. Недостаточно цен для анализа распределения.")
    print("4. Чаще всего поставщиков на товар:", suppliers.idxmax(),
          f"({suppliers.max()} товаров).")

    # Проверяем условия задания 5-9 и очевидные ошибки в ценах.
    checks = {
        "Менее двух различных положительных цен": df["n_prices"] < 2,
        "Нет поставщиков": df["n_suppliers"] == 0,
        "Есть неположительная цена": df["invalid_prices"] > 0,
        "Не указана категория": df["category"] == "Без категории",
    }
    print("\nАномалии:")
    for description, mask in checks.items():
        if mask.any():
            print(f"{description} ({mask.sum()}):")
            print(df.loc[mask, ["id", "name"]].to_string(index=False))
    if not any(mask.any() for mask in checks.values()):
        print("Аномалии по заданным критериям не обнаружены.")

    # Выбросы по правилу 1.5 IQR внутри категории.
    # Это кандидаты на проверку, а не обязательно ошибочные значения.
    outliers = []
    for _, group in categories:
        values = group["avg_price"].dropna()
        if len(values) >= 4:
            q1, q3 = values.quantile([.25, .75])
            iqr = q3 - q1
            mask = (values < q1 - 1.5 * iqr) | (values > q3 + 1.5 * iqr)
            outliers.extend(group.loc[values[mask].index, "id"])
    print("\nВозможные ценовые выбросы (1.5 IQR):")
    if outliers:
        print(df.loc[df["id"].isin(outliers),
                     ["name", "category", "avg_price"]].round(2).to_string(index=False))
    else:
        print("Не обнаружены.")

    plt.show()


if __name__ == "__main__":
    analyze(load_data())
