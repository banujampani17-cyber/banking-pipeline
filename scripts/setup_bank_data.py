import psycopg2

conn = psycopg2.connect(
    host="localhost",
    port=5432,
    database="bankdb",
    user="bankuser",
    password="bankpass"
)
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS customers (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100),
    email VARCHAR(100),
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS accounts (
    id SERIAL PRIMARY KEY,
    customer_id INT REFERENCES customers(id),
    account_type VARCHAR(20),
    balance DECIMAL(10,2),
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS transactions (
    id SERIAL PRIMARY KEY,
    account_id INT REFERENCES accounts(id),
    amount DECIMAL(10,2),
    txn_type VARCHAR(10),
    created_at TIMESTAMP DEFAULT NOW()
);
""")

for i in range(1, 51):
    cur.execute(
        "INSERT INTO customers(name, email) VALUES(%s, %s)",
        (f"Customer {i}", f"customer{i}@bank.com")
    )

conn.commit()
print("✅ Bank tables created!")
print("✅ 50 fake customers inserted!")
print("✅ Your banking database is ready!")
cur.close()
conn.close()