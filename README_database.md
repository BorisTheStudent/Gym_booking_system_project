## Database

The application stores its data in a MySQL database called `gym_db`.

### Tables

| Table | Purpose |
|---|---|
| `members` | Members who register themselves (name, unique email, join date) |
| `member_phones` | Phone numbers of members (a member can have several) |
| `trainers` | Trainers and their specialty |
| `classes` | Classes, each taught by one trainer, with date, time and capacity |
| `bookings` | A member booking a class, with a status: booked, attended or cancelled |

### Relationships
- A trainer teaches many classes (1:N). `classes.trainer_id` references `trainers`.
- Members and classes are many-to-many (M:N), linked through `bookings`.
- A member has many phone numbers (1:N). `member_phones.member_id` references `members`.
- A member cannot book the same class twice (unique member and class pair).
- Deleting a member or a class also deletes their bookings. A trainer who still has classes cannot be deleted.
- The number of classes a member has attended is calculated with `COUNT()` and is not stored.

### Setup
1. Install MySQL Server and MySQL Workbench.
2. Open `schema.sql` in MySQL Workbench and run the whole file.
   This drops and recreates `gym_db` and inserts sample data.
3. Create a `.env` file in the project folder with your own MySQL settings
   (never commit this file):

```
MYSQL_PASSWORD=your_password_here
```

`db.py` reads this value with `python-dotenv`. The `.env` file is listed in
`.gitignore`, so each group member keeps their own local copy.

4. Install the requirements:

```
pip install -r requirements.txt
```
