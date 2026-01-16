from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.orm import validates, relationship
from ..database import Base
import re
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class Seller(Base):
    __tablename__ = "sellers"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(100), nullable=False, unique=True)
    password = Column(String(255), nullable=False)

    name = Column(String(100), nullable=False, unique=True)
    ruc = Column(String(20), nullable=False, unique=True)
    address = Column(String(255), nullable=True)
    phone = Column(String(20), nullable=True)
    city = Column(String(100), nullable=True)
    whatsapp = Column(String(20), nullable=True)
    duration_months = Column(Integer, default=12, nullable=False)
    state_seller = Column(Boolean, default=True)
    max_users = Column(Integer, nullable=False)
    max_clients = Column(Integer, nullable=False)
    logo = Column(String(255), nullable=True)

    clients = relationship("Client", back_populates="seller")

    @validates('password')
    def validate_password(self, key, password):
        if not password:
            raise ValueError("La contraseña no puede estar vacía.")
        if len(password) < 3:
            raise ValueError("La contraseña debe tener al menos 3 caracteres.")
        if not password.startswith("$2b$"):
            password = pwd_context.hash(password)
        return password

    @validates('email')
    def validate_email(self, key, email):
        if len(email) > 100:
            raise ValueError("El correo no puede tener más de 100 caracteres.")
        email_regex = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
        if not re.match(email_regex, email):
            raise ValueError("El formato del correo electrónico no es válido")
        return email

    def verify_password(self, password_raw: str) -> bool:
        return pwd_context.verify(password_raw, str(self.password))
