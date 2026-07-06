from fastapi import FastAPI, Request, HTTPException, status
from typing import Optional
from pydantic import BaseModel,Field
from datetime import datetime

app = FastAPI()

flights_db = [
    {"id": 1, "flight_number": "VN-213", "destination": "Da Nang", "available_seats": 45, "status": "scheduled"},
    {"id": 2, "flight_number": "VJ-122", "destination": "Phu Quoc", "available_seats": 12, "status": "scheduled"}

]

class FlightCreate(BaseModel):
    flight_number: str = Field(..., min_length=5, max_length=10)
    destination: str = Field(..., min_length=1)
    available_seats: int = Field(..., ge=1)

@app.get("/flights")
def get_flights(request: Request, status: Optional[str] = None):
    if status:
        data = [flight for flight in flights_db if flight["status"] == status]
    else:
        data = flights_db

    return {
        "statusCode": 200,
        "message": "Lấy danh sách chuyến bay thành công!",
        "data": data,
        "error": None,
        "path": request.url.path
    }


@app.post("/flights", status_code=status.HTTP_201_CREATED)
def create_flight(flight: FlightCreate, request: Request):

    for item in flights_db:
        if item["flight_number"] == flight.flight_number:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail={
                    "statusCode": 400,
                    "message": "Lỗi: Số hiệu chuyến bay này đã tồn tại trên hệ thống điều hành!",
                    "data": None,
                    "error": "ERR-AIR-01: Flight number conflict in current active schedule database.",
                    "path": request.url.path
                }
            )

    new_id = max(f["id"] for f in flights_db) + 1 if flights_db else 1

    new_flight = {
        "id": new_id,
        "flight_number": flight.flight_number,
        "destination": flight.destination,
        "available_seats": flight.available_seats,
        "status": "scheduled",
        "created_at": datetime.now().isoformat()
    }

    flights_db.append(new_flight)

    return {
        "statusCode": 201,
        "message": "Khởi tạo chuyến bay mới thành công!",
        "data": {
            "id": new_flight["id"],
            "flight_number": new_flight["flight_number"],
            "destination": new_flight["destination"],
            "available_seats": new_flight["available_seats"],
            "status": new_flight["status"]
        },
        "error": None,
        "path": request.url.path
    }