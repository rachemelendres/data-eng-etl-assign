import csv
import logging
import os
import sys
import time

from src.db_helper import DatabaseConnection

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("logs/sql_etl_process.log"),
        logging.StreamHandler(sys.stdout),
    ],
)

logger = logging.getLogger(__name__)


def extract_customer_data(min_age: int = 18, max_age: int = 35):
    """Extract customer purchase data from the database.

    Args:
        min_age: Minimum customer age to include
        max_age: Maximum customer age to include

    Returns:
        List of tuples containing customer purchase data
    """
    logger.info("Starting data extraction...")

    logger.info("Connecting to database...")
    db = DatabaseConnection()
    logger.info("Database connection established successfully")

    logger.info(f"Query parameters - Age range: {min_age} to {max_age}")

    logger.info("Executing customer purchase query...")
    query = """
    SELECT 
        c.customer_id AS Customer,
        c.age AS Age,
        i.item_name AS Item,
        CAST(SUM(COALESCE(o.quantity, 0)) AS INT) AS Quantity
    FROM customers c
        INNER JOIN sales s ON c.customer_id = s.customer_id 
        INNER JOIN orders o ON s.sales_id = o.sales_id
        INNER JOIN items i ON o.item_id = i.item_id
    WHERE c.age BETWEEN ? AND ?
    GROUP BY c.customer_id, c.age, i.item_id
    HAVING SUM(COALESCE(o.quantity, 0)) > 0
    ORDER BY c.customer_id, i.item_name
    """

    rows = db.execute_query(query, (min_age, max_age))
    logger.info(f"Query executed successfully - Retrieved {len(rows)} records")

    if not rows:
        logger.warning("No data found matching the criteria")
        return []

    logger.info("Data extraction completed successfully")
    return rows


def load_data_to_csv(data, output_filename: str = "sql_solution.csv"):
    """Load data to CSV file.

    Args:
        data: List of tuples containing the data to export
        output_filename: Name of the output CSV file
    """
    logger.info("Starting data loading to CSV...")

    if not data:
        logger.warning("No data provided for CSV export")
        return

    output_dir = "output"
    os.makedirs(output_dir, exist_ok=True)
    logger.info(f"Output directory found: {output_dir}")

    output_file_path = os.path.join(output_dir, output_filename)
    logger.info(f"Writing {len(data)} records to {output_file_path}...")

    try:
        with open(output_file_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f, delimiter=";")

            headers = ["Customer", "Age", "Item", "Quantity"]
            writer.writerow(headers)
            logger.info(f"CSV headers written: {headers}")

            writer.writerows(data)

        if os.path.exists(output_file_path):
            file_size = os.path.getsize(output_file_path)
            logger.info("CSV export completed successfully")
            logger.info(f"Output file: {os.path.relpath(output_file_path)}")
            logger.info(f"File size: {file_size} bytes")
            logger.info(f"Records exported: {len(data)}")
        else:
            logger.error("Output file was not created")

    except Exception as e:
        logger.error(f"Failed to write CSV file: {str(e)}")
        raise


def main():
    """Main ETL process orchestrator."""
    logger.info("Starting ETL process for customer purchase analysis")
    start_time = time.time()

    # Extract data
    customer_data = extract_customer_data(min_age=18, max_age=35)

    # Load data to CSV
    load_data_to_csv(customer_data)

    elapsed_time = time.time() - start_time
    logger.info(f"ETL process completed successfully in {elapsed_time:.2f} seconds")


if __name__ == "__main__":
    main()
