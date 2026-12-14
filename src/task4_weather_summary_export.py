import csv
from typing import Dict, List, Union, TextIO

try:
    from .utils import load_json
except ImportError:
    from utils import load_json

# Thresholds used to classify days
HOT_THRESHOLD = 30      # °C
WINDY_THRESHOLD = 15    # km/h


def summarize_weather_data(data: List[Dict[str, any]]) -> Dict[str, float]:
    """
    Summarize the weather data across all days.

    Args:
        data (list of dict): The daily weather data.

    Returns:
        dict: A summary of the key metrics across all days.
    """
    if not data:
        return {
            "average_max_temp": 0.0,
            "average_min_temp": 0.0,
            "total_precipitation": 0.0,
            "average_wind_speed": 0.0,
            "average_humidity": 0.0,
            "hot_days": 0,
            "windy_days": 0,
            "rainy_days": 0,
        }

    n = len(data)
    return {
        "average_max_temp": sum(d["max_temperature"] for d in data) / n,
        "average_min_temp": sum(d["min_temperature"] for d in data) / n,
        "total_precipitation": sum(d["precipitation"] for d in data),
        "average_wind_speed": sum(d["wind_speed"] for d in data) / n,
        "average_humidity": sum(d["humidity"] for d in data) / n,
        "hot_days": sum(1 for d in data if d["max_temperature"] > HOT_THRESHOLD),
        "windy_days": sum(1 for d in data if d["wind_speed"] > WINDY_THRESHOLD),
        "rainy_days": sum(1 for d in data if d["precipitation"] > 0),
    }


def export_to_csv(data: List[Dict[str, any]], file: Union[str, TextIO]) -> None:
    """
    Export the summarized weather data to a CSV file or file-like object.

    Args:
        data (list of dict): The daily weather data to export.
        file (str or file-like object): The name of the CSV file to save the data in, or a file-like object.
    """
    headers = ["Date", "Max Temperature", "Min Temperature", "Precipitation", "Wind Speed", "Humidity",
               "Weather Description", "Is Hot Day", "Is Windy Day", "Is Rainy Day"]

    def write_data(writer: csv.DictWriter) -> None:
        """Helper function to write rows to the CSV.
        
        Args:
            writer (csv.DictWriter): The CSV writer object.
        """
        for day in data:
            writer.writerow({
                "Date": day["date"],
                "Max Temperature": day["max_temperature"],
                "Min Temperature": day["min_temperature"],
                "Precipitation": day["precipitation"],
                "Wind Speed": day["wind_speed"],
                "Humidity": day["humidity"],
                "Weather Description": day["weather_description"],
                "Is Hot Day": day["max_temperature"] > HOT_THRESHOLD,
                "Is Windy Day": day["wind_speed"] > WINDY_THRESHOLD,
                "Is Rainy Day": day["precipitation"] > 0,
            })

    if isinstance(file, str):
        with open(file, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=headers)
            writer.writeheader()
            write_data(writer)
    else:
        # File-like object (e.g. StringIO): write to it but do not close it.
        writer = csv.DictWriter(file, fieldnames=headers)
        writer.writeheader()
        write_data(writer)


if __name__ == "__main__":
    try:
        # Load the JSON data
        import os
        # Get the directory where this script is located
        script_dir = os.path.dirname(os.path.abspath(__file__))
        json_path = os.path.join(script_dir, "tokyo_weather_complex.json")
        weather_data = load_json(json_path)

        # Summarize the weather data
        summary = summarize_weather_data(weather_data['daily'])

        # Print the summary for verification
        print("Weather Data Summary:")
        for key, value in summary.items():
            print(f"{key}: {value}")

        # Export the summarized data to a CSV file
        export_to_csv(weather_data['daily'], "tokyo_weather_summary.csv")

        print("Data successfully exported to tokyo_weather_summary.csv")
    except Exception as e:
        print(f"An error occurred: {e}")
