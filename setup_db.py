import sqlite3
import pandas as pd
import os

# Database ka naam
db_name = 'itunes_analysis.db'

# Agar purani file hai toh use hata do
if os.path.exists(db_name):
    try:
        os.remove(db_name)
    except:
        pass

conn = sqlite3.connect(db_name)

# Files ki list
files = [
    "album.csv", "artist.csv", "customer.csv", "employee.csv", "genre.csv",
    "invoice.csv", "invoice_line.csv", "media_type.csv", "playlist.csv", 
    "playlist_track.csv", "track.csv"
]

print("Importing files...")

for f in files:
    if os.path.exists(f):
        df = pd.read_csv(f)
        # Table banana
        df.to_sql(f.replace('.csv', ''), conn, if_exists='replace', index=False)
        print(f"✅ {f} done!")
    else:
        print(f"❌ Error: {f} nahi mili. Kya ye isi folder mein hai?")

conn.close()
print("\nKaam ho gaya! Database ready hai.")