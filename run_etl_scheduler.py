import schedule
import time
import subprocess
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configurable ETL script path
ETL_SCRIPT = os.getenv('ETL_SCRIPT_PATH', './etl_pipeline.py')

def run_etl():
    """Run the ETL pipeline"""
    print("Running ETL pipeline...")
    try:
        # Get the absolute path to the ETL script
        script_path = os.path.abspath(ETL_SCRIPT)
        print(f"Executing: {script_path}")
        
        # Run the ETL script with proper working directory
        result = subprocess.run(
            ["python", script_path], 
            capture_output=True, 
            text=True,
            cwd=os.path.dirname(os.path.abspath(__file__))  # Use current directory as working directory
        )
        
        if result.returncode == 0:
            print("ETL pipeline finished successfully.")
            if result.stdout:
                print(f"Output: {result.stdout}")
        else:
            print(f"ETL pipeline failed with error: {result.stderr}")
            if result.stdout:
                print(f"Output: {result.stdout}")
    except Exception as e:
        print(f"Error running ETL pipeline: {e}")
        import traceback
        traceback.print_exc()

def main():
    """Main scheduler function"""
    # Get schedule time from environment or use default
    schedule_time = os.getenv('ETL_SCHEDULE_TIME', '09:00')
    
    print(f"ETL Scheduler Configuration:")
    print(f"- ETL Script: {ETL_SCRIPT}")
    print(f"- Schedule Time: {schedule_time}")
    print(f"- Mode: {'Scheduled' if os.getenv('ENABLE_SCHEDULING', 'true').lower() == 'true' else 'Manual'}")
    
    # Schedule to run daily at specified time
    schedule.every().day.at(schedule_time).do(run_etl)
    
    # Run immediately if requested
    if os.getenv('RUN_IMMEDIATELY', 'false').lower() == 'true':
        print("Running ETL pipeline immediately...")
        run_etl()
    
    # Check if scheduling is enabled
    if os.getenv('ENABLE_SCHEDULING', 'true').lower() == 'true':
        print(f"Waiting for next scheduled run at {schedule_time}...")
        while True:
            schedule.run_pending()
            time.sleep(60)
    else:
        print("Scheduling disabled. Run manually using: python run_etl_scheduler.py")

if __name__ == "__main__":
    main() 