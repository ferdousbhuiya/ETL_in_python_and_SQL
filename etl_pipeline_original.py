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
from email.message import EmailMessage
from dotenv import load_dotenv
import os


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

load_dotenv()
EMAIL_USER = os.getenv('EMAIL_USER')
EMAIL_PASS = os.getenv('EMAIL_PASS')


def send_error_email(error_msg):
    load_dotenv()
    email_user = os.getenv('EMAIL_USER')
    email_pass = os.getenv('EMAIL_PASS')
    smtp_server = os.getenv('SMTP_SERVER')
    smtp_port = int(os.getenv('SMTP_PORT', 587))
    email_to = os.getenv('EMAIL_TO')
    msg = EmailMessage()
    msg.set_content(error_msg)
    msg['Subject'] = 'ETL Pipeline Failure'
    msg['From'] = email_user
    msg['To'] = email_to
    try:
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(email_user, email_pass)
            server.send_message(msg)
        logging.info("Error notification email sent.")
    except Exception as e:
        logging.error(f"Failed to send error email: {e}")

def log_audit(status, records_processed):
    audit_file = "etl_audit.log"
    with open(audit_file, "a") as f:
        f.write(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')},{AUTHOR},{status},{records_processed}\n")

def get_last_run_time():
    # Placeholder for getting the last run time, implement as needed
    return None

def update_pipeline():
    try:
        logging.info(f"ETL pipeline started by {AUTHOR}. Version: {VERSION}. Description: {DESCRIPTION}")
        # Load data
        customers_path = r"G:\Online_Courses\Linkedin\ETL_in_python_and_SQL\Chapter_3\H+ Sport Customers.xlsx"
        products = pd.read_excel(r"G:\Online_Courses\Linkedin\ETL_in_python_and_SQL\Chapter_4\H+ Sport products.xlsx")
        orders = pd.read_excel(r"G:\Online_Courses\Linkedin\ETL_in_python_and_SQL\Chapter_4\H+ Sport orders.xlsx")
        Employee = pd.read_excel(r"G:\Online_Courses\Linkedin\ETL_in_python_and_SQL\Chapter_2\H+ Sport Employees.xlsx", sheet_name="Employees-Table")

        customers = pd.read_excel(customers_path, sheet_name="data")
        # Incremental loading for customers table
        last_run = get_last_run_time()
        if 'last_updated' in customers.columns and last_run:
            customers = customers[customers['last_updated'] > last_run]
            logging.info(f"Incremental load: {len(customers)} new customer records since {last_run}")
        else:
            logging.info(f"Full load: {len(customers)} customer records")

        # Clean Employees data
        columns_to_remove = ['Job Rating', 'New Salary','Tax Rate', '2.91%']
        Employees = Employee.drop(columns=columns_to_remove)

        # Update products price
        products["Price"] = products["Price"] / 0.92

        # SQL Server connection
        server = 'Silme'  # or your server name
        database = 'Linkedin_Empl'
        username = 'Silme\\Silme Binte'
        password = ''  # Leave blank for Windows authentication
        connection_string = f"mssql+pyodbc://{username}:{password}@{server}/{database}?driver=ODBC+Driver+17+for+SQL+Server&trusted_connection=yes"
        engine = create_engine(connection_string)


        # Data validation for all tables
        for name, df in zip([
            'customers', 'employees', 'orders', 'products'],
            [customers, Employees, orders, products]):
            if df.isnull().any().any():
                logging.warning(f"Missing values found in {name} data.")
                print(f"Warning: Missing values found in {name} data.")
            if df.duplicated().any():
                logging.warning(f"Duplicate rows found in {name} data.")
                print(f"Warning: Duplicate rows found in {name} data.")

        # Load to SQL Server
        customers.to_sql("customers", engine, if_exists='replace', index=False)
        Employees.to_sql("employees", engine, if_exists='replace', index=False)
        orders.to_sql("orders", engine, if_exists='replace', index=False)
        products.to_sql("products", engine, if_exists='replace', index=False)
        logging.info("ETL pipeline updated successfully.")
        print("ETL pipeline updated successfully.")
        log_audit("success", {
            'customers': len(customers),
            'employees': len(Employees),
            'orders': len(orders),
            'products': len(products)
        })
        
        # Copy source files with datetime extension after successful load
        archive_dir = r"G:\Online_Courses\Linkedin\ETL_in_python_and_SQL\archive"
        os.makedirs(archive_dir, exist_ok=True)
        current_datetime = datetime.now().strftime('%Y%m%d_%H%M%S')
        try:
            for src in [
                customers_path,
                r"G:\Online_Courses\Linkedin\ETL_in_python_and_SQL\Chapter_4\H+ Sport products.xlsx",
                r"G:\Online_Courses\Linkedin\ETL_in_python_and_SQL\Chapter_4\H+ Sport orders.xlsx",
                r"G:\Online_Courses\Linkedin\ETL_in_python_and_SQL\Chapter_2\H+ Sport Employees.xlsx"
            ]:
                if os.path.exists(src):
                    # Get file name and extension
                    base_name = os.path.splitext(os.path.basename(src))[0]
                    file_extension = os.path.splitext(os.path.basename(src))[1]
                    # Create new filename with datetime extension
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
                f"Employees: {len(Employees)}\n"
                f"Orders: {len(orders)}\n"
                f"Products: {len(products)}\n"
                f"Source files copied to: {archive_dir} with datetime extension: {current_datetime}"
            )
            send_error_email(success_msg)
            logging.info("Success notification email sent successfully.")
        except Exception as notify_err:
            logging.error(f"Failed to send success notification email: {notify_err}")
            print(f"Email notification failed: {notify_err}")
    except Exception as e:
        error_msg = f"ETL pipeline failed: {e}\n{traceback.format_exc()}"
        logging.error(error_msg)
        print(f"ETL pipeline failed: {e}")
        log_audit("failure", 0)
        send_error_email(error_msg)
        send_error_email(f"ETL pipeline failed: {e}\n{traceback.format_exc()}")


if __name__ == "__main__":
    update_pipeline()
