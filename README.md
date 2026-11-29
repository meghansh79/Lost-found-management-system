# Lost & Found Management System

A menu-driven Python program that helps students record lost and found items on campus, search them, and automatically match a lost item with found items.

Course project for **Computational Thinking and Programming (2026CSAE100)**, Bennett University.

## Team
- Mehul Nagar (S26CSEU2164)
- Meghansh Nagar (S26CSEU2172)

Batch 100, Section S50

## Problem
Students lose items like ID cards, bottles, chargers and books on campus. Without one organized, searchable record, the owner and the person who found the item may never connect. This program keeps all lost and found records in one place and suggests matches.

## Features
- Add lost and found items (name, category, location, date, contact) with input checking
- Records are saved permanently in `items.csv`
- Search by item name, location, date or category
- **Smart matching:** each lost-found pair gets a score out of 100, and the best matches are shown first
- Summary report with counts, a text bar chart by category, and the most common category and location
- Mark items as returned

## How matching works
| Rule | Points |
|------|--------|
| Same category | +30 |
| At least one common word in the item name | +40 |
| Same location | +20 |
| Found within 7 days after the lost date | +10 |

- A pair with a score of **60 or more** is shown as a possible match.
- If an item was found **before** it was lost, the score is 0 (conflict).

## Files
| File | Purpose |
|------|---------|
| `lost_found.py` | Main program |
| `items.csv` | Data file with sample records |
| `test_lost_found.py` | Tests (normal, boundary and invalid inputs) |
| `screenshots/` | Output screenshots |
| `Lost_and_Found_Project_Report.pdf` | Project report |

## How to run
1. Install Python 3.
2. Keep `lost_found.py` and `items.csv` in the same folder.
3. Open a terminal in that folder and run:
   ```
   python lost_found.py
   ```
4. To run the tests:
   ```
   python test_lost_found.py
   ```

## Python concepts used
Functions, lists, dictionaries, sets, tuples, `if/elif/else`, `for` and `while` loops, file handling with the `csv` module, the `datetime` module, and `try/except`.

## Acknowledgements
Python documentation (csv and datetime modules). An AI assistant (Claude) was used for learning, explanations and help with program structure and testing, as allowed in the course instructions. The team has read and understands all the code.
