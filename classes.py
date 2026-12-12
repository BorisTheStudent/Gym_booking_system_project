"""Class and trainer information."""
from dataclasses import asdict

from models import GymClass, Trainer


def available_class_list():
    """Upcoming classes with trainer info and free spots."""
    return GymClass.upcoming()


def trainers_info():
    """Trainers as plain dictionaries, ready for a table."""
    return [asdict(trainer) for trainer in Trainer.all()]
