import logging
import os
import sys
import time

import pandas as pd

from src.db_helper import DatabaseConnection

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("logs/pandas_etl_process.log"),
        logging.StreamHandler(sys.stdout),
    ],
)

logger = logging.getLogger(__name__)


def extract_customers_table(min_age: int = 18, max_age: int = 35):
    """Extract customers table data.

    Args:
        min_age: Minimum customer age to include
        max_age: Maximum customer age to include

    Returns:
        pandas.DataFrame containing customer data
    """
    logger.info("Extracting customers table...")
    db = DatabaseConnection()

    customers_query = "SELECT customer_id, age FROM customers"
    with db.manage_cursor() as cursor:
        customers = pd.read_sql_query(customers_query, cursor.connection)

    logger.info(f"Extracted {len(customers)} customers")
    logger.info(f"Filtering customers aged between {min_age} and {max_age}..")
    customers = customers[customers["age"].between(min_age, max_age)]
    logger.info(
        f"Filtered to {len(customers)} customers in age range {min_age}-{max_age}"
    )
    return customers


def extract_sales_table():
    """Extract sales table data.

    Returns:
        pandas.DataFrame containing sales data
    """
    logger.info("Extracting sales table...")
    db = DatabaseConnection()

    sales_query = "SELECT sales_id, customer_id FROM sales"
    with db.manage_cursor() as cursor:
        sales = pd.read_sql_query(sales_query, cursor.connection)

    logger.info(f"Extracted {len(sales)} sales records")
    return sales


def extract_orders_table():
    """Extract orders table data.

    Returns:
        pandas.DataFrame containing orders data
    """
    logger.info("Extracting orders table...")
    db = DatabaseConnection()

    orders_query = "SELECT sales_id, item_id, quantity FROM orders"
    with db.manage_cursor() as cursor:
        orders = pd.read_sql_query(orders_query, cursor.connection)

    logger.info(f"Extracted {len(orders)} order records")
    return orders


def extract_items_table():
    """Extract items table data.

    Returns:
        pandas.DataFrame containing items data
    """
    logger.info("Extracting items table...")
    db = DatabaseConnection()

    items_query = "SELECT item_id, item_name FROM items"
    with db.manage_cursor() as cursor:
        items = pd.read_sql_query(items_query, cursor.connection)

    logger.info(f"Extracted {len(items)} items")
    return items


def merge_extracted_data(
    customers: pd.DataFrame,
    sales: pd.DataFrame,
    orders: pd.DataFrame,
    items: pd.DataFrame,
):
    """Merge extracted data from multiple tables into a single DataFrame.

    Args:
        customers: pandas.DataFrame containing customer data
        sales: pandas.DataFrame containing sales data
        orders: pandas.DataFrame containing orders data
        items: pandas.DataFrame containing items data

    Returns:
        pandas.DataFrame containing merged data
    """
    logger.info("Merging data...")

    # Join customers with sales
    customer_sales = pd.merge(customers, sales, on="customer_id", how="inner")
    logger.info(f"Customer-Sales join resulted in {len(customer_sales)} records")

    # Join with orders
    sales_orders = pd.merge(customer_sales, orders, on="sales_id", how="inner")
    logger.info(f"Sales-Orders join resulted in {len(sales_orders)} records")

    # Join with items
    full_data = pd.merge(sales_orders, items, on="item_id", how="inner")
    logger.info(f"Final join resulted in {len(full_data)} records")

    return full_data


def transform_data(merged_data: pd.DataFrame):
    """Apply transformations to the merged data.

    Args:
        merged_data: pandas.DataFrame containing merged data

    Returns:
        pandas.DataFrame containing transformed data
    """
    logger.info("Filling null quantity values with 0...")
    merged_data["quantity"] = merged_data["quantity"].fillna(0)
    logger.info("Performing aggregation to get total quantity of items purchased...")

    aggregated = (
        merged_data.groupby(["customer_id", "age", "item_name"])
        .agg({"quantity": "sum"})
        .reset_index()
    )
    logger.info(f"Total aggregated records: {len(aggregated)}")

    logger.info("Filtering out records with zero total quantity...")
    aggregated = aggregated[aggregated["quantity"] > 0]
    logger.info(f"After filtering zero total quantity: {len(aggregated)} records")

    logger.info("Renaming columns to expected schema output...")
    result = aggregated.rename(
        columns={
            "customer_id": "Customer",
            "age": "Age",
            "item_name": "Item",
            "quantity": "Quantity",
        }
    )

    logger.info("Casting `Quantity` to integer (no decimal points allowed)...")
    result["Quantity"] = result["Quantity"].astype(int)

    logger.info("Sorting records by `Customer` and `Item`...")
    result = result.sort_values(
        ["Customer", "Item"], ascending=[True, True]
    ).reset_index(drop=True)

    logger.info("Finalizing data extraction...")
    logger.info(f"Pandas data transformation completed - {len(result)} records")
    return result


def load_dataframe_to_csv(
    result: pd.DataFrame, output_filename: str = "pandas_solution.csv"
):
    """Load DataFrame to CSV file.

    Args:
        result: pandas DataFrame containing the data to export
        output_filename: Name of the output CSV file
    """
    logger.info("Loading DataFrame to CSV file...")

    if result is None or result.empty:
        logger.warning("No data provided for CSV export")
        return

    output_dir = "output"
    os.makedirs(output_dir, exist_ok=True)
    logger.info(f"Output directory found: {output_dir}")

    output_file_path = os.path.join(output_dir, output_filename)
    logger.info(f"Writing {len(result)} records to {output_file_path}...")

    try:
        result.to_csv(output_file_path, sep=";", index=False, encoding="utf-8")

        if os.path.exists(output_file_path):
            file_size = os.path.getsize(output_file_path)
            logger.info("CSV export completed successfully")
            logger.info(f"Output file: {os.path.relpath(output_file_path)}")
            logger.info(f"File size: {file_size} bytes")
            logger.info(f"Records exported: {len(result)}")

            # Log sample of data
            logger.info("Sample data preview:")
            logger.info(f"\n{result.head().to_string()}")
        else:
            logger.error("Output file was not created")

    except Exception as e:
        logger.error(f"Failed to write CSV file: {str(e)}")
        raise


def main():
    """Main ETL process orchestrator for pandas solution."""
    logger.info("Starting pandas ETL process for customer purchase analysis")
    start_time = time.time()
    # Extract data
    customers = extract_customers_table(min_age=18, max_age=35)
    sales = extract_sales_table()
    orders = extract_orders_table()
    items = extract_items_table()

    # Merge data into a single DataFrame
    merged_data = merge_extracted_data(customers, sales, orders, items)

    # Transform data
    result = transform_data(merged_data)

    # Load data to CSV
    load_dataframe_to_csv(result)

    elapsed_time = time.time() - start_time
    logger.info(
        f"Pandas ETL process completed successfully in {elapsed_time:.2f} seconds"
    )


if __name__ == "__main__":
    main()
