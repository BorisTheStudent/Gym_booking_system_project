-- gym_db schema. WARNING: this deletes the existing gym_db database and all its data.
-- Run first, then sql/sample_data.sql.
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
    member_id     INT AUTO_INCREMENT PRIMARY KEY,
    first_name    VARCHAR(50)  NOT NULL,
    last_name     VARCHAR(50)  NOT NULL,
    email         VARCHAR(100) NOT NULL UNIQUE,
    join_date     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    password_hash VARCHAR(255) NULL,
    membership    ENUM('basic', 'premium') NOT NULL DEFAULT 'basic'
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
