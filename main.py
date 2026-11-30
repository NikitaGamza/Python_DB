from src.db_create import db_create, create_tables_db


if __name__ == "__main__":
    db_name, user, password = "db_flying", "postgres", "123456"

    db_create(db_name, user, password)
    create_tables_db(db_name, user, password)