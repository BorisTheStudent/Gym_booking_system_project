## Database

The application stores its data in a MySQL database called gym_db (MySQL 8.0.16 or newer, because older versions ignore CHECK constraints).

To create the database and run the app, see Installation and Configuration in README.md. The table definitions are in sql/schema.sql and the demo data is in sql/sample_data.sql. Run the schema first.

### Tables

| Table | Purpose |
|---|---|
| `members` | Members who register themselves (name, unique email, join date,password hash,membership plan) |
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

### How the app uses the database
 - All values are passed as query parameters (%s), never pasted into SQL text. This prevents SQL injection.
 - Passwords are never stored as text. password_hash holds a salted PBKDF2-SHA256 hash in the form salt$hash.
 - Each action runs in one transaction (db() in database.py). It is committed on success and rolled back on any error.
 - Booking locks the class row (SELECT ... FOR UPDATE) while it counts the spots, so two people cannot take the last one.
 - Free spots are calculated as capacity minus the number of bookings that are not cancelled. The number is not stored, so it cannot      get out of date.
 - class_date and start_time are separate columns. Queries combine them with TIMESTAMP(class_date, start_time) to find classes that       have not started yet.
 - Database errors are shown to the user as short messages. The full error is written to the terminal only.

### Known limitations
 - The attended status exists in the database, but the app has no trainer or admin screen to set it.
 - A trainer can be given two classes at the same time, and classes have no end time.
 - Deleting a class also deletes its bookings, so booking history is lost.
 - The app opens a new database connection for each action and does not use a connection pool.

To create the database and run the app, see Installation and Configuration in README.md.

