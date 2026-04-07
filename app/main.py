from fetcher import fetch_users
from db import get_connection, create_table, insert_users
from logger import get_logger

logger = get_logger()

def process_users(users):
    """
    Filters users whose name starts with 'M' and prepares them for storage.
    """
    if not isinstance(users, list):
        raise ValueError("Invalid users data format")

    filtered = [u for u in users if u.get("name", "").startswith("M")]

    logger.info(f"Filtered {len(filtered)} users whose names start with 'M'")

    result = []
    for u in filtered:
        name = u.get("name")
        email = u.get("email")
        user_id = u.get("id")

        if not all([name, email, user_id]):
            logger.warning(f"Skipping invalid user record: {u}")
            continue

        name_len = len(name)

        logger.info(f"The name {name} contains {name_len} characters")

        result.append({
            "id": user_id,
            "name": name,
            "email": email,
            "name_character_count": name_len
        })

    return result


def run():
    """
    Main execution flow of the ingestion service.
    """
    logger.info("Starting ingestion service")

    try:
        # Step 1: Fetch users
        logger.info("Fetching users from external API")
        users = fetch_users()

        # Step 2: Process users
        logger.info("Processing users")
        processed_users = process_users(users)

        if not processed_users:
            logger.warning("No users matched filter criteria. Exiting.")
            return

        # Step 3: Connect to DB
        logger.info("Connecting to database")
        conn = get_connection()

        # Step 4: Prepare DB
        logger.info("Ensuring table exists")
        create_table(conn)

        # Step 5: Insert data
        logger.info(f"Inserting {len(processed_users)} users into database")
        insert_users(conn, processed_users)

        logger.info("Ingestion completed successfully")

    except Exception as e:
        logger.error("Fatal error during ingestion", exc_info=True)
        raise


if __name__ == "__main__":
    run()
