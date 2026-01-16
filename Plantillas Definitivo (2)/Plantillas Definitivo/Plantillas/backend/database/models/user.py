from sqlalchemy import Column, Integer, String, ForeignKey, JSON, Enum, Boolean
from sqlalchemy.orm import validates, relationship
import re
from passlib.context import CryptContext
from ..database import Base
from .client import Client
import enum

# Configuración de hashing de contraseñas
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class RoleEnum(enum.Enum):
    admin = "admin"
    client = "client"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(100), nullable=False, unique=True)
    password = Column(String(255), nullable=False)

    role = Column(Enum(RoleEnum), nullable=False, default=RoleEnum.client)
    name = Column(String(50), nullable=False)
    header = Column(JSON, nullable=False, default=lambda: [True]*10)
    client_id = Column(Integer, ForeignKey("clients.id"))
    state_user = Column(Boolean, default=True)

    client = relationship(Client, back_populates="users")
    templates = relationship("Template", back_populates="user")
    history = relationship("History", back_populates="user")
    access = relationship("Access", back_populates="user")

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
