import schedule
import time
import subprocess

# Replace with the path to your ETL script
ETL_SCRIPT = r"G:\Online_Courses\Linkedin\ETL_in_python_and_SQL\etl_pipeline.py"

def run_etl():
    print("Running ETL pipeline...")
    subprocess.run(["python", ETL_SCRIPT])
    print("ETL pipeline finished.")

# Schedule to run every day at 7:32 PM
schedule.every().day.at("19:32").do(run_etl)

print("Scheduler started. Running ETL pipeline immediately for testing...")
run_etl()
print("Waiting for next scheduled run...")
while True:
    schedule.run_pending()
    time.sleep(60)
