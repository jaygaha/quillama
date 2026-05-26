from src.database import create_db_and_tables, seed_database

if __name__ == "__main__":
    create_db_and_tables()
    seed_database()
    
    print("Database init & seeded successfully")