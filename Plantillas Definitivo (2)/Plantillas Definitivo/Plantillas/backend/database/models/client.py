from sqlalchemy import Column, Integer, String, Date, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from datetime import date
from ..database import Base
from .seller import Seller


class Client(Base):
    __tablename__ = "clients"

    id = Column(Integer, primary_key=True, index=True)
    ruc = Column(String(20), nullable=True)
    name = Column(String(100), nullable=False)
    address = Column(String(255), nullable=True)
    phone = Column(String(20), nullable=True)
    email = Column(String(100), nullable=True)
    city = Column(String(100), nullable=True)
    whatsapp = Column(String(20), nullable=True)
    expiration = Column(Date, nullable=False)
    state_client = Column(Boolean, default=True)
    max_users = Column(Integer, nullable=False)
    created_at = Column(Date, default=date.today, nullable=False)
    logo = Column(String(255), nullable=True)
    seller_id = Column(Integer, ForeignKey("sellers.id"), nullable=True)

    seller = relationship(Seller, back_populates="clients")
    users = relationship("User", back_populates="client")

    def validate_expiration(self):
        self.state_client = self.expiration >= date.today()
        for user in self.users:
            user.state_user = self.state_client
