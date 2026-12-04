import json
import os
import requests

REMINDERS_FILE = "reminders.json"


def check_weather(city: str) -> None:
    city = city.strip()
    if not city:
        print("Please enter a city name (for example: Bhavnagar or Ahmedabad).")
        return

    try:
        geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1"
        geo_data = requests.get(geo_url, timeout=10).json()
        results = geo_data.get("results")

        if not results:
            print(f"No weather data found for '{city}'.")
            return

        lat = results[0]["latitude"]
        lon = results[0]["longitude"]
        place = results[0]["name"]

        weather_url = (
            f"https://api.open-meteo.com/v1/forecast"
            f"?latitude={lat}&longitude={lon}&current_weather=true"
        )
        w_data = requests.get(weather_url, timeout=10).json()
        current = w_data.get("current_weather", {})
        temp = current.get("temperature")
        wind = current.get("windspeed")

        print(f"\n--- Weather in {place} ---")
        print(f"Temperature : {temp} C")
        print(f"Wind Speed  : {wind} km/h")
    except Exception as exc:
        print(f"Unable to fetch weather data: {exc}")


def search_wikipedia(topic: str) -> None:
    topic = topic.strip()
    if not topic:
        print("Please enter a topic name (for example: Python or India).")
        return

    try:
        safe_topic = topic.replace(" ", "_")
        url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{safe_topic}"
        headers = {"User-Agent": "VirtualAssistant/1.0"}
        res = requests.get(url, headers=headers, timeout=10)

        if res.status_code != 200:
            print(f"No Wikipedia summary found for '{topic}'.")
            return

        data = res.json()
        title = data.get("title", topic)
        extract = data.get("extract", "Summary not available.")

        print(f"\n--- {title} ---")
        print(extract)
    except Exception as exc:
        print(f"Unable to fetch Wikipedia summary: {exc}")


def load_reminders() -> list:
    if not os.path.exists(REMINDERS_FILE):
        return []
    try:
        with open(REMINDERS_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
            return data if isinstance(data, list) else []
    except Exception:
        return []


def save_reminders(reminders: list) -> None:
    with open(REMINDERS_FILE, "w", encoding="utf-8") as file:
        json.dump(reminders, file, indent=2)


def add_reminder() -> None:
    time_str = input("Enter reminder time (e.g., 15:30): ").strip()
    note = input("Enter reminder note: ").strip()

    if not time_str or not note:
        print("Both time and note are required.")
        return

    reminders = load_reminders()
    reminders.append({"time": time_str, "note": note})
    save_reminders(reminders)
    print(f"Reminder saved -> [{time_str}] {note}")


def view_reminders() -> None:
    reminders = load_reminders()
    if not reminders:
        print("No saved reminders found.")
        return

    print("\n--- Saved Reminders ---")
    for index, item in enumerate(reminders, start=1):
        print(f"{index}. [{item.get('time')}] {item.get('note')}")


def search_file(keyword: str) -> None:
    keyword = keyword.strip().lower()
    if not keyword:
        print("Please enter a file name or keyword (e.g., assistant or reminders).")
        return

    matches = []
    for root, _, files in os.walk("."):
        for filename in files:
            if keyword in filename.lower():
                full_path = os.path.abspath(os.path.join(root, filename))
                matches.append(full_path)

    if not matches:
        print(f"No files matched '{keyword}'.")
    else:
        print(f"\n--- Found {len(matches)} file(s) ---")
        for path in matches[:20]:
            print(f"- {path}")


def main() -> None:
    print("Virtual Assistant Ready!")
    while True:
        print("\n1. Check Weather")
        print("2. Search Wikipedia")
        print("3. Add Reminder")
        print("4. View Reminders")
        print("5. Search File")
        print("6. Exit")
        choice = input("Enter your choice (1 to 6): ").strip()

        if choice == "1":
            city = input("Enter city name: ")
            check_weather(city)
        elif choice == "2":
            topic = input("Enter Wikipedia topic: ")
            search_wikipedia(topic)
        elif choice == "3":
            add_reminder()
        elif choice == "4":
            view_reminders()
        elif choice == "5":
            keyword = input("Enter file name or keyword to search: ")
            search_file(keyword)
        elif choice == "6":
            print("Goodbye!")
            break
        else:
            print("Please enter a valid number between 1 and 6.")


if __name__ == "__main__":
    main()