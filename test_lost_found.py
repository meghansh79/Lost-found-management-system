# Test file for the Lost & Found Management System.
# Run with:  python test_lost_found.py
# It checks normal inputs, boundary cases and invalid inputs, then prints a table.

import os
import shutil
import subprocess
import sys
import tempfile

import lost_found as lf


def make(name, category, location, date, item_type="lost", item_id=0, status="open"):
    """Build a small item dictionary for testing."""
    return {"id": item_id, "type": item_type, "name": name, "category": category,
            "location": location, "date": date, "contact": "test", "status": status}


def run_program(inputs):
    """Run lost_found.py in a temporary folder with the given keyboard inputs."""
    folder = tempfile.mkdtemp()
    shutil.copy("lost_found.py", folder)
    shutil.copy("items.csv", folder)
    result = subprocess.run([sys.executable, "lost_found.py"], cwd=folder,
                            input=inputs, capture_output=True, text=True)
    return result.stdout, folder


results = []   # each entry: (test name, input, expected, actual, passed)


def record(name, given, expected, actual, passed):
    results.append((name, given, expected, actual, passed))


# ---- Normal cases ----
out, folder = run_program("1\nsteel water bottle\n2\nLibrary\n2026-11-18\nMehul 98XXXXXX20\n7\n")
ok = "The ID of this item is 21" in out and "Score 100/100" in out
record("Add a valid lost item", "steel water bottle, Bottle, Library, 2026-11-18",
       "Saved with ID 21 and best match shown with score 100",
       "Saved with ID 21, best match score 100" if ok else "Wrong output", ok)

out, _ = run_program("3\n1\nbottle\n7\n")
ok = "3 item(s) found" in out
record("Search by item name", "name keyword: bottle", "3 items listed",
       "3 item(s) found" if ok else "Wrong count", ok)

out, _ = run_program("4\n1\n7\n")
ok = "Score 100/100" in out and "black steel bottle" in out
record("Match lost item 1", "lost item ID 1", "black steel bottle listed first (score 100)",
       "black steel bottle listed first, score 100" if ok else "Wrong output", ok)

# restart check: add item, run again, records must still be there
out, folder = run_program("1\nblue pen\n9\nLibrary\n2026-11-20\nMehul 98XXXXXX20\n7\n")
out2 = subprocess.run([sys.executable, "lost_found.py"], cwd=folder, input="7\n",
                      capture_output=True, text=True).stdout
ok = "21 record(s) loaded" in out2
record("Data is saved in CSV", "add 1 item, close, open program again",
       "21 records loaded at start", "21 record(s) loaded" if ok else "Records lost", ok)

# ---- Boundary cases ----
lost = make("red flask", "Bottle", "Library", "2026-11-10")
found7 = make("steel container", "Bottle", "Library", "2026-11-17", "found")
found8 = make("steel container", "Bottle", "Library", "2026-11-18", "found")
ok = lf.calculate_score(lost, found7) == 60 and lf.calculate_score(lost, found8) == 50
record("Score at 7 and 8 days gap", "found 7 days vs 8 days after lost date",
       "score 60 (gets +10) and 50 (no +10)",
       f"score {lf.calculate_score(lost, found7)} and {lf.calculate_score(lost, found8)}", ok)

weak = make("black bag", "Bag", "Auditorium", "2026-11-12", "found")      # only 'black' + date
lost2 = make("black water bottle", "Bottle", "Library", "2026-11-10")
low = lf.calculate_score(lost2, weak)             # 40 + 10 = 50  (below MIN_SCORE 60)
exact = lf.calculate_score(lost, found7)          # 30 + 20 + 10 = 60 (equal to MIN_SCORE)
shown = lf.find_matches(lost, [lost, found7, weak])
ok = low == 50 and exact == 60 and len(shown) == 1
record("Minimum score for a match", "score 50 vs score 60 (minimum is 60)",
       "score 50 hidden, score 60 shown", f"score {low} hidden, score {exact} shown" if ok else "Wrong", ok)

# ---- Special case ----
early = make("steel water bottle", "Bottle", "Library", "2026-11-05", "found")
ok = lf.calculate_score(lost, early) == 0
record("Found before it was lost", "found date 2026-11-05, lost date 2026-11-10",
       "score 0 (conflict, not a match)", f"score {lf.calculate_score(lost, early)}", ok)

# ---- Invalid inputs ----
out, _ = run_program("1\nbag\n5\nAuditorium\n2026-13-45\n2026-11-20\nMehul 98XXXXXX20\n7\n")
ok = "Invalid date" in out and "Saved!" in out
record("Invalid date", "date 2026-13-45", "error message, then asks again",
       "Invalid date shown, asked again" if ok else "No error shown", ok)

out, _ = run_program("1\n\nbag\n5\nAuditorium\n2026-11-20\nMehul 98XXXXXX20\n7\n")
ok = "cannot be empty" in out
record("Empty item name", "name left empty", "error message, then asks again",
       "Error shown, asked again" if ok else "No error shown", ok)

out, _ = run_program("1\nbag\n5\nAuditorium\n2030-01-01\n2026-11-20\nMehul 98XXXXXX20\n7\n")
ok = "cannot be in the future" in out
record("Future date", "date 2030-01-01", "error message, then asks again",
       "Error shown, asked again" if ok else "No error shown", ok)

out, _ = run_program("abc\n9\n7\n")
ok = out.count("Invalid choice") == 2
record("Wrong menu choice", "abc, then 9", "Invalid choice message each time",
       "Invalid choice shown twice" if ok else "Wrong output", ok)

# ---- Print the table ----
print(f"{'No':<4}{'Test':<30}{'Result':<6}")
print("-" * 40)
for number, (name, given, expected, actual, passed) in enumerate(results, 1):
    print(f"{number:<4}{name:<30}{'PASS' if passed else 'FAIL'}")
print("-" * 40)
total_pass = sum(1 for r in results if r[4])
print(f"{total_pass} of {len(results)} tests passed.")

