import sqlite3
from pathlib import Path

DB_PATH = Path(r"..\Reference\LegalDocumentMetadata.db")


def create_db(path):
    """Creates a database table for storing metadata of legal documents."""
    with sqlite3.connect(path) as conn:
        cursor = conn.cursor()

        query = """
        CREATE TABLE IF NOT EXISTS Document_Extraction_Logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            file_name TEXT,
            doc_type TEXT,
            parties TEXT,
            governing_law TEXT,
            process_date DATETIME DEFAULT CURRENT_TIMESTAMP,
            status TEXT, -- 'Success' or 'Error'
            raw_ai_output TEXT
        );
        """

        cursor.execute(query)

        conn.commit()

if __name__ == '__main__':
    if not DB_PATH.exists():
        create_db(DB_PATH)
        print('Database created.')
    else:
        print('Database already exists.')


