# ---------------------------------------------------------------
# Lost & Found Management System
# Course : Computational Thinking and Programming (2026CSAE100)
# Team   : Mehul Nagar (S26CSEU2164), Meghansh Nagar (S26CSEU2172)
#
# What the program does:
#   1. Add lost / found items (with input checking)
#   2. Save and load all records from items.csv
#   3. Search by item name, location, date or category
#   4. Match a lost item with found items using a score (0-100)
#   5. Show a summary report and mark items as returned
# ---------------------------------------------------------------

import csv
from datetime import datetime

FILE_NAME = "items.csv"
FIELDS = ["id", "type", "name", "category", "location", "date", "contact", "status"]
CATEGORIES = ["ID Card", "Bottle", "Charger", "Book", "Bag",
              "Electronics", "Clothing", "Keys", "Other"]
STOP_WORDS = {"a", "an", "the", "of", "and", "my", "with", "in", "on"}
MIN_SCORE = 60          # a pair needs at least this score to be a "possible match"


# ================= MODULE 2: FILE STORAGE =================

def load_data():
    """Read all records from items.csv and return them as a list of dictionaries."""
    items = []
    try:
        with open(FILE_NAME, "r", newline="") as file:
            reader = csv.DictReader(file)
            for row in reader:
                row["id"] = int(row["id"])      # csv gives text, so convert id to number
                items.append(row)
    except FileNotFoundError:
        print("items.csv not found. A new file will be created when you save.")
    except (ValueError, KeyError):
        print("Warning: items.csv has a wrong format. Starting with no records.")
        items = []
    return items


