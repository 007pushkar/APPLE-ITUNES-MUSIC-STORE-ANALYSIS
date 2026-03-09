import sqlite3
import pandas as pd

# Database connection
conn = sqlite3.connect('itunes_analysis.db')

def run_advanced_query(query, title, insight):
    print(f"\n{'#'*30}")
    print(f"ADVANCED METRIC: {title}")
    print(f"INSIGHT: {insight}")
    print(f"{'#'*30}")
    df = pd.read_sql_query(query, conn)
    print(df)
    return df

# 1. USER SEGMENTATION (Using Subqueries & CASE)
# Isse pata chalega kaunsa customer VIP hai aur kaunsa Low Spender.
segmentation_query = """
SELECT 
    customer_id, 
    first_name || ' ' || last_name AS name,
    total_spent,
    CASE 
        WHEN total_spent > 100 THEN 'Gold (VIP)'
        WHEN total_spent BETWEEN 50 AND 100 THEN 'Silver (Regular)'
        ELSE 'Bronze (New)'
    END AS segment
FROM (
    SELECT c.customer_id, c.first_name, c.last_name, SUM(i.total) AS total_spent
    FROM customer c
    JOIN invoice i ON c.customer_id = i.customer_id
    GROUP BY 1
) AS customer_summary
ORDER BY total_spent DESC;
"""
run_advanced_query(segmentation_query, "User Segmentation", "Targeting High Spenders for Loyalty Programs.")

# 2. PRODUCT RANKING BY COUNTRY (Using Window Functions - RANK)
# Har country mein top 3 tracks kaunse hain?
ranking_query = """
WITH track_sales AS (
    SELECT 
        i.billing_country, 
        t.name AS track_name, 
        COUNT(il.quantity) AS units_sold,
        RANK() OVER(PARTITION BY i.billing_country ORDER BY COUNT(il.quantity) DESC) AS sales_rank
    FROM invoice_line il
    JOIN invoice i ON i.invoice_id = il.invoice_id
    JOIN track t ON t.track_id = il.track_id
    GROUP BY 1, 2
)
SELECT * FROM track_sales WHERE sales_rank <= 3 LIMIT 20;
"""
run_advanced_query(ranking_query, "Product Ranking by Country", "Identifying localized hits for regional marketing.")

# 3. SALES PERFORMANCE BY GENRE & MEDIA TYPE (Using CTEs)
# Kaunsa combination (e.g., Rock on MPEG) sabse zyada revenue deta hai?
performance_query = """
WITH genre_media_sales AS (
    SELECT 
        g.name AS genre, 
        m.name AS media_type, 
        SUM(il.unit_price * il.quantity) AS revenue
    FROM genre g
    JOIN track t ON g.genre_id = t.genre_id
    JOIN media_type m ON t.media_type_id = m.media_type_id
    JOIN invoice_line il ON t.track_id = il.track_id
    GROUP BY 1, 2
)
SELECT * FROM genre_media_sales 
ORDER BY revenue DESC 
LIMIT 10;
"""
run_advanced_query(performance_query, "Sales Performance Summary", "Optimizing inventory based on popular media formats.")

conn.close()