import unittest
from datetime import date, timedelta
from unittest.mock import patch

from classes import available_class_list, trainers_info


class ClassAndTrainerTests(unittest.TestCase):
    def test_upcoming_classes_know_when_they_are_full(self):
        rows = [
            {"class_id": 1, "class_name": "HIIT", "class_date": date(2030, 1, 1),
             "start_time": timedelta(hours=17, minutes=30), "capacity": 2,
             "trainer": "Sara Korhonen", "specialty": "HIIT",
             "trainer_email": "sara@gym.example", "free_spots": 0},
            {"class_id": 2, "class_name": "Yoga", "class_date": date(2030, 1, 2),
             "start_time": timedelta(hours=8), "capacity": 15,
             "trainer": "Anna Virtanen", "specialty": "Yoga",
             "trainer_email": "anna@gym.example", "free_spots": 9},
        ]
        with patch("models.gym_class.query", return_value=rows):
            classes = available_class_list()
        self.assertEqual([c.is_full for c in classes], [True, False])
        self.assertEqual(classes[1].free_spots, 9)

    def test_trainers_are_returned_as_dictionaries(self):
        rows = [{"first_name": "Anna", "last_name": "Virtanen", "specialty": "Yoga",
                 "email": "anna@gym.example"}]
        with patch("models.trainer.query", return_value=rows):
            self.assertEqual(trainers_info(), rows)


if __name__ == "__main__":
    unittest.main()
