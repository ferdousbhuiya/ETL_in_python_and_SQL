# Data Directory

This directory contains the source Excel files for the ETL pipeline.

## Required Files

Place the following Excel files in this directory:

1. **customers.xlsx**
   - Sheet name: "data"
   - Contains customer information

2. **products.xlsx**
   - Contains product information
   - Must have a "Price" column

3. **orders.xlsx**
   - Contains order information

4. **employees.xlsx**
   - Sheet name: "Employees-Table"
   - Contains employee information

## File Structure Example

```
data/
├── customers.xlsx
├── products.xlsx
├── orders.xlsx
└── employees.xlsx
```

## Notes

- This directory is not tracked by git (see .gitignore)
- Files are automatically archived after processing
- Original files remain unchanged during ETL process
- Ensure all files exist before running the pipeline 