# app.py
from flask import Flask, send_file, Response
import matplotlib.pyplot as plt
import matplotlib

matplotlib.use('Agg')
import io
from analytics import run_query

app = Flask(__name__)

@app.route('/topproducts')
def top_products_chart():
    sql = """
    SELECT p.product_name, SUM(f.total_amount) as revenue
    FROM dw_fact_sales f
    JOIN dw_dim_product p ON f.product_key = p.product_key
    GROUP BY p.product_name
    ORDER BY revenue DESC
    LIMIT 10
    """
    df = run_query(sql)
    if df.empty:
        return "No data available", 404

    plt.figure(figsize=(10,6))
    plt.barh(df['product_name'][::-1], df['revenue'][::-1])
    plt.title('Top 10 Products by Revenue')
    plt.xlabel('Revenue')
    plt.tight_layout()

    # Save to a BytesIO object instead of a file
    img = io.BytesIO()
    plt.savefig(img, format='png')
    plt.close()
    img.seek(0)
    return send_file(img, mimetype='image/png')

if __name__ == "__main__":
    app.run(debug=True)
