/*
  APPLE ITUNES MUSIC STORE ANALYSIS
  Author: Pushkar Malhotra
  Tools: SQLite / SQL
*/

-- ==========================================================
-- BASIC ANALYSIS (Q1 - Q5)
-- ==========================================================

-- Q1: Who is the senior most employee based on job title?
SELECT * FROM employee 
ORDER BY levels DESC 
LIMIT 1;

-- Q2: Which countries have the most Invoices?
SELECT billing_country, COUNT(*) AS total_invoices 
FROM invoice 
GROUP BY billing_country 
ORDER BY total_invoices DESC;

-- Q3: What are the top 3 values of total invoices?
SELECT total FROM invoice 
ORDER BY total DESC 
LIMIT 3;

-- Q4: Which city has the best customers? (Highest revenue)
SELECT billing_city, SUM(total) AS total_revenue 
FROM invoice 
GROUP BY billing_city 
ORDER BY total_revenue DESC 
LIMIT 1;

-- Q5: Who is the best customer? (Highest lifetime spender)
SELECT c.customer_id, c.first_name, c.last_name, SUM(i.total) AS total_spent
FROM customer c
JOIN invoice i ON c.customer_id = i.customer_id
GROUP BY c.customer_id
ORDER BY total_spent DESC
LIMIT 1;


-- ==========================================================
-- INTERMEDIATE ANALYSIS (Q6 - Q8)
-- ==========================================================

-- Q6: Return the email, first name, last name, & Genre of all Rock Music listeners.
SELECT DISTINCT email, first_name, last_name, g.name AS genre_name
FROM customer c
JOIN invoice i ON c.customer_id = i.customer_id
JOIN invoice_line il ON i.invoice_id = il.invoice_id
JOIN track t ON il.track_id = t.track_id
JOIN genre g ON t.genre_id = g.genre_id
WHERE g.name = 'Rock'
ORDER BY email ASC;

-- Q7: Artist name and total track count of the top 10 rock bands.
SELECT a.name, COUNT(t.track_id) AS track_count
FROM artist a
JOIN album al ON a.artist_id = al.artist_id
JOIN track t ON al.album_id = t.album_id
JOIN genre g ON t.genre_id = g.genre_id
WHERE g.name = 'Rock'
GROUP BY a.name
ORDER BY track_count DESC
LIMIT 10;

-- Q8: Track names longer than the average song length.
SELECT name, milliseconds 
FROM track
WHERE milliseconds > (SELECT AVG(milliseconds) FROM track)
ORDER BY milliseconds DESC;


-- ==========================================================
-- ADVANCED ANALYTICS (CTEs & WINDOW FUNCTIONS)
-- ==========================================================

-- Q10: Amount spent by each customer on specific artists.
SELECT c.customer_id, c.first_name, a.name AS artist_name, 
       SUM(il.unit_price * il.quantity) AS amount_spent
FROM customer c
JOIN invoice i ON c.customer_id = i.customer_id
JOIN invoice_line il ON i.invoice_id = il.invoice_id
JOIN track t ON il.track_id = t.track_id
JOIN album al ON t.album_id = al.album_id
JOIN artist a ON al.artist_id = a.artist_id
GROUP BY 1, 2, 3
ORDER BY amount_spent DESC;

-- Q11: Most popular music genre for each country (Using CTE & Window Function)
WITH popular_genre AS (
    SELECT COUNT(il.quantity) AS purchases, c.country, g.name, 
    ROW_NUMBER() OVER(PARTITION BY c.country ORDER BY COUNT(il.quantity) DESC) AS RowNo 
    FROM invoice_line il
    JOIN invoice i ON i.invoice_id = il.invoice_id
    JOIN customer c ON c.customer_id = i.customer_id
    JOIN track t ON t.track_id = il.track_id
    JOIN genre g ON g.genre_id = t.genre_id
    GROUP BY 2, 3
)
SELECT * FROM popular_genre WHERE RowNo = 1;

-- Q12: Customer that has spent the most on music for each country.
WITH customer_with_country AS (
    SELECT c.customer_id, first_name, last_name, billing_country, SUM(total) AS total_spending,
    ROW_NUMBER() OVER(PARTITION BY billing_country ORDER BY SUM(total) DESC) AS RowNo 
    FROM invoice i
    JOIN customer c ON c.customer_id = i.customer_id
    GROUP BY 1, 2, 3, 4
)
SELECT * FROM customer_with_country WHERE RowNo = 1;

-- ==========================================================
-- EXPLORATORY DATA ANALYSIS (EDA)
-- ==========================================================

-- Q13: Playlist popularity based on track count.
SELECT p.name AS playlist_name, COUNT(pt.track_id) AS track_count
FROM playlist p
JOIN playlist_track pt ON p.playlist_id = pt.playlist_id
GROUP BY playlist_name
ORDER BY track_count DESC;

-- Q14: Revenue trends based on Media Type (MPEG vs AAC).
SELECT m.name AS media_type, SUM(il.unit_price * il.quantity) AS revenue
FROM media_type m
JOIN track t ON m.media_type_id = t.media_type_id
JOIN invoice_line il ON t.track_id = il.track_id
GROUP BY media_type;

-- Q15: Global Sales performance by Genre.
SELECT g.name, SUM(il.unit_price * il.quantity) AS total_sales
FROM genre g
JOIN track t ON g.genre_id = t.genre_id
JOIN invoice_line il ON t.track_id = il.track_id
GROUP BY g.name
ORDER BY total_sales DESC;