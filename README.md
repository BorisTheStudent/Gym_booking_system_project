# Gym Class Booking System

A web application where gym members register, log in, browse upcoming classes and book or cancel their place. It is written in Python with a Streamlit interface and stores everything in a MySQL database called `gym_db`.

## Main features

- **Accounts:** register with name, email, optional phone number and password; log in and out; delete your own account.
- **Classes:** see upcoming classes with date, time, trainer and the number of free spots.
- **Bookings:** book a class, cancel an upcoming booking, rebook after cancelling, and remove cancelled bookings from your list. A class cannot be booked twice or booked when it is full.
- **Trainers:** a list of all trainers and their specialties.
- **Membership:** switch between `basic` and `premium` (the plans are labels only for now).
- **Safety:** input validation, hashed passwords, and short error messages instead of database errors.

## User interface

The interface is built with Streamlit. `app.py` sets up the page, tabs and log out button, and `ui.py` draws the screens. After logging in there are four tabs:

| Tab | What you can do |
|---|---|
| Classes | See upcoming classes (date, time, trainer, free spots) and book one |
| My bookings | Cancel a booking, rebook a cancelled one, or remove it from the list |
| Trainers | See all trainers and their specialties |
| Membership | Switch between `basic` and `premium`, or delete your account |

Results of actions (booked, cancelled, errors) appear as short pop-up messages. The screens only call the functions in `auth.py`, `bookings.py`, `classes.py` and `membership.py`, and never access the database directly.

![Login] 
![Classes](docs/screenshots/classes.png)
![My bookings](docs/screenshots/bookings.png)
![Membership](docs/screenshots/membership.png)

## Requirements

- Python 3.10 or newer (developed and checked on Python 3.13)
- MySQL 8.0.16 or newer (older versions ignore the `CHECK` constraint on class capacity)
- The Python packages in `requirements.txt`: `streamlit` and `mysql-connector-python`

## Installation

1. Get the project folder and open a terminal in it.
2. Create and activate a virtual environment (recommended), then install the packages:

   ```bash
   python -m venv .venv
   .venv\Scripts\activate          # Windows
   source .venv/bin/activate       # macOS / Linux
   pip install -r requirements.txt
   ```

3. Create the database. **`schema.sql` deletes any existing `gym_db` database first.** Run it before `sample_data.sql`:

   ```bash
   mysql -u root -p < sql/schema.sql
   mysql -u root -p < sql/sample_data.sql
   ```

   In PowerShell, `<` does not work. Use Command Prompt, or run the two files in MySQL Workbench (File > Run SQL Script).

### macOS (Homebrew)

```bash
brew install mysql
brew services start mysql
```

MySQL may enforce a password policy (at least 8 characters with upper and lower case letters, a number and a special character). If your root user has a password, add `-p` to the `mysql` commands, for example `mysql -u root -p < sql/schema.sql`.

## Configuration

The app reads its database login from environment variables. Set **all four** in the same terminal before starting the app. There are no defaults.

| Variable | Meaning | Example |
|---|---|---|
| `MYSQL_HOST` | MySQL server | `localhost` |
| `MYSQL_USER` | MySQL user | `root` |
| `MYSQL_PASSWORD` | MySQL password | your password (empty if none) |
| `MYSQL_DATABASE` | Database name | `gym_db` |

```bash
export MYSQL_HOST=localhost
export MYSQL_USER=root
export MYSQL_PASSWORD='your_mysql_password'
export MYSQL_DATABASE=gym_db
```

```powershell
$env:MYSQL_HOST="localhost"
$env:MYSQL_USER="root"
$env:MYSQL_PASSWORD="your_mysql_password"
$env:MYSQL_DATABASE="gym_db"
```

The variables only last for the current terminal, so set them again in each new terminal.

## Running the app

```bash
python -m streamlit run app.py
```

The app opens in your browser, usually at `http://localhost:8501`. Do not start it with `python app.py`.

**Demo accounts** (from `sample_data.sql`), all with the password `Password123`:

- `john.smith@example.com`
- `mary.johnson@example.com`
- `david.brown@example.com`

Class dates in the sample data are relative to the day you load it, so there are always upcoming classes.

