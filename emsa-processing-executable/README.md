# My EMSA Py App

## Overview
After getting tired of the excruciatingly slow and feature constrained program supplied by JEOL to process SEM/EDS data, I created a script to make my life a bit easier and this is the end result. This is a python app designed to parse a stack of EMSA files with EDS data that have been collected from a sample, meaning you collect a bunch of point scans or regions, export them as emsa:s and run this to get an excel file with a table, the average compositions and standard deviations as calculated from the measured points. 

## Features
- Parse EMSA files to extract quantification data.
- Summarize and normalize quantification data.
- Save the summarized data to an Excel file.
- User-friendly GUI for file selection and output specification.

## Prerequisites
- Python 3.x
- Required libraries listed in `requirements.txt`.

## Installation
1. Clone the repository:
   ```
   git clone <repository-url>
   ```
2. Navigate to the project directory:
   ```
   cd emsa-processing-executable
   ```
3. Install the required dependencies:
   ```
   pip install -r requirements.txt
   ```

## Usage
1. Run the application:
   ```
   python src/main.py
   ```
2. A dialog box will prompt you to select the directory containing EMSA files.
3. Specify the desired output file name in the dialog box.
4. The application will process the EMSA files and save the summarized data to the specified output file.

## Building Executable
To create a standalone executable, use PyInstaller:
```
pyinstaller pyinstaller.spec
```

## License
This project is licensed under the MIT License. See the LICENSE file for details.