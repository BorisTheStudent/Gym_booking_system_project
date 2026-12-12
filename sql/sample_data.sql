-- Demo data for gym_db. Run after sql/schema.sql.
-- All demo members log in with the password: Password123
-- Class dates are relative to today, so there are always upcoming classes.
USE gym_db;

INSERT INTO trainers (first_name, last_name, specialty, email) VALUES
    ('Anna',  'Virtanen', 'Yoga',     'anna.virtanen@gym.example'),
    ('Mikko', 'Laine',    'Spinning', 'mikko.laine@gym.example'),
    ('Sara',  'Korhonen', 'HIIT',     'sara.korhonen@gym.example'),
    ('Jari',  'Nieminen', 'Pilates',  'jari.nieminen@gym.example');

INSERT INTO members (first_name, last_name, email, password_hash) VALUES
    ('John',  'Smith',   'john.smith@example.com',   'a304ba97f39da5a112436ceb4812fa52$6cd674bce9c62ccd2eb47b6c4da7cedbf1c3c1def1b65ed7ae0eecdcc95393df'),
    ('Mary',  'Johnson', 'mary.johnson@example.com', 'a304ba97f39da5a112436ceb4812fa52$6cd674bce9c62ccd2eb47b6c4da7cedbf1c3c1def1b65ed7ae0eecdcc95393df'),
    ('David', 'Brown',   'david.brown@example.com',  'a304ba97f39da5a112436ceb4812fa52$6cd674bce9c62ccd2eb47b6c4da7cedbf1c3c1def1b65ed7ae0eecdcc95393df');

INSERT INTO member_phones (member_id, phone) VALUES
    (1, '0401234567'),
    (1, '0509876543'),
    (2, '0407654321');

INSERT INTO classes (class_name, trainer_id, class_date, start_time, capacity) VALUES
    ('Morning Yoga',   1, DATE_SUB(CURDATE(), INTERVAL 7 DAY), '08:00:00', 15),
    ('Spinning Power', 2, DATE_ADD(CURDATE(), INTERVAL 2 DAY), '18:00:00', 20),
    ('HIIT Blast',     3, DATE_ADD(CURDATE(), INTERVAL 3 DAY), '17:30:00', 2),
    ('Core Pilates',   4, DATE_ADD(CURDATE(), INTERVAL 4 DAY), '12:00:00', 12),
    ('Evening Yoga',   1, DATE_ADD(CURDATE(), INTERVAL 5 DAY), '19:00:00', 15);

INSERT INTO bookings (member_id, class_id, status) VALUES
    (1, 1, 'attended'),
    (1, 2, 'booked'),
    (2, 1, 'attended'),
    (2, 3, 'booked');
