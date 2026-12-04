import sqlite3

conn = sqlite3.connect("certificates.db")
cursor = conn.cursor()

cursor.execute("""
UPDATE certificates
SET student_name = ?
WHERE certificate_id = ?
""", ("Test Student", "CERT-1006"))

conn.commit()
conn.close()

print("Test certificate modified successfully!")