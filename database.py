import sqlite3

DATABASE_NAME = "home_design.db"


def get_connection():
    connection = sqlite3.connect(DATABASE_NAME)
    connection.row_factory = sqlite3.Row
    return connection


def create_tables():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_name TEXT NOT NULL,
            owner_name TEXT,
            plot_type TEXT DEFAULT 'Residential',
            floors INTEGER DEFAULT 1,
            construction_quality TEXT DEFAULT 'Standard',
            total_area REAL DEFAULT 0,
            estimated_cost REAL DEFAULT 0,
            land_width REAL DEFAULT 40,
            land_length REAL DEFAULT 60,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("PRAGMA table_info(projects)")
    columns = [row[1] for row in cursor.fetchall()]
    if 'land_width' not in columns:
        cursor.execute("ALTER TABLE projects ADD COLUMN land_width REAL DEFAULT 40")
    if 'land_length' not in columns:
        cursor.execute("ALTER TABLE projects ADD COLUMN land_length REAL DEFAULT 60")

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS rooms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER NOT NULL,
            room_type TEXT NOT NULL,
            width REAL NOT NULL,
            length REAL NOT NULL,
            area REAL NOT NULL,
            position_x INTEGER DEFAULT 0,
            position_y INTEGER DEFAULT 0,
            floor_number INTEGER DEFAULT 1,
            FOREIGN KEY (project_id) REFERENCES projects(id)
        )
    """)

    cursor.execute("PRAGMA table_info(rooms)")
    columns = [row[1] for row in cursor.fetchall()]
    if 'floor_number' not in columns:
        cursor.execute("ALTER TABLE rooms ADD COLUMN floor_number INTEGER DEFAULT 1")

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS furniture (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER NOT NULL,
            room_id INTEGER,
            furniture_name TEXT NOT NULL,
            position_x INTEGER DEFAULT 0,
            position_y INTEGER DEFAULT 0,
            FOREIGN KEY (project_id) REFERENCES projects(id),
            FOREIGN KEY (room_id) REFERENCES rooms(id)
        )
    """)

    connection.commit()
    connection.close()
