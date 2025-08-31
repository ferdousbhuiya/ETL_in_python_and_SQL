# ETL Pipeline with Python and SQL

A professional ETL (Extract, Transform, Load) pipeline built with Python and SQL Server, featuring automated scheduling, email notifications, and comprehensive logging.

## Features

- **Data Extraction**: Read data from Excel files
- **Data Transformation**: Clean and transform data with configurable rules
- **Data Loading**: Load processed data into SQL Server database
- **Automated Scheduling**: Run ETL jobs on a configurable schedule
- **Email Notifications**: Get notified of pipeline success/failure
- **Comprehensive Logging**: Detailed audit trails and error logging
- **File Archiving**: Automatic backup of source files with timestamps
- **Data Validation**: Check for missing values and duplicates

## Prerequisites

- Python 3.7+
- SQL Server (with ODBC Driver 17)
- Required Python packages (see `requirements.txt`)

## Installation

1. **Clone the repository**:
   ```bash
   git clone <your-repo-url>
   cd ETL_in_python_and_SQL
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**:
   ```bash
   cp env.example .env
   ```
   Edit `.env` file with your actual configuration values.

## Configuration

### Environment Variables

Copy `env.example` to `.env` and configure the following variables:

#### Database Configuration
- `DB_SERVER`: SQL Server hostname
- `DB_NAME`: Database name
- `DB_USERNAME`: Database username
- `DB_PASSWORD`: Database password (leave empty for Windows Authentication)

#### Email Configuration
- `EMAIL_USER`: Your email address
- `EMAIL_PASS`: App password (for Gmail, use App Password)
- `SMTP_SERVER`: SMTP server (default: smtp.gmail.com)
- `SMTP_PORT`: SMTP port (default: 587)
- `EMAIL_TO`: Recipient email address

#### File Paths
- `DATA_DIRECTORY`: Directory containing source Excel files
- `ARCHIVE_DIRECTORY`: Directory for archived files

#### ETL Configuration
- `EMPLOYEE_COLUMNS_TO_REMOVE`: Comma-separated list of columns to remove
- `PRICE_CONVERSION_RATE`: Price conversion factor

#### Scheduler Configuration
- `ETL_SCHEDULE_TIME`: Daily run time (format: HH:MM)
- `ENABLE_SCHEDULING`: Enable/disable automatic scheduling
- `RUN_IMMEDIATELY`: Run ETL immediately on startup

## Data Structure

Place your Excel files in the `data/` directory with the following structure:

```
data/
├── customers.xlsx (sheet: "data")
├── products.xlsx
├── orders.xlsx
└── employees.xlsx (sheet: "Employees-Table")
```

## Usage

### Manual Execution
```bash
python etl_pipeline.py
```

### Scheduled Execution
```bash
python run_etl_scheduler.py
```

### Configuration Examples

#### Gmail Setup
1. Enable 2-factor authentication
2. Generate App Password
3. Use App Password in `EMAIL_PASS`

#### Windows Authentication
```env
DB_USERNAME=DOMAIN\username
DB_PASSWORD=
```

#### SQL Authentication
```env
DB_USERNAME=sa
DB_PASSWORD=your_password
```

## Project Structure

```
ETL_in_python_and_SQL/
├── etl_pipeline.py         # Main ETL pipeline
├── run_etl_scheduler.py    # Scheduler
├── requirements.txt        # Python dependencies
├── env.example            # Environment variables template
├── README.md             # This file
├── .gitignore            # Git ignore rules
├── data/                 # Source data files (not in repo)
├── archive/              # Archived files (not in repo)
└── logs/                 # Log files (not in repo)
```

## Logging

The pipeline generates several log files:
- `etl_pipeline.log`: Main pipeline execution logs
- `etl_audit.log`: Audit trail with success/failure records

## Email Notifications

The pipeline sends email notifications for:
- Successful ETL completion with record counts
- Pipeline failures with error details

## File Archiving

Source files are automatically copied to the archive directory with timestamps:
- Format: `filename_YYYYMMDD_HHMMSS.xlsx`
- Original files remain unchanged
- Archive directory is configurable

## Data Validation

The pipeline performs the following validations:
- Missing value detection
- Duplicate record detection
- Data type validation
- File existence checks

## Error Handling

- Comprehensive error logging
- Graceful failure handling
- Email notifications for errors
- Audit trail maintenance

## Security Features

- Environment variable configuration
- No hardcoded credentials
- Secure file handling
- Input validation

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For issues and questions:
1. Check the logs for error details
2. Verify environment variable configuration
3. Ensure all dependencies are installed
4. Create an issue in the repository

## Changelog

### Version 1.0
- Initial release
- Basic ETL functionality
- Email notifications
- Automated scheduling
- File archiving
- Comprehensive logging 