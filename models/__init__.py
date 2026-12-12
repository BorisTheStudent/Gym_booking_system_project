"""Model classes. Each class knows how to read and write its own table."""
from models.booking import Booking
from models.gym_class import GymClass
from models.member import Member
from models.trainer import Trainer

__all__ = ["Booking", "GymClass", "Member", "Trainer"]
