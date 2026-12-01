# tools.py
# Author: Farah Fabre

import database

DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]


class FitnessTools:
    """The tools the model may ask for. Every request is checked in run first."""

    def __init__(self, db_file):
        """Remember which database the tools read and write."""
        self.db_file = db_file

    def tool_list(self):
        """Return the tools the model may ask for. They are not called here."""
        return [
            self.classes_on,
            self.look_up_booking,
            self.request_booking_move,
            self.check_request,
        ]

    def classes_on(self, day):
        """List the classes on one day of the week, with times and spots left.

        Args:
            day: The day of the week, like Monday.
        """
        for word in day.lower().split():
            name = word.strip("?.!,")
            if name in DAYS:
                classes = database.classes_on_day(self.db_file, name)
                if classes == []:
                    return f"There are no classes on {name.capitalize()}."
                parts = []
                for item in classes:
                    parts.append(
                        f"{item['name']} at {item['time']} "
                        f"(spots left: {item['spots_left']})"
                    )
                return f"{name.capitalize()}: " + "; ".join(parts) + "."
        return "No day was found. Days look like Monday."

    def look_up_booking(self, booking_id):
        """Look up the class and status of one booking.

        Args:
            booking_id: The booking ID, like K500.
        """
        for word in booking_id.upper().split():
            booking = database.find_booking(self.db_file, word.strip("?.!,"))
            if booking is not None:
                item = database.find_class(self.db_file, booking["class_id"])
                if item is None:
                    return f"Booking {booking['booking_id']} is {booking['status']}."
                return (
                    f"Booking {booking['booking_id']} is {booking['status']}: "
                    f"{item['name']} on {item['day']} at {item['time']}."
                )
        return "No booking with that ID was found. Booking IDs look like K500."

    def request_booking_move(self, booking_id, new_class_id):
        """Ask staff to move one booking to a different class. Staff must approve it.

        Args:
            booking_id: The booking ID, like K500.
            new_class_id: The ID of the class to move to, like C10.
        """
        booking_id = booking_id.upper()
        new_class_id = new_class_id.upper()
        if database.find_booking(self.db_file, booking_id) is None:
            return "No booking with that ID was found. Booking IDs look like K500."
        if database.find_class(self.db_file, new_class_id) is None:
            return "No class with that ID was found. Class IDs look like C10."
        number = database.add_change_request(self.db_file, booking_id, new_class_id)
        return f"Request {number} was sent to staff. The booking has not changed yet."

    def check_request(self, number):
        """Check what staff decided about one booking move request.

        Args:
            number: The request number, like 3.
        """
        try:
            request = database.find_request(self.db_file, int(number))
        except ValueError:
            return "Request numbers look like 3."
        except OverflowError:
            return f"There is no request {number}."
        if request is None:
            return f"There is no request {number}."
        booking_id = request["booking_id"]
        if request["status"] == "waiting":
            return f"Request {number} for booking {booking_id} is waiting for staff."
        return f"Request {number} for booking {booking_id} was {request['status']}."

    def run(self, name, arguments, history):
        """Check one tool request. Run the tool only if every check passes."""
        if name == "classes_on":
            day = self.clean(arguments, "day")
            if day == "":
                return "The day is missing. Ask the member which day."
            return self.classes_on(day)
        if name == "look_up_booking":
            booking_id = self.clean(arguments, "booking_id")
            if booking_id == "":
                return "The booking ID is missing. Ask the member for it."
            if not self.customer_said(history, booking_id):
                return "The customer has not given that booking ID. Ask them for it."
            return self.look_up_booking(booking_id)
        if name == "request_booking_move":
            booking_id = self.clean(arguments, "booking_id")
            new_class_id = self.clean(arguments, "new_class_id")
            if booking_id == "" or new_class_id == "":
                return "The booking ID and the new class ID are both needed."
            if not self.customer_said(history, booking_id):
                return "The customer has not given that booking ID. Ask them for it."
            if not self.customer_said(history, new_class_id):
                return "The customer has not given that class ID. Ask them for it."
            return self.request_booking_move(booking_id, new_class_id)
        if name == "check_request":
            number = self.clean(arguments, "number")
            if number == "":
                return "The request number is missing. Ask the member for it."
            if not self.customer_said(history, number):
                return (
                    "The customer has not given that request number. Ask them for it."
                )
            return self.check_request(number)
        return f"There is no tool named {name}."

    def clean(self, arguments, key):
        """Return one argument as text without extra spaces, or "" if it is missing."""
        return str(arguments.get(key, "")).strip()

    def words(self, text):
        """Return text in lower case as whole words, without ?.!,# around each word."""
        cleaned = []
        for word in text.lower().split():
            cleaned.append(word.strip("?.!,#"))
        return " " + " ".join(cleaned) + " "

    def customer_said(self, history, text):
        """Return True if the customer typed text as whole words."""
        wanted = self.words(text)
        for message in history:
            if message["role"] == "user" and wanted in self.words(message["content"]):
                return True
        return False
