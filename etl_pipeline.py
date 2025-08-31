import pandas as pd
from sqlalchemy import create_engine
import pyodbc
import logging
import traceback
from datetime import datetime
from dotenv import load_dotenv
import os
import smtplib
from email.message import EmailMessage
import shutil

# Author and metadata
AUTHOR = "Ferdous"
VERSION = "1.0"
DESCRIPTION = "Professional ETL pipeline with audit logging and metadata."

# Setup logging
logging.basicConfig(
    filename="etl_pipeline.log",
    level=logging.INFO,
    format="%(asctime)s %(levelname)s: %(message)s"
)

# Load environment variables
load_dotenv()

def send_notification_email(message, subject="ETL Pipeline Notification"):
    """Send email notification using environment variables"""
    email_user = os.getenv('EMAIL_USER')
    email_pass = os.getenv('EMAIL_PASS')
    smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
    smtp_port = int(os.getenv('SMTP_PORT', 587))
    email_to = os.getenv('EMAIL_TO')
    
    if not all([email_user, email_pass, email_to]):
        logging.warning("Email configuration incomplete. Skipping email notification.")
        return
    
    msg = EmailMessage()
    msg.set_content(message)
    msg['Subject'] = subject
    msg['From'] = email_user
    msg['To'] = email_to
    
    try:
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(email_user, email_pass)
            server.send_message(msg)
        logging.info("Email notification sent successfully.")
    except Exception as e:
        logging.error(f"Failed to send email: {e}")

def log_audit(status, records_processed):
    """Log audit information"""
    audit_file = "etl_audit.log"
    with open(audit_file, "a") as f:
        f.write(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')},{AUTHOR},{status},{records_processed}\n")

def get_database_connection():
    """Create database connection using environment variables"""
    server = os.getenv('DB_SERVER', 'localhost')
    database = os.getenv('DB_NAME', 'your_database')
    username = os.getenv('DB_USERNAME', 'your_username')
    password = os.getenv('DB_PASSWORD', '')
    
    # For Windows Authentication (if no password provided)
    if not password:
        connection_string = f"mssql+pyodbc://{username}@{server}/{database}?driver=ODBC+Driver+17+for+SQL+Server&trusted_connection=yes"
    else:
        connection_string = f"mssql+pyodbc://{username}:{password}@{server}/{database}?driver=ODBC+Driver+17+for+SQL+Server"
    
    return create_engine(connection_string)

def get_last_run_time():
    """Get the last run time for incremental loading"""
    # Placeholder for getting the last run time, implement as needed
    return None

def update_pipeline():
    """Main ETL pipeline function"""
    try:
        logging.info(f"ETL pipeline started by {AUTHOR}. Version: {VERSION}. Description: {DESCRIPTION}")
        
        # Load data from configurable paths
        data_dir = os.getenv('DATA_DIRECTORY', '.')
        
        customers_path = os.path.join(data_dir, "Chapter_3", "H+ Sport Customers.xlsx")
        products_path = os.path.join(data_dir, "Chapter_4", "H+ Sport products.xlsx")
        orders_path = os.path.join(data_dir, "Chapter_4", "H+ Sport orders.xlsx")
        employees_path = os.path.join(data_dir, "Chapter_2", "H+ Sport Employees.xlsx")
        
        # Load data with error handling
        try:
            customers = pd.read_excel(customers_path, sheet_name="data")
            products = pd.read_excel(products_path)
            orders = pd.read_excel(orders_path)
            employees = pd.read_excel(employees_path, sheet_name="Employees-Table")
        except FileNotFoundError as e:
            logging.error(f"Data file not found: {e}")
            print(f"Error: Data file not found. Please ensure all required Excel files are in the {data_dir} directory.")
            return
        
        # Incremental loading for customers table
        last_run = get_last_run_time()
        if 'last_updated' in customers.columns and last_run:
            customers = customers[customers['last_updated'] > last_run]
            logging.info(f"Incremental load: {len(customers)} new customer records since {last_run}")
        else:
            logging.info(f"Full load: {len(customers)} customer records")

        # Clean Employees data (configurable columns to remove)
        columns_to_remove = os.getenv('EMPLOYEE_COLUMNS_TO_REMOVE', 'Job Rating,New Salary,Tax Rate').split(',')
        employees_clean = employees.drop(columns=[col for col in columns_to_remove if col in employees.columns])

        # Update products price (configurable conversion rate)
        conversion_rate = float(os.getenv('PRICE_CONVERSION_RATE', '0.92'))
        products["Price"] = products["Price"] / conversion_rate

        # Database connection
        engine = get_database_connection()

        # Data validation for all tables
        for name, df in zip(['customers', 'employees', 'orders', 'products'],
                          [customers, employees_clean, orders, products]):
            if df.isnull().any().any():
                logging.warning(f"Missing values found in {name} data.")
                print(f"Warning: Missing values found in {name} data.")
            if df.duplicated().any():
                logging.warning(f"Duplicate rows found in {name} data.")
                print(f"Warning: Duplicate rows found in {name} data.")

        # Load to SQL Server
        customers.to_sql("customers", engine, if_exists='replace', index=False)
        employees_clean.to_sql("employees", engine, if_exists='replace', index=False)
        orders.to_sql("orders", engine, if_exists='replace', index=False)
        products.to_sql("products", engine, if_exists='replace', index=False)
        
        logging.info("ETL pipeline updated successfully.")
        print("ETL pipeline updated successfully.")
        
        log_audit("success", {
            'customers': len(customers),
            'employees': len(employees_clean),
            'orders': len(orders),
            'products': len(products)
        })
        
        # Copy source files with datetime extension
        archive_dir = os.getenv('ARCHIVE_DIRECTORY', './archive')
        os.makedirs(archive_dir, exist_ok=True)
        current_datetime = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        try:
            for src in [customers_path, products_path, orders_path, employees_path]:
                if os.path.exists(src):
                    base_name = os.path.splitext(os.path.basename(src))[0]
                    file_extension = os.path.splitext(os.path.basename(src))[1]
                    new_filename = f"{base_name}_{current_datetime}{file_extension}"
                    dst = os.path.join(archive_dir, new_filename)
                    shutil.copy2(src, dst)
                    logging.info(f"Copied {src} to {dst}")
                else:
                    logging.warning(f"Source file not found for copying: {src}")
            logging.info("Source files copying completed.")
        except Exception as copy_err:
            logging.error(f"Copying failed: {copy_err}")
        
        # Send success notification email
        try:
            success_msg = (
                f"ETL pipeline completed successfully on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
                f"Records processed:\n"
                f"Customers: {len(customers)}\n"
                f"Employees: {len(employees_clean)}\n"
                f"Orders: {len(orders)}\n"
                f"Products: {len(products)}\n"
                f"Source files copied to: {archive_dir} with datetime extension: {current_datetime}"
            )
            send_notification_email(success_msg, "ETL Pipeline Success")
            logging.info("Success notification email sent successfully.")
        except Exception as notify_err:
            logging.error(f"Failed to send success notification email: {notify_err}")
            print(f"Email notification failed: {notify_err}")
            
    except Exception as e:
        error_msg = f"ETL pipeline failed: {e}\n{traceback.format_exc()}"
        logging.error(error_msg)
        print(f"ETL pipeline failed: {e}")
        log_audit("failure", 0)
        send_notification_email(error_msg, "ETL Pipeline Failure")

if __name__ == "__main__":
    update_pipeline() 