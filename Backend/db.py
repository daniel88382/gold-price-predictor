from sqlalchemy import create_engine, text

engine = create_engine("sqlite:///gold.db")

def init_db():
    with engine.begin() as conn:
        conn.execute(text("""
        CREATE TABLE IF NOT EXISTS prices(
            date TEXT PRIMARY KEY,
            gold REAL,
            usd REAL
        )
        """))
