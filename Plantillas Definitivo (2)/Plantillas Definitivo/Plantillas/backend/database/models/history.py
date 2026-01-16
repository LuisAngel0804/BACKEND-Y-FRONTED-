from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from ..database import Base
from .user import User


class History(Base):
    __tablename__ = "history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    patient_dni = Column(String(20), nullable=False)
    study_date = Column(DateTime(timezone=True), nullable=True)
    print_date = Column(DateTime(timezone=True), nullable=False)
    modality = Column(String(50), nullable=True)
    image_count = Column(Integer, nullable=True, default=1)
    ip_address = Column(String(45), nullable=True)
    printer_name = Column(String(100), nullable=True)

    # Relaciones
    user = relationship(User, back_populates="history")
