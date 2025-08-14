# Data Engineering ETL Assignment

This project implements ETL (Extract, Transform, Load) processes for customer purchase analysis using both SQL and pandas approaches.

## Project Structure

```
data-eng-etl-assign/
├── src/
│   ├── sql_solution.py      # SQL-based ETL implementation
│   ├── pandas_solution.py   # Pandas-based ETL implementation
│   └── db_helper.py         # Database connection helper class
├── data/
│   └── S30 ETL Assignment.db # SQLite database file
├── output/                  # Generated CSV files
├── logs/                    # Process logs
└── tests/                   # Unit tests
```

## Prerequisites

- Python 3.10+
- uv package manager

## Installation

```bash
# Install dependencies
uv sync
```

## Running the ETL Scripts

### SQL Solution
```bash
# Run from project root
uv run python -m src.sql_solution
```

### Pandas Solution
```bash
# Run from project root
uv run python -m src.pandas_solution
```

## Output Files

### CSV Results
- **`output/sql_solution.csv`** - Results from SQL-based ETL
- **`output/pandas_solution.csv`** - Results from pandas-based ETL

Both files contain customer purchase data with columns:
- `Customer` - Customer ID
- `Age` - Customer age (18-35 range)
- `Item` - Item name
- `Quantity` - Total quantity purchased

### Log Files
- **`logs/sql_etl_process.log`** - SQL ETL process logs
- **`logs/pandas_etl_process.log`** - Pandas ETL process logs

## Features

- **Age Filtering**: Customers aged 18-35 only
- **Data Aggregation**: Sums quantities by customer and item
- **Business Rules**: No decimal quantities (whole items only)
- **Comprehensive Logging**: Detailed process tracking

## Testing

```bash
# Run unit tests
uv run python -m pytest -v tests/

```
