import sqlite3
import pandas as pd
import os

# --- STEP 1: DATABASE SETUP ---
db_name = 'itunes_analysis.db'
conn = sqlite3.connect(db_name)

# List of all 11 CSV files
files = [
    "album.csv", "artist.csv", "customer.csv", "employee.csv", "genre.csv",
    "invoice.csv", "invoice_line.csv", "media_type.csv", "playlist.csv", 
    "playlist_track.csv", "track.csv"
]

print("--- Step 1: Importing CSV Files into SQLite ---")
for f in files:
    if os.path.exists(f):
        df = pd.read_csv(f)
        table_name = f.replace('.csv', '').lower()
        df.to_sql(table_name, conn, if_exists='replace', index=False)
        print(f"✅ Table '{table_name}' is ready.")
    else:
        print(f"❌ Error: {f} not found!")

# --- STEP 2: QUERY RUNNER FUNCTION ---
def run_query(query, question_no, caption):
    print(f"\n{'='*20}")
    print(f"QUESTION {question_no}: {caption}")
    print(f"{'='*20}")
    try:
        result = pd.read_sql_query(query, conn)
        print(result)
    except Exception as e:
        print(f"Error executing query: {e}")

# --- STEP 3: EXECUTING Q1 TO Q15 ---

# Q1: Senior most employee based on job title
run_query("SELECT * FROM employee ORDER BY levels DESC LIMIT 1;", 1, "Senior Most Employee")

# Q2: Countries with most Invoices
run_query("SELECT billing_country, COUNT(*) AS total_invoices FROM invoice GROUP BY billing_country ORDER BY total_invoices DESC;", 2, "Most Invoices by Country")

# Q3: Top 3 invoice values
run_query("SELECT total FROM invoice ORDER BY total DESC LIMIT 3;", 3, "Top 3 Invoice Values")

# Q4: City with best customers (Highest Revenue)
run_query("SELECT billing_city, SUM(total) AS total_revenue FROM invoice GROUP BY billing_city ORDER BY total_revenue DESC LIMIT 1;", 4, "Best City for Revenue")

# Q5: Best customer (Who spent the most)
run_query("SELECT c.customer_id, c.first_name, c.last_name, SUM(i.total) AS total_spent FROM customer c JOIN invoice i ON c.customer_id = i.customer_id GROUP BY c.customer_id ORDER BY total_spent DESC LIMIT 1;", 5, "Best Customer")

# Q6: Rock Music listeners (A-Z Email)
run_query("SELECT DISTINCT email, first_name, last_name, g.name AS genre FROM customer c JOIN invoice i ON c.customer_id = i.customer_id JOIN invoice_line il ON i.invoice_id = il.invoice_id JOIN track t ON il.track_id = t.track_id JOIN genre g ON t.genre_id = g.genre_id WHERE g.name = 'Rock' ORDER BY email ASC;", 6, "Rock Music Listeners")

# Q7: Top 10 Rock Bands
run_query("SELECT a.name, COUNT(t.track_id) AS track_count FROM artist a JOIN album al ON a.artist_id = al.artist_id JOIN track t ON al.album_id = t.album_id JOIN genre g ON t.genre_id = g.genre_id WHERE g.name = 'Rock' GROUP BY a.name ORDER BY track_count DESC LIMIT 10;", 7, "Top 10 Rock Bands")

# Q8: Tracks longer than average song length
run_query("SELECT name, milliseconds FROM track WHERE milliseconds > (SELECT AVG(milliseconds) FROM track) ORDER BY milliseconds DESC;", 8, "Songs Longer than Average")

# Q9: Monthly Revenue Trends (Exploratory Analysis)
run_query("SELECT strftime('%Y-%m', invoice_date) AS month, SUM(total) AS revenue FROM invoice GROUP BY month ORDER BY month;", 9, "Monthly Revenue Trends")

# Q10: Amount spent by each customer on artists
run_query("SELECT c.customer_id, c.first_name, a.name AS artist_name, SUM(il.unit_price * il.quantity) AS spent FROM customer c JOIN invoice i ON c.customer_id = i.customer_id JOIN invoice_line il ON i.invoice_id = il.invoice_id JOIN track t ON il.track_id = t.track_id JOIN album al ON t.album_id = al.album_id JOIN artist a ON al.artist_id = a.artist_id GROUP BY 1, 2, 3 ORDER BY spent DESC LIMIT 10;", 10, "Customer Spend on Artists")

# Q11: Most popular music genre for each country
run_query("""WITH popular_genre AS (
    SELECT COUNT(il.quantity) AS purchases, c.country, g.name, 
    ROW_NUMBER() OVER(PARTITION BY c.country ORDER BY COUNT(il.quantity) DESC) AS RowNo 
    FROM invoice_line il JOIN invoice i ON i.invoice_id = il.invoice_id JOIN customer c ON c.customer_id = i.customer_id 
    JOIN track t ON t.track_id = il.track_id JOIN genre g ON g.genre_id = t.genre_id GROUP BY 2, 3
) SELECT * FROM popular_genre WHERE RowNo = 1;""", 11, "Popular Genre per Country")

# Q12: Top spending customer for each country
run_query("""WITH customer_spending AS (
    SELECT c.customer_id, first_name, last_name, billing_country, SUM(total) AS total_spent,
    ROW_NUMBER() OVER(PARTITION BY billing_country ORDER BY SUM(total) DESC) AS RowNo 
    FROM invoice i JOIN customer c ON c.customer_id = i.customer_id GROUP BY 1, 2, 3, 4
) SELECT * FROM customer_spending WHERE RowNo = 1;""", 12, "Top Customer per Country")

# Q13: Playlist popularity (Track Count)
run_query("SELECT p.name AS playlist, COUNT(pt.track_id) AS tracks FROM playlist p JOIN playlist_track pt ON p.playlist_id = pt.playlist_id GROUP BY playlist ORDER BY tracks DESC;", 13, "Playlist Popularity")

# Q14: Revenue by Media Type
run_query("SELECT m.name AS media, SUM(il.unit_price * il.quantity) AS revenue FROM media_type m JOIN track t ON m.media_type_id = t.media_type_id JOIN invoice_line il ON t.track_id = il.track_id GROUP BY media ORDER BY revenue DESC;", 14, "Revenue by Media Type")

# Q15: Global Sales by Genre
run_query("SELECT g.name, SUM(il.unit_price * il.quantity) AS sales FROM genre g JOIN track t ON g.genre_id = t.genre_id JOIN invoice_line il ON t.track_id = il.track_id GROUP BY g.name ORDER BY sales DESC;", 15, "Global Sales by Genre")

conn.close()
print("\n--- Project Analysis Complete! ---")
