"""Class and trainer information."""
from database import query


def available_class_list():
    """Upcoming classes with trainer info and free spots."""
    return query("""
        SELECT c.class_id, c.class_name, c.class_date, c.start_time, c.capacity,
               CONCAT(t.first_name, ' ', t.last_name) AS trainer, t.specialty,
               t.email AS trainer_email,
               c.capacity - COUNT(b.booking_id) AS free_spots
        FROM classes c
        JOIN trainers t ON t.trainer_id = c.trainer_id
        LEFT JOIN bookings b ON b.class_id = c.class_id AND b.status <> 'cancelled'
        WHERE TIMESTAMP(c.class_date, c.start_time) > NOW()
        GROUP BY c.class_id, t.trainer_id
        ORDER BY c.class_date, c.start_time
    """)


def trainers_info():
    return query("SELECT first_name, last_name, specialty, email FROM trainers ORDER BY last_name")
