import os
import pandas as pd
from sqlalchemy import Engine, create_engine, text, types
from dotenv import load_dotenv

"""
USAGE:
1. Create a .env file in the same directory as this script with the following variables:
    DB_USER=your_db_username
    DB_PASSWORD=your_db_password
    DB_HOST=your_db_host (e.g., localhost or 127.0.0.*)
    DB_PORT=your_db_port (e.g., 5432 for PostgreSQL, 3306 for MySQL)
    DB_NAME=your_desired_database_name
    DB_TYPE=your_db_type (e.g., postgresql+psycopg2 or mysql+pymysql)


2. Place your data files (CSV or Excel) in a folder (e.g., ~/Desktop/db_data). 
3. Update the 'data_folder' variable in the script("__main__") to point to folder_path in #2.
4. Run script: python sql_populateDB.py
5. Check your db to see the new database and tables created with the data from your files. 

Notes:
Each file will create a table named after the file name(without extension). 
The script will also attempt to set a primary key on any column containing 'id' in its name, 
if it is numeric or string type.
"""


# 1. Load credentials from your .env file
load_dotenv()

USER = os.getenv('DB_USER')
PASSWORD = os.getenv('DB_PASSWORD')
HOST = os.getenv('DB_HOST')
PORT = os.getenv('DB_PORT')
DB_NAME = os.getenv('DB_NAME')
DB_TYPE = os.getenv('DB_TYPE')


def create_db_engine() -> Engine:
    db_name_lower = DB_NAME.lower() # Ensure database name is lowercase for consistency

    if db_use == 'postgresql':
        server_engine = create_engine(f'{DB_TYPE}://{USER}:{PASSWORD}@{HOST}:{PORT}/postgres', isolation_level='AUTOCOMMIT')
        with server_engine.connect() as conn:
            exists = conn.execute(text(f"SELECT 1 FROM pg_database WHERE datname='{db_name_lower}'")).scalar()
            print(f"Checking if database '{db_name_lower}' exists: {exists}")

            if not exists:
                conn.execute(text(f"CREATE DATABASE {db_name_lower}"))
                print(f"Database '{db_name_lower}' created successfully.")
            else:
                print(f"Database '{db_name_lower}' already exists.")

        server_engine.dispose()

    else:
        #for mysql db
        server_engine = create_engine(f'{DB_TYPE}://{USER}:{PASSWORD}@{HOST}:{PORT}')

        with server_engine.connect() as conn:
            conn.execute(text(f"CREATE DATABASE IF NOT EXISTS {db_name_lower}"))
            conn.commit() # Ensure the creation is committed


    db_url = f"{DB_TYPE}://{USER}:{PASSWORD}@{HOST}:{PORT}/{db_name_lower}"
    db_engine = create_engine(db_url)
    print(f"Connected to database: {db_name_lower}")
    return db_engine


def read_data(file_path):
    #Read the file based on extension
    if file_path.endswith('.csv'):
        df = pd.read_csv(file_path)
    elif file_path.endswith(('.xls', '.xlsx')):
        df = pd.read_excel(file_path)
    else:
        print("Unsupported file format!")
        return
    print(f"Reading file: {file_path}")
    return df


def custom_data_types(df):
    sql_dtype_map = {}
    # Example of custom data type conversion (you can expand this as needed)
    for col in df.columns:
        col_lower = col.lower()

        if 'date' in col_lower:
            df[col] = pd.to_datetime(df[col], errors='coerce') # Convert to datetime, coerce errors to NaT
            sql_dtype_map[col] = types.DateTime()
        elif 'id' in col_lower and pd.api.types.is_numeric_dtype(df[col]):
            sql_dtype_map[col] = types.BigInteger()
        elif pd.api.types.is_string_dtype(df[col]):
            sql_dtype_map[col] = types.String(255) # Default to VARCHAR(255) for string columns

    print("Custom data types applied where necessary.")
    return (df, sql_dtype_map)


def add_pk_to_table(db_engine, table_name, pk_column, pk_sql_type):
    with db_engine.connect() as conn:
        if db_use == 'mysql':
            # Check if the primary key already exists
            result = conn.execute(text(f"SHOW KEYS FROM {table_name} WHERE Key_name = 'PRIMARY'"))
            
            if result.fetchone():
                print(f"Primary key already exists on table '{table_name}'. Skipping PK addition.")
                return 
            
            conn.execute(text(f"ALTER TABLE {table_name} MODIFY {pk_column} {pk_sql_type} NOT NULL"))
 
        elif db_use == 'postgresql':
            conn.execute(text(f'ALTER TABLE "{table_name}" ALTER COLUMN "{pk_column}" TYPE {pk_sql_type};'))
            conn.execute(text(f'ALTER TABLE "{table_name}" ALTER COLUMN "{pk_column}" SET NOT NULL;'))

       
        # Add primary key to the specified column
        try:
            conn.execute(text(f"ALTER TABLE {table_name} ADD PRIMARY KEY ({pk_column})"))
            conn.commit()
            print(f"Primary key added to column '{pk_column}' in table '{table_name}'.")
        except Exception as e:
            print(f"Error adding primary key: {e}")


def populate_db(file_path):
    # Dynamic table name depending on file name    
    file = os.path.basename(file_path)
    table_name = (os.path.splitext(file)[0]).lower()

    # Create Database if not exists and Connect to new DB and upload
    db_engine = create_db_engine()

    # Read data from inputted files
    df = read_data(file_path)
    df = df.convert_dtypes() # Convert columns to best possible dtypes
    df, sql_dtype_map = custom_data_types(df)

    print(f"Uploading data to table '{table_name}'...")
    df.to_sql(name=table_name, con=db_engine, if_exists='replace', index=False, dtype=sql_dtype_map)

    pk_column = next((col for col in df.columns if 'id' in col.lower()), None)
    if pk_column:
        if pd.api.types.is_numeric_dtype(df[pk_column]):
            pk_sql_type = "BIGINT"
        else:
            #If it's a string, we use VARCHAR(255)
            pk_sql_type = "VARCHAR(255)"
        add_pk_to_table(db_engine, table_name, pk_column, pk_sql_type)

    print(f"Success! Data from '{file}' is now in table '{table_name}'.")


if __name__ == "__main__":
    if DB_TYPE == 'postgresql+psycopg2':
        db_use = 'postgresql'
    elif DB_TYPE == 'mysql+pymysql':
        db_use = 'mysql'
    else:
        raise ValueError("Unsupported DB_TYPE. Please use 'postgresql+psycopg2' or 'mysql+pymysql'.")

    print(f"Using database type: {db_use}")

    data_folder = os.path.expanduser("~/Desktop/db_data") #to update path which contains the data files
    os.chdir(data_folder) 
    for item in os.listdir():
        if os.path.isfile(item) and not item.startswith('.'): #to ignore hidden files
            populate_db(item)

    
