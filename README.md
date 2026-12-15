# Smart Expense Tracker and Monthly Report

# Surya Laharisha - 23211A05V1

## Project Overview

The **Smart Expense Tracker and Monthly Report** is a Python-based application designed to help students and young professionals manage their personal finances by recording income and expenses, organizing transactions into categories and generating monthly financial summaries.

The application allows users to add, view, edit and delete transactions. It stores transaction records in an SQLite database and supports CSV import and export for convenient data management.

Using Pandas and Matplotlib, the application analyzes monthly income, expenses, remaining balance and category-wise spending. It also generates visual reports to help users understand their spending patterns.

The project demonstrates practical applications of Python programming, Object-Oriented Programming, CSV handling, SQLite database management, data analysis and visualization.

## Project Objectives

- Develop a menu-driven personal expense tracking application.
- Record income and expense transactions.
- Organize transactions into different categories.
- Provide options to add, view, edit and delete transactions.
- Validate transaction dates, types and amounts.
- Store transaction records persistently using SQLite.
- Support CSV import and export.
- Calculate monthly income and expenses.
- Calculate the remaining balance.
- Generate category-wise spending summaries.
- Visualize spending categories and monthly spending trends.
- Handle invalid input and application errors.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python 3 | Core programming language |
| Functions | Application logic and reusable operations |
| Object-Oriented Programming | Transaction management |
| Lists and Dictionaries | Transaction data handling |
| CSV | Transaction import and export |
| SQLite | Persistent transaction storage |
| Datetime | Date validation and monthly filtering |
| Pandas | Financial data analysis and summaries |
| Matplotlib | Financial data visualization |
| Unittest | Automated testing |
| Exception Handling | Error management |

## Project Features

### Transaction Management
- Add new income and expense transactions.
- View existing transaction records.
- Edit transaction details.
- Delete existing transactions.
- Maintain transaction information such as date, type, category, amount and description.

### Input Validation
- Validate transaction dates.
- Validate transaction types.
- Ensure transaction amounts are positive.
- Handle invalid and missing inputs.
- Identify unknown categories.
- Handle attempts to edit non-existent transactions.

### Database Management
- Uses SQLite for persistent transaction storage.
- Saves transaction records in a structured database.
- Retrieves stored transactions when the application runs.
- Maintains transaction information between application sessions.

### CSV Import and Export
- Imports transaction records from CSV files.
- Exports transaction records to CSV files.
- Supports external storage and reuse of transaction data.
- Handles invalid or inconsistent CSV records.

### Monthly Financial Analysis
- Calculates total monthly income.
- Calculates total monthly expenses.
- Determines the remaining monthly balance.
- Generates category-wise spending summaries.
- Helps identify major spending categories.

### Data Visualization
- Creates charts showing category-wise expenses.
- Displays monthly spending trends.
- Presents financial information in an understandable visual format.

### Error Handling
- Handles invalid dates.
- Prevents zero or negative transaction amounts.
- Handles empty transaction records.
- Handles unknown categories.
- Handles editing or deleting non-existent transactions.
- Uses exception handling to prevent unexpected application failures.

### Unit Testing
- Tests transaction calculation functions.
- Tests input validation.
- Tests transaction management operations.
- Tests invalid and unexpected input scenarios.

## Project Structure

```text
expense_tracker/
│
├── data/
│   └── Transaction data and database files
│
├── output/
│   └── Generated reports and charts
│
├── scripts/
│   └── Supporting Python scripts
│
├── src/
│   └── Application source modules
│
├── tests/
│   └── Unit test files
│
├── .gitignore
├── main.py
├── README.md
└── requirements.txt
```

## Installation and Setup

### Prerequisites

- Python 3.10 or above
- Visual Studio Code
- Git (for version control)

### Step 1: Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### Step 2: Navigate to the Project Directory

```bash
cd expense_tracker
```

### Step 3: Create a Virtual Environment

```bash
python -m venv venv
```

### Step 4: Activate the Virtual Environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

## How to Run the Project

Open the terminal in the project root directory and execute:

```bash
python main.py
```

The application displays its menu-driven interface, allowing users to manage transactions, view financial records and generate monthly reports.

## Input and Output

### Input Information

The application works with transaction information such as:

| Field | Description |
|---|---|
| Date | Date of the transaction |
| Type | Income or Expense |
| Category | Transaction category |
| Amount | Transaction amount |
| Description | Additional transaction details |

Transactions can be entered through the application or imported using CSV files.

## Test Cases

The following scenarios are important for verifying the application:

| Test Case | Expected Behaviour |
|---|---|
| Zero transaction amount | Reject invalid amount |
| Negative transaction amount | Reject invalid amount |
| Invalid transaction date | Display validation error |
| Unknown category | Handle invalid category |
| Empty month | Display an appropriate empty summary |
| Editing a non-existent transaction | Handle the missing record |

Automated unit tests are used to verify the application's calculation and validation functionality.

## Conclusion

The **Smart Expense Tracker and Monthly Report** provides a simple and structured approach to personal financial management.

By combining Python, Object-Oriented Programming, CSV, SQLite, Pandas and Matplotlib, the application makes it easier to record transactions, analyze monthly spending and understand personal financial patterns.

This project demonstrates practical skills in Python development, database management, data processing, financial analysis, visualization, input validation and software testing.

