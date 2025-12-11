# generate_data.py
import pandas as pd
import random, json, os
from faker import Faker
from datetime import datetime, timedelta

fake = Faker()
Faker.seed(42)
random.seed(42)

DATA_DIR = 'data'
os.makedirs(DATA_DIR, exist_ok=True)

def generate_customers(n=200):
    rows = []
    for i in range(1, n+1):
        rows.append({
            'customer_id': f'CUST{i:05d}',
            'customer_name': fake.name(),
            'email': fake.email(),
            'country': fake.country(),
            'city': fake.city(),
            'segment': random.choice(['Consumer', 'Corporate', 'Home Office'])
        })
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(DATA_DIR, 'customers.csv'), index=False)
    print(f"customers.csv: {len(df)} rows")
    return df

def generate_products(n=100):
    categories = {
        'Electronics': ['Smartphones', 'Laptops', 'Tablets', 'Accessories'],
        'Furniture': ['Chairs', 'Tables', 'Desks', 'Storage'],
        'Office Supplies': ['Paper', 'Binders', 'Pens', 'Envelopes']
    }
    product_names = {
        'Smartphones': ['iPhone', 'Galaxy', 'Pixel', 'OnePlus'],
        'Laptops': ['MacBook', 'ThinkPad', 'Dell XPS', 'HP Spectre'],
        'Tablets': ['iPad', 'Galaxy Tab', 'Surface', 'Kindle'],
        'Accessories': ['Mouse', 'Keyboard', 'Headphones', 'Charger'],
        'Chairs': ['Office Chair', 'Ergonomic Chair', 'Gaming Chair', 'Executive Chair'],
        'Tables': ['Conference Table', 'Standing Desk', 'Coffee Table', 'Side Table'],
        'Desks': ['L-Shaped Desk', 'Computer Desk', 'Writing Desk', 'Corner Desk'],
        'Storage': ['Filing Cabinet', 'Bookshelf', 'Storage Bin', 'Drawer Unit'],
        'Paper': ['Copy Paper', 'Cardstock', 'Notebook', 'Sticky Notes'],
        'Binders': ['3-Ring Binder', 'Portfolio', 'Clip Board', 'Folder'],
        'Pens': ['Ballpoint Pen', 'Gel Pen', 'Marker', 'Highlighter'],
        'Envelopes': ['Letter Envelope', 'Manila Envelope', 'Bubble Mailer', 'Box']
    }
    rows = []
    for i in range(1, n+1):
        cat = random.choice(list(categories.keys()))
        sub = random.choice(categories[cat])
        base = random.choice(product_names[sub])
        rows.append({
            'product_id': f'PROD{i:05d}',
            'product_name': f'{base} {fake.color_name()}',
            'category': cat,
            'subcategory': sub,
            'unit_price': round(random.uniform(10, 2000), 2)
        })
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(DATA_DIR, 'products.csv'), index=False)
    print(f"products.csv: {len(df)} rows")
    return df

def generate_orders(customers_df, products_df, n=2000):
    rows = []
    start = datetime.now() - timedelta(days=730)
    for i in range(1, n+1):
        order_date = start + timedelta(days=random.randint(0, 730))
        cust = customers_df.sample(1).iloc[0]
        prod = products_df.sample(1).iloc[0]
        qty = random.randint(1, 10)
        discount = round(random.choice([0, 0, 0, 0.05, 0.1, 0.15, 0.2]), 2)
        total = round(qty * prod['unit_price'] * (1 - discount), 2)
        rows.append({
            'order_id': f'ORD{i:06d}',
            'customer_id': cust['customer_id'],
            'product_id': prod['product_id'],
            'order_date': order_date.strftime('%Y-%m-%d'),
            'quantity': qty,
            'unit_price': float(prod['unit_price']),
            'discount': discount,
            'total_amount': total,
    'loaded_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        })
    with open(os.path.join(DATA_DIR, 'orders.json'), 'w') as f:
        json.dump(rows, f, indent=2)
    print(f"orders.json: {len(rows)} rows")
    return pd.DataFrame(rows)

def generate_incremental(customers_df, products_df, start_idx=2001, n=50):
    rows = []
    today = datetime.now()
    for i in range(start_idx, start_idx + n):
        cust = customers_df.sample(1).iloc[0]
        prod = products_df.sample(1).iloc[0]
        qty = random.randint(1, 5)
        discount = round(random.choice([0, 0.05, 0.1]), 2)
        total = round(qty * prod['unit_price'] * (1 - discount), 2)
        rows.append({
            'order_id': f'ORD{i:06d}',
            'customer_id': cust['customer_id'],
            'product_id': prod['product_id'],
            'order_date': today.strftime('%Y-%m-%d'),
            'quantity': qty,
            'unit_price': float(prod['unit_price']),
            'discount': discount,
            'total_amount': total
        })
    with open(os.path.join(DATA_DIR, 'orders_incremental.json'), 'w') as f:
        json.dump(rows, f, indent=2)
    print(f"orders_incremental.json: {len(rows)} rows")
    return pd.DataFrame(rows)

if __name__ == '__main__':
    customers = generate_customers(200)
    products = generate_products(100)
    orders = generate_orders(customers, products, 2000)
    inc = generate_incremental(customers, products, 2001, 50)
    print("Data generation finished.")
