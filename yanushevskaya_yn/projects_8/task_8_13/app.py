import os
from io import BytesIO

import pandas as pd
from flask import Flask, jsonify, render_template, send_file
from matplotlib.figure import Figure
from sqlalchemy import create_engine

app = Flask(__name__)
app.json.ensure_ascii = False
ENGINE = create_engine(
    os.getenv("DATABASE_URL", "postgresql+psycopg2://postgres@localhost:5432/postgres"),
    pool_pre_ping=True,
)

QUERY = """
SELECT p.id, p.name, p.category, pr.price
FROM products AS p
JOIN prices AS pr ON pr.product_id = p.id
"""


def load_data():
    df = pd.read_sql(QUERY, ENGINE)
    df["price"] = pd.to_numeric(df["price"], errors="coerce")
    df = df.dropna(subset=["price"])
    if df.empty:
        raise ValueError("В базе нет записей о ценах.")
    df["category"] = df["category"].fillna("Без категории")
    return df


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/test")
def test():
    return jsonify(ok=True)


@app.get("/api/value/mean")
def mean():
    return jsonify(label="Средняя цена", value=float(load_data()["price"].mean()), unit="₽")


@app.get("/api/value/median")
def median():
    return jsonify(label="Медианная цена", value=float(load_data()["price"].median()), unit="₽")


@app.get("/api/total")
def total():
    return jsonify(label="Количество записей о ценах", value=len(load_data()), unit="")


def send_plot(fig):
    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=130, bbox_inches="tight")
    buf.seek(0)
    return send_file(buf, mimetype="image/png", max_age=0)


@app.get("/api/chart/histogram")
def histogram():
    prices = load_data()["price"]
    fig = Figure(figsize=(8, 4.5), layout="constrained")
    ax = fig.subplots()
    ax.hist(prices, bins=15, color="#5792b4", edgecolor="white")
    ax.axvline(prices.mean(), color="#bd6230", linestyle="--",
               label=f"Средняя: {prices.mean():.2f} ₽")
    ax.axvline(prices.median(), color="#277847", linestyle=":",
               label=f"Медиана: {prices.median():.2f} ₽")
    ax.set(title="Распределение цен", xlabel="Цена, ₽", ylabel="Количество записей")
    ax.legend()
    ax.grid(axis="y", alpha=0.2)
    return send_plot(fig)


@app.get("/api/chart/categories")
def categories():
    df = load_data()
    averages = df.groupby("category")["price"].mean().sort_values()
    mean_price = df["price"].mean()
    fig = Figure(figsize=(8, max(4.5, len(averages) * 0.6)), layout="constrained")
    ax = fig.subplots()
    ax.barh(averages.index, averages.values, color="#5792b4")
    ax.axvline(mean_price, color="#bd6230", linestyle="--",
               label=f"Средняя по всем записям: {mean_price:.2f} ₽")
    ax.set(title="Средняя цена по категориям", xlabel="Цена, ₽", ylabel="Категория")
    ax.legend()
    ax.grid(axis="x", alpha=0.2)
    return send_plot(fig)


@app.errorhandler(Exception)
def handle_error(error):
    from werkzeug.exceptions import HTTPException
    if isinstance(error, HTTPException):
        return jsonify(error=error.description), error.code
    if isinstance(error, ValueError):
        return jsonify(error=str(error)), 400
    app.logger.exception("Ошибка обработки запроса")
    return jsonify(error="Не удалось получить данные. Проверьте подключение к БД."), 500


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=6767)