def save_data(items):
    """Write all records to items.csv (replaces the old file content)."""
    with open(FILE_NAME, "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        for item in items:
            writer.writerow(item)


# ================= INPUT HELPERS (with validation) =================

def get_text(prompt):
    """Keep asking until the user types something (not empty)."""
    while True:
        text = input(prompt).strip()
        if text == "":
            print("  This field cannot be empty. Please try again.")
        else:
            return text


def is_valid_date(text):
    """Return True if text is a real date in YYYY-MM-DD format."""
    try:
        datetime.strptime(text, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def get_date(prompt):
    """Keep asking until a valid date (not in the future) is entered."""
    while True:
        text = input(prompt).strip()
        if not is_valid_date(text):
            print("  Invalid date. Use YYYY-MM-DD, for example 2026-11-25.")
        else:
            entered = datetime.strptime(text, "%Y-%m-%d")
            if entered > datetime.today():
                print("  The date cannot be in the future.")
            else:
                return entered.strftime("%Y-%m-%d")   # always store in the same format


def choose_category():
    """Show the category list and return the category the user picks."""
    print("  Categories:")
    for number, name in enumerate(CATEGORIES, 1):
        print(f"    {number}. {name}")
    while True:
        choice = input("  Enter category number: ").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(CATEGORIES):
            return CATEGORIES[int(choice) - 1]
        print("  Invalid choice. Please enter a number from the list.")


def next_id(items):
    """Return the next free id (largest id + 1)."""
    biggest = 0
    for item in items:
        if item["id"] > biggest:
            biggest = item["id"]
    return biggest + 1


def find_item_by_id(items, item_id):
    """Return the item with this id, or None if there is no such item."""
    for item in items:
        if item["id"] == item_id:
            return item
    return None


# ================= DISPLAY HELPERS =================

def show_item(item):
    """Print one item in two lines."""
    print(f"  [{item['id']}] {item['type'].upper()} | {item['name']} | {item['category']}"
          f" | {item['location']} | {item['date']} | {item['status']}")
    print(f"       Contact: {item['contact']}")


def show_matches(matches):
    """Print the ranked list of (score, item) pairs."""
    rank = 1
    for score, item in matches:
        print(f"  {rank}. Score {score}/100")
        show_item(item)
        rank = rank + 1


# ================= MODULE 1: ADD ITEM =================

def add_item(items, item_type):
    """Ask for the details of a lost/found item, save it and show possible matches."""
    print(f"\n--- Add {item_type.upper()} item ---")
    item = {
        "id": next_id(items),
        "type": item_type,
        "name": get_text("  Item name (e.g. black water bottle): "),
        "category": choose_category(),
        "location": get_text(f"  Place where it was {item_type}: "),
        "date": get_date(f"  Date it was {item_type} (YYYY-MM-DD): "),
        "contact": get_text("  Your contact (name and phone): "),
        "status": "open",
    }
    items.append(item)
    save_data(items)
    print(f"\nSaved! The ID of this item is {item['id']}.")

    matches = find_matches(item, items)
    if len(matches) == 0:
        print("No matching items yet. Check again later.")
    else:
        print("\nPossible matches found:")
        show_matches(matches)


# ================= MODULE 3: SEARCH =================

def search_items(items):
    """Search by item name, location, date or category."""
    print("\n--- Search ---")
    print("  1. By item name")
    print("  2. By location")
    print("  3. By date")
    print("  4. By category")
    choice = input("Search by (1-4): ").strip()

    if choice == "1":
        field = "name"
        keyword = get_text("  Enter item name (or part of it): ")
    elif choice == "2":
        field = "location"
        keyword = get_text("  Enter location (or part of it): ")
    elif choice == "3":
        field = "date"
        keyword = get_date("  Enter date (YYYY-MM-DD): ")
    elif choice == "4":
        field = "category"
        keyword = choose_category()
    else:
        print("Invalid choice. Please enter a number from 1 to 4.")
        return

    keyword = keyword.lower()
    results = []
    for item in items:
        if keyword in item[field].lower():
            results.append(item)

    if len(results) == 0:
        print("\nNo items found.")
    else:
        print(f"\n{len(results)} item(s) found:")
        for item in results:
            show_item(item)


# ================= MODULE 4: SMART MATCHING =================

def get_words(text):
    """Break an item name into a set of lowercase words (ignoring small words)."""
    words = set(text.lower().split())
    return words - STOP_WORDS


def calculate_score(lost, found):
    """Compare one lost item with one found item. Score is from 0 to 100."""
    lost_date = datetime.strptime(lost["date"], "%Y-%m-%d")
    found_date = datetime.strptime(found["date"], "%Y-%m-%d")
    gap = (found_date - lost_date).days

    if gap < 0:
        return 0                       # conflict: an item cannot be found before it was lost

    score = 0
    if lost["category"].lower() == found["category"].lower():
        score = score + 30             # same category
    if get_words(lost["name"]) & get_words(found["name"]):
        score = score + 40             # at least one common word in the name
    if lost["location"].strip().lower() == found["location"].strip().lower():
        score = score + 20             # same location
    if gap <= 7:
        score = score + 10             # found within 7 days after it was lost
    return score


def get_score(pair):
    """Helper for sorting: the score is the first value of the (score, item) pair."""
    return pair[0]


def find_matches(item, items):
    """Return a list of (score, other_item) for open items of the opposite type,
    keeping only scores >= MIN_SCORE, best match first."""
    results = []
    for other in items:
        if other["status"] != "open" or other["type"] == item["type"]:
            continue
        if item["type"] == "lost":
            score = calculate_score(item, other)
        else:
            score = calculate_score(other, item)
        if score >= MIN_SCORE:
            results.append((score, other))
    results.sort(key=get_score, reverse=True)
    return results


def match_items(items):
    """Let the user pick a lost item (or all) and show its ranked matches."""
    print("\n--- Match lost items with found items ---")
    open_lost = []
    for item in items:
        if item["type"] == "lost" and item["status"] == "open":
            open_lost.append(item)

    if len(open_lost) == 0:
        print("There are no open lost items.")
        return

    print("Open lost items:")
    for item in open_lost:
        print(f"  [{item['id']}] {item['name']} ({item['location']}, {item['date']})")

    choice = input("Enter lost item ID (or 0 to check all): ").strip()
    if choice == "0":
        chosen = open_lost
    elif choice.isdigit() and find_item_by_id(open_lost, int(choice)) is not None:
        chosen = [find_item_by_id(open_lost, int(choice))]
    else:
        print("Invalid ID. Please choose an ID from the list above.")
        return

    for lost in chosen:
        print(f"\nLOST: [{lost['id']}] {lost['name']} - {lost['location']}, {lost['date']}")
        matches = find_matches(lost, items)
        if len(matches) == 0:
            print("  No match found yet.")
        else:
            show_matches(matches)


# ================= MODULE 5: REPORT AND STATUS =================

def show_report(items):
    """Show counts, a small bar chart by category and the most common category/location."""
    print("\n--- Summary Report ---")
    if len(items) == 0:
        print("There are no records yet.")
        return

    lost_open = found_open = returned = 0
    category_count = {}
    location_count = {}
    for item in items:
        if item["status"] == "returned":
            returned = returned + 1
        elif item["type"] == "lost":
            lost_open = lost_open + 1
        else:
            found_open = found_open + 1
        category_count[item["category"]] = category_count.get(item["category"], 0) + 1
        place = item["location"].strip().title()
        location_count[place] = location_count.get(place, 0) + 1

    # how many open lost items already have at least one possible match?
    with_match = 0
    for item in items:
        if item["type"] == "lost" and item["status"] == "open":
            if len(find_matches(item, items)) > 0:
                with_match = with_match + 1

    print(f"Total records        : {len(items)}")
    print(f"Open lost items      : {lost_open}")
    print(f"Open found items     : {found_open}")
    print(f"Returned items       : {returned}")
    print(f"Open lost items with a possible match: {with_match} of {lost_open}")

    print("\nItems by category:")
    for name in sorted(category_count):
        print(f"  {name:<12} {'#' * category_count[name]} ({category_count[name]})")

    top_category = max(category_count, key=category_count.get)
    top_place = max(location_count, key=location_count.get)
    print(f"\nMost common category : {top_category} ({category_count[top_category]} records)")
    print(f"Most common location : {top_place} ({location_count[top_place]} records)")


def mark_returned(items):
    """Mark an item (and, if given, its matching record) as returned."""
    print("\n--- Mark item as returned ---")
    text = input("Enter the ID of the item that was returned: ").strip()
    if not text.isdigit() or find_item_by_id(items, int(text)) is None:
        print("Invalid ID. No such item.")
        return

    item = find_item_by_id(items, int(text))
    if item["status"] == "returned":
        print("This item is already marked as returned.")
        return
    item["status"] = "returned"

    other_text = input("ID of the matching record (press Enter to skip): ").strip()
    if other_text != "":
        other = None
        if other_text.isdigit():
            other = find_item_by_id(items, int(other_text))
        if other is not None and other["status"] == "open" and other["type"] != item["type"]:
            other["status"] = "returned"
        else:
            print("That ID is not a valid open record of the other type. Skipped.")

    save_data(items)
    print("Status updated and saved.")


# ================= MAIN PROGRAM =================

def show_menu():
    print("\n" + "=" * 44)
    print("     LOST & FOUND MANAGEMENT SYSTEM")
    print("=" * 44)
    print("  1. Add a LOST item")
    print("  2. Add a FOUND item")
    print("  3. Search items")
    print("  4. Match lost items with found items")
    print("  5. Summary report")
    print("  6. Mark an item as returned")
    print("  7. Exit")


def main():
    items = load_data()
    print(f"Welcome! {len(items)} record(s) loaded from {FILE_NAME}.")

    while True:
        show_menu()
        choice = input("Enter your choice (1-7): ").strip()

        if choice == "1":
            add_item(items, "lost")
        elif choice == "2":
            add_item(items, "found")
        elif choice == "3":
            search_items(items)
        elif choice == "4":
            match_items(items)
        elif choice == "5":
            show_report(items)
        elif choice == "6":
            mark_returned(items)
        elif choice == "7":
            save_data(items)
            print("Data saved. Goodbye!")
            break
        else:
            print("Invalid choice. Please enter a number from 1 to 7.")


# This line makes sure main() runs only when we run this file directly
if __name__ == "__main__":
    main()
