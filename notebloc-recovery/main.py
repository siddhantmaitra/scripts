# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///

import csv
import os
import re
import shutil
import sqlite3
from datetime import datetime
from pathlib import Path

# CHANGE THESE BEFORE RUNNING
DB_PATH = Path("data/project.db")
IMAGE_FOLDER = Path("data/images")
OUTPUT_FOLDER = Path("output/extracted")
MAPPING_CSV = Path("output/mapping.csv")
DB_PATH = Path("input/app.db")


SQL_QUERY = """
SELECT 
    d.c_document_title AS Document_Name,
    datetime(d.i_date_create / 1000.0, 'unixepoch', '+05:30') AS Date_Created,
    datetime(d.i_date_modify / 1000.0, 'unixepoch', '+05:30') AS Date_Modified,
    p.i_page_index AS Page_Number,
    p.c_storage_path AS Folder_Name,
    p.c_original_file_name AS File_Name
FROM 
    main.document d
JOIN 
    main.page p ON d.i_document_id = p.i_document_id
ORDER BY 
    d.i_date_create DESC, 
    d.c_document_title ASC, 
    p.i_page_index ASC;
"""


if not DB_PATH.parent.exists():
    raise FileNotFoundError(
        f"Error: The directory for the database does not exist: {DB_PATH.parent}"
    )

if not IMAGE_FOLDER.exists():
    raise FileNotFoundError(f"Error: The input folder does not exist: {IMAGE_FOLDER}")


def main() -> None:
    print("Hello from main.py!")

    generate_csv()
    organize_documents()

    if not MAPPING_CSV.exists():
        raise FileNotFoundError("Error: output csv not present")


def generate_csv():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(SQL_QUERY)

    headers = [description[0] for description in cursor.description]

    with open(MAPPING_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(cursor)

    cursor.close()
    conn.close()
    print("Data exported successfully to output_results.csv!")


def sanitize_folder_name(name):
    return re.sub(r'[\\/*?:"<>|]', "", name).strip()


def organize_documents():
    OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

    success_count = 0
    missing_count = 0

    # Dictionary to keep track of the timestamps we need to apply to the folders
    folder_timestamps = {}

    with open(MAPPING_CSV, mode="r", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            doc_name = row["Document_Name"]
            page_num = row["Page_Number"]
            folder_name = row["Folder_Name"]
            date_created_str = row["Date_Created"]

            safe_doc_name = sanitize_folder_name(doc_name)
            doc_output_path = OUTPUT_FOLDER / safe_doc_name
            doc_output_path.mkdir(parents=True, exist_ok=True)

            # Parse the date from the CSV and convert it to a Unix timestamp
            dt_obj = datetime.strptime(date_created_str, "%Y-%m-%d %H:%M:%S")
            timestamp = dt_obj.timestamp()
            folder_timestamps[doc_output_path] = timestamp

            source_file = IMAGE_FOLDER / folder_name / "result.jpg"
            formatted_page = f"{int(page_num):03}.jpg"
            destination_file = doc_output_path / formatted_page

            if source_file.exists():
                shutil.copy2(source_file, destination_file)
                success_count += 1
                print(f"Copied: {safe_doc_name} -> {formatted_page}")
            else:
                missing_count += 1
                print(f"WARNING: Source file missing -> {source_file}")

    # Do this at end as: adding files to a folder changes its modification date.
    # Sort the folders using modified time as ctime is unmodified
    for folder_path, ts in folder_timestamps.items():
        os.utime(folder_path, (ts, ts))

    print("-" * 30)
    print("EXTRACTION COMPLETE")
    print(f"Successfully copied: {success_count} files")
    print(f"Missing files: {missing_count} files")


if __name__ == "__main__":
    main()
