# Q3 - LibSeat booking confirmation

from contextlib import asynccontextmanager
from queue import Queue
from threading import Thread
from time import sleep

from fastapi import FastAPI
from pydantic import BaseModel


class Booking(BaseModel):
    student_id: int
    seat_no: int


bookings = Queue()


def confirm(booking: Booking) -> None:
    sleep(0.3)
    print(f"Seat {booking.seat_no} confirmed for student {booking.student_id}")


def process_bookings() -> None:
    while True:
        booking = bookings.get()
        confirm(booking)
        bookings.task_done()


@asynccontextmanager
async def lifespan(app: FastAPI):
    worker = Thread(target=process_bookings, daemon=True)
    worker.start()
    yield


app = FastAPI(lifespan=lifespan)


@app.post("/v1/bookings")
def book_seat(booking: Booking):
    confirm(booking)
    return {"status": "confirmed"}


@app.post("/v2/bookings")
def queue_booking(booking: Booking):
    bookings.put(booking)
    return {"status": "received"}
