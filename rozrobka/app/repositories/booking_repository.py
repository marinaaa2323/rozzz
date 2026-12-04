from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.booking import Booking


class BookingRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_id(self, booking_id: int) -> Booking | None:
        return self.session.get(Booking, booking_id)

    def list_by_client(self, client_id: int) -> list[Booking]:
        statement = (
            select(Booking).where(Booking.client_id == client_id).order_by(Booking.start_time)
        )
        return list(self.session.scalars(statement))

    def add(self, booking: Booking) -> Booking:
        self.session.add(booking)
        self.session.commit()
        self.session.refresh(booking)
        return booking
