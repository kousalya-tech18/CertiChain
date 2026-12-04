import sqlite3

# Database file name
DB_NAME = "certificates.db"


# Create database and table
def create_table():

    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS certificates (
            certificate_id TEXT PRIMARY KEY,
            student_name TEXT NOT NULL,
            institution TEXT NOT NULL,
            course TEXT NOT NULL,
            certificate_type TEXT NOT NULL,
            issue_date TEXT NOT NULL,
            certificate_hash TEXT NOT NULL,
            transaction_hash TEXT
        )
    """)
    cursor.execute("PRAGMA table_info(certificates)")
    columns = [column[1] for column in cursor.fetchall()]

    if "transaction_hash" not in columns:
        cursor.execute(
            "ALTER TABLE certificates ADD COLUMN transaction_hash TEXT"
        )

    connection.commit()
    connection.close()


# Save certificate
def save_certificate(certificate):

    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO certificates (
            certificate_id,
            student_name,
            institution,
            course,
            certificate_type,
            issue_date,
            certificate_hash,
            transaction_hash
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        certificate["certificate_id"],
        certificate["student_name"],
        certificate["institution"],
        certificate["course"],
        certificate["certificate_type"],
        certificate["issue_date"],
        certificate["hash"],
        certificate["transaction_hash"]
    ))

    connection.commit()
    connection.close()


# Get all certificates
def get_all_certificates():

    connection = sqlite3.connect(DB_NAME)
    connection.row_factory = sqlite3.Row

    cursor = connection.cursor()

    cursor.execute("SELECT * FROM certificates")

    certificates = [dict(row) for row in cursor.fetchall()]

    connection.close()

    print("DATABASE COLUMNS:", certificates[0].keys() if certificates else "No certificates")
        
    return certificates


# Get certificate using ID
def get_certificate(certificate_id):

    connection = sqlite3.connect(DB_NAME)
    connection.row_factory = sqlite3.Row

    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM certificates WHERE certificate_id = ?",
        (certificate_id,)
    )

    result = cursor.fetchone()

    connection.close()

    return dict(result) if result else None