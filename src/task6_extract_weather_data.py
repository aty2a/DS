import csv
import re
from typing import List, Dict


def clean_text(line: str) -> str:
    """
    Clean the text line by removing non-ASCII characters and fixing known issues.

    Args:
        line (str): The line of text to clean.

    Returns:
        str: The cleaned line of text.
    """
    # Replace non-breaking spaces and other non-ASCII characters
    line = line.replace("\u00a0", " ")
    # Drop remaining non-ASCII characters (e.g. the degree sign or encoding junk like 'Â')
    line = line.encode("ascii", errors="ignore").decode("ascii")
    return line.strip()


def extract_weather_data(text_file: str) -> List[Dict[str, any]]:
    """
    Extract weather data from a text file using regular expressions.

    Args:
        text_file (str): Path to the text file.

    Returns:
        list of dict: A list of dictionaries with extracted weather data.

    Raises:
        FileNotFoundError: If the text file does not exist.
    """
    number = r"(-?\d+(?:\.\d+)?)"
    pattern = re.compile(
        r"Date:\s*(\d{4}-\d{2}-\d{2}),\s*"
        rf"Max Temp:\s*{number}\s*C,\s*"
        rf"Min Temp:\s*{number}\s*C,\s*"
        rf"Humidity:\s*{number}\s*%,\s*"
        rf"Precipitation:\s*{number}\s*mm"
    )

    results = []
    with open(text_file, "r", encoding="utf-8", errors="replace") as f:
        for raw_line in f:
            line = clean_text(raw_line)
            if not line:
                continue
            match = pattern.search(line)
            if not match:
                continue
            date, max_t, min_t, humidity, precip = match.groups()
            humidity_value = float(humidity)
            results.append({
                "date": date,
                "max_temperature": float(max_t),
                "min_temperature": float(min_t),
                "humidity": int(humidity_value) if humidity_value.is_integer() else humidity_value,
                "precipitation": float(precip),
            })
    return results


def save_to_csv(data: List[Dict[str, any]], filename: str = "extracted_weather_data.csv") -> None:
    """
    Save extracted weather data to a CSV file.

    Args:
        data (list of dict): Extracted weather data.
        filename (str): Name of the CSV file.

    Raises:
        IOError: If there is an error writing to the file.
    """
    headers = ["Date", "Max Temperature", "Min Temperature", "Humidity", "Precipitation"]
    try:
        with open(filename, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(headers)
            for row in data:
                writer.writerow([row["date"], row["max_temperature"], row["min_temperature"],
                                 row["humidity"], row["precipitation"]])
    except OSError as e:
        raise IOError(f"Error writing to file '{filename}': {e}")


if __name__ == "__main__":
    try:
        # Extract data from the text file
        import os
        # Get the directory where this script is located
        script_dir = os.path.dirname(os.path.abspath(__file__))
        txt_path = os.path.join(script_dir, "weather_report.txt")
        weather_data = extract_weather_data(txt_path)

        # Save the extracted data to a CSV file
        save_to_csv(weather_data)
        print("Data has been successfully extracted and saved to extracted_weather_data.csv.")
    except Exception as e:
        print(f"An error occurred: {e}")
