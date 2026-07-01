from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from enum import Enum

app = FastAPI(title="Room Management API")

class RoomStatus(str, Enum):
    AVAILABLE = "AVAILABLE"
    IN_USE = "IN_USE"
    MAINTENANCE = "MAINTENANCE"


class Slot(str, Enum):
    MORNING = "MORNING"
    AFTERNOON = "AFTERNOON"
    EVENING = "EVENING"

rooms = [
    {
        "id": 1,
        "code": "R101",
        "name": "Room 101",
        "capacity": 30,
        "status": "AVAILABLE"
    },
    {
        "id": 2,
        "code": "R102",
        "name": "Room 102",
        "capacity": 20,
        "status": "AVAILABLE"
    },
    {
        "id": 3,
        "code": "R103",
        "name": "Room 103",
        "capacity": 40,
        "status": "MAINTENANCE"
    }
]

room_bookings = [
    {
        "id": 1,
        "room_id": 1,
        "class_name": "Python Basic",
        "student_count": 25,
        "date": "2026-07-01",
        "slot": "MORNING"
    }
]

class Room(BaseModel):
    code: str
    name: str = Field(..., min_length=1)
    capacity: int = Field(..., gt=0)
    status: RoomStatus


class RoomBooking(BaseModel):
    room_id: int
    class_name: str = Field(..., min_length=1)
    student_count: int = Field(..., gt=0)
    date: str
    slot: Slot

def find_room(room_id: int):
    for room in rooms:
        if room["id"] == room_id:
            return room
    return None

@app.post("/rooms")
def create_room(room: Room):

    for r in rooms:
        if r["code"].lower() == room.code.lower():
            raise HTTPException(
                status_code=400,
                detail="Room code already exists"
            )

    new_room = {
        "id": max(r["id"] for r in rooms) + 1 if rooms else 1,
        **room.model_dump()
    }

    rooms.append(new_room)

    return {
        "message": "Room created successfully",
        "data": new_room
    }


@app.get("/rooms")
def get_rooms(
    keyword: str | None = None,
    status: RoomStatus | None = None,
    min_capacity: int | None = Query(None, gt=0)
):

    result = rooms

    if keyword:
        keyword = keyword.lower()
        result = [
            r for r in result
            if keyword in r["code"].lower()
            or keyword in r["name"].lower()
        ]

    if status:
        result = [
            r for r in result
            if r["status"] == status
        ]

    if min_capacity is not None:
        result = [
            r for r in result
            if r["capacity"] >= min_capacity
        ]

    return result


@app.get("/rooms/{room_id}")
def get_room(room_id: int):

    room = find_room(room_id)

    if not room:
        raise HTTPException(
            status_code=404,
            detail="Room not found"
        )

    return room


@app.put("/rooms/{room_id}")
def update_room(room_id: int, updated: Room):

    room = find_room(room_id)

    if not room:
        raise HTTPException(
            status_code=404,
            detail="Room not found"
        )

    for r in rooms:
        if r["id"] != room_id and r["code"].lower() == updated.code.lower():
            raise HTTPException(
                status_code=400,
                detail="Room code already exists"
            )

    room["code"] = updated.code
    room["name"] = updated.name
    room["capacity"] = updated.capacity
    room["status"] = updated.status

    return {
        "message": "Room updated successfully",
        "data": room
    }


@app.delete("/rooms/{room_id}")
def delete_room(room_id: int):

    room = find_room(room_id)

    if not room:
        raise HTTPException(
            status_code=404,
            detail="Room not found"
        )

    rooms.remove(room)

    return {
        "message": "Room deleted successfully"
    }

@app.post("/room-bookings")
def create_booking(booking: RoomBooking):

    room = find_room(booking.room_id)

    if not room:
        raise HTTPException(
            status_code=404,
            detail="Room not found"
        )

    if room["status"] != "AVAILABLE":
        raise HTTPException(
            status_code=400,
            detail="Room is not available"
        )

    if booking.student_count > room["capacity"]:
        raise HTTPException(
            status_code=400,
            detail="Student count exceeds room capacity"
        )

    for b in room_bookings:
        if (
            b["room_id"] == booking.room_id
            and b["date"] == booking.date
            and b["slot"] == booking.slot
        ):
            raise HTTPException(
                status_code=400,
                detail="Room is already booked"
            )

    new_booking = {
        "id": max(b["id"] for b in room_bookings) + 1 if room_bookings else 1,
        **booking.model_dump()
    }

    room_bookings.append(new_booking)

    return {
        "message": "Booking created successfully",
        "data": new_booking
    }


@app.get("/room-bookings")
def get_bookings():
    return room_bookings