
from app.database.mongodb import get_mongo_client, get_database

try:
    client = get_mongo_client()

    database = get_database()

    print("MongoDB connected successfully!")
    print("Database:", database.name)
    print("Collections:", database.list_collection_names())

except Exception as error:
    print("MongoDB connection failed:", error)

finally:
    from app.database.mongodb import close_mongo_connection
    close_mongo_connection()
