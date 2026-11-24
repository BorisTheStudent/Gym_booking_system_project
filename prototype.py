class member:
    def __init__(self, name, surname, birth_of_date, email, member_id, phone_number):
        self.name = name
        self.surname = surname
        self.birth_of_date = birth_of_date
        self.email = email
        self.member_id = member_id
        self.phone_number = phone_number

    def register(self, name, surname, birth_of_date, email):
        pass
    def login(self, name, surname, birth_of_date, email):
        pass

class trainer:
    def __init__(self, name, surname, birth_of_date, email, trainer_id, phone_number):
        self.name = name
        self.surname = surname
        self.birth_of_date = birth_of_date
        self.email = email
        self.trainer_id = trainer_id
        self.phone_number = phone_number

    def assigned_to_class(self):
        pass

#Basically, only now my brain started working and currently fetching up some ideas, personally I will try to use Ai as less as possible or even not use it at all

#As I writting, I basically making prototype of the prototype of our app so we could get better look on, how complicated our app is


class exercise_class(trainer):
    def __init__(self, class_id, class_name, trainer_id, class_date, start_time, capacity):
        super().__init__(trainer_id)
        self.class_id = class_id
        self.class_name = class_name
        self.class_date = class_date
        self.start_time = start_time
        self.capacity = capacity

    def show_available_classes():
        pass

class class_bookings(exercise_class, member):
    def __init__(self, booking_id,member_id,class_id,booking_time):
        super().__init__(member_id,class_id)
        self.booking_id = booking_id
        self.booking_time = booking_time

    def book_the_class():
        pass
    

    
