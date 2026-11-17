DROP DATABASE IF EXISTS gym_db;
CREATE DATABASE gym_db;
USE gym_db;

CREATE TABLE trainers (
    trainer_id INT AUTO_INCREMENT PRIMARY KEY,
    first_name VARCHAR(50)  NOT NULL,
    last_name  VARCHAR(50)  NOT NULL,
    specialty  VARCHAR(50)  NOT NULL,
    email      VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE members (
    member_id  INT AUTO_INCREMENT PRIMARY KEY,
    first_name VARCHAR(50)  NOT NULL,
    last_name  VARCHAR(50)  NOT NULL,
    email      VARCHAR(100) NOT NULL UNIQUE,
    join_date  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE member_phones (
    member_id INT         NOT NULL,
    phone     VARCHAR(20) NOT NULL,
    PRIMARY KEY (member_id, phone),
    CONSTRAINT fk_phones_member FOREIGN KEY (member_id)
        REFERENCES members(member_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

CREATE TABLE classes (
    class_id   INT AUTO_INCREMENT PRIMARY KEY,
    class_name VARCHAR(100) NOT NULL,
    trainer_id INT NOT NULL,
    class_date DATE NOT NULL,
    start_time TIME NOT NULL,
    capacity   INT  NOT NULL DEFAULT 20,
    CONSTRAINT chk_capacity CHECK (capacity > 0),
    CONSTRAINT fk_classes_trainer FOREIGN KEY (trainer_id)
        REFERENCES trainers(trainer_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
);

CREATE TABLE bookings (
    booking_id   INT AUTO_INCREMENT PRIMARY KEY,
    member_id    INT NOT NULL,
    class_id     INT NOT NULL,
    booking_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    status       ENUM('booked', 'attended', 'cancelled') NOT NULL DEFAULT 'booked',
    CONSTRAINT fk_bookings_member FOREIGN KEY (member_id)
        REFERENCES members(member_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    CONSTRAINT fk_bookings_class FOREIGN KEY (class_id)
        REFERENCES classes(class_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    CONSTRAINT uq_member_class UNIQUE (member_id, class_id)
);

INSERT INTO trainers (first_name, last_name, specialty, email) VALUES
    ('Anna',  'Virtanen', 'Yoga',     'anna.virtanen@gym.example'),
    ('Mikko', 'Laine',    'Spinning', 'mikko.laine@gym.example'),
    ('Sara',  'Korhonen', 'HIIT',     'sara.korhonen@gym.example'),
    ('Jari',  'Nieminen', 'Pilates',  'jari.nieminen@gym.example');

INSERT INTO members (first_name, last_name, email) VALUES
    ('John', 'Smith',   'john.smith@example.com'),
    ('Mary', 'Johnson', 'mary.johnson@example.com'),
    ('David','Brown',   'david.brown@example.com');

INSERT INTO member_phones (member_id, phone) VALUES
    (1, '0401234567'),
    (1, '0509876543'),
    (2, '0407654321');

INSERT INTO classes (class_name, trainer_id, class_date, start_time, capacity) VALUES
    ('Morning Yoga',   1, '2026-11-12', '08:00:00', 15),
    ('Spinning Power', 2, '2026-11-12', '18:00:00', 20),
    ('HIIT Blast',     3, '2026-11-13', '17:30:00', 2);

INSERT INTO bookings (member_id, class_id, status) VALUES
    (1, 1, 'attended'),
    (1, 2, 'booked'),
    (2, 1, 'attended'),
    (2, 3, 'booked');

SELECT * FROM members;
SELECT * FROM member_phones;
SELECT * FROM trainers;
SELECT * FROM classes;
SELECT * FROM bookings;
