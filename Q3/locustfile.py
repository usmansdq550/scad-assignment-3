# Q3 - Load test for LibSeat bookings

from itertools import count

from locust import HttpUser, between, task

students = count(1)
seats = count(1)


class Student(HttpUser):
    abstract = True
    wait_time = between(2, 5)

    def on_start(self):
        self.student_id = next(students)

    @task
    def book_seat(self):
        booking = {"student_id": self.student_id, "seat_no": next(seats)}
        with self.client.post(self.path, json=booking, catch_response=True) as response:
            if response.error:
                response.failure(response.error)
            elif response.status_code != 200:
                response.failure(f"HTTP {response.status_code}")
            elif response.json() != {"status": self.status}:
                response.failure(f"Unexpected reply: {response.text}")


class DirectBooking(Student):
    path = "/v1/bookings"
    status = "confirmed"


class QueuedBooking(Student):
    path = "/v2/bookings"
    status = "received"