## Project structure

The code is arranged in layers. Each layer only calls the one below it.

```
app.py, ui.py             Screens (Streamlit)
auth.py, bookings.py,     Functions the screens call. They return (ok, message)
classes.py, membership.py or objects, never raw database rows
models/                   Classes that read and write the tables
database.py               MySQL connection and transactions
```

| File | Purpose |
|---|---|
| `app.py` | Entry point: page title, tabs, pop-up messages, error handling |
| `ui.py` | The screens: login/register, classes, my bookings, membership |
| `auth.py` | `login`, `register`, `delete_account` |
| `bookings.py` | `class_booking`, `class_cancelling`, `booking_removing`, `members_bookings_list` |
| `classes.py` | `available_class_list`, `trainers_info` |
| `membership.py` | `membership_system` |
| `models/member.py` | `Member` class (tables `members`, `member_phones`) |
| `models/booking.py` | `Booking` class (table `bookings`) |
| `models/gym_class.py` | `GymClass` class (tables `classes`, `trainers`) |
| `models/trainer.py` | `Trainer` class (table `trainers`) |
| `validation.py` | Checks registration input |
| `security.py` | Password hashing (PBKDF2-HMAC-SHA256 with a random salt) |
| `errors.py` | `AppError` and `ValidationError`, plus `as_result` |
| `database.py` | `db()` transaction helper, `query()`, friendly database error messages |
| `sql/` | `schema.sql` (tables) and `sample_data.sql` (demo data) |
| `tests/` | Automated tests |

## Database usage

The database has five tables:

| Table | Holds | Linked to |
|---|---|---|
| `trainers` | name, specialty, unique email | none |
| `members` | name, unique email, join date, password hash, membership | none |
| `member_phones` | one or more phone numbers per member | `members` |
| `classes` | name, date, start time, capacity | `trainers` |
| `bookings` | booking time, status (`booked`, `attended`, `cancelled`) | `members`, `classes` |

**CRUD operations**

| Entity | Create | Read | Update | Delete |
|---|---|---|---|---|
| Member | register | log in, show membership | change membership | delete account |
| Booking | book a class | list my bookings | cancel (status changes to `cancelled`) | remove a cancelled booking |

**How the app uses the database**

- All values are passed as query parameters (`%s`), never pasted into SQL text, which prevents SQL injection.
- Each action runs in one transaction: it is committed on success and rolled back on any error.
- Booking locks the class row (`SELECT ... FOR UPDATE`) while it counts the spots, so two people cannot take the last one.
- A member can have only one row per class (`UNIQUE (member_id, class_id)`). Booking again after cancelling reuses that row.
- Deleting a member also deletes their phone numbers and bookings (`ON DELETE CASCADE`). A trainer who has classes cannot be deleted (`ON DELETE RESTRICT`).

## Testing

Run these from the project folder.

```bash
python -m unittest
python -m pytest        # alternative, if pytest is installed
```

These tests need no database. They replace it with a fake one, and cover password hashing, input validation, registration, login, membership, account deletion, and the booking rules (duplicate, full class, cancel, rebook, remove).

`tests/test_database_integration.py` runs the same actions against a real MySQL server. It is skipped unless you enable it. It creates a separate database `gym_db_test` and deletes it afterwards, so your real data is not touched:

```powershell
$env:RUN_DB_TESTS="1"       # Windows PowerShell (also set DB_PASSWORD)
python -m unittest
```

```bash
RUN_DB_TESTS=1 python -m unittest      # macOS / Linux
```

## Team and Git workflow

Repository: *add the GitHub link here*

| Team member | Contribution |
|---|---|
| *Name* | *e.g. database design, models, tests* |
| *Name* | *e.g. Streamlit screens* |
| *Name* | *e.g. documentation, validation* |

Suggested workflow: keep `main` working, make each change on its own branch (for example `feature/delete-account`), open a pull request, have a teammate review it, then merge. Commit often with short messages that say what changed.

## Known limitations

- There is no admin or trainer screen for adding classes or marking attendance.
- The `basic` and `premium` plans give no different benefits yet.
- There is no password reset.
- A trainer can be assigned two classes at the same time, and classes have no end time.
