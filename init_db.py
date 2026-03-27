from app.db import ensure_db_ready


if __name__ == "__main__":
    created_new = ensure_db_ready()
    if created_new:
        print("Database initialized: fruit_store.db")
    else:
        print("Database already exists, tables checked: fruit_store.db")
