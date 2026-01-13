from pydantic import BaseModel, EmailStr
from typing import Literal, Optional, List


class UserLogin(BaseModel):
    email: EmailStr
    password: str

    class Config:
        from_attributes = True


class LoginResponse(BaseModel):
    mensaje: str
    access_token: str
    token_type: str = "bearer"
    nombre: str
    client: str

    class Config:
        from_attributes = True


# ---------------------------


class UserCreate(BaseModel):
    email: EmailStr
    password: str
    name: str
    role: Literal["admin", "client"]
    client_id: Optional[int] = None

    class Config:
        from_attributes = True


class ClientCreate(BaseModel):
    ruc: Optional[str] = None
    name: str
    address: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    city: Optional[str] = None
    whatsapp: Optional[str] = None
    expiration_months: int
    max_users: int
    logo: Optional[str] = "Logo1.png"
    seller_id: Optional[int] = None

    class Config:
        from_attributes = True


class SellerCreate(BaseModel):
    email: EmailStr
    password: str
    name: str
    ruc: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    city: Optional[str] = None
    whatsapp: Optional[str] = None
    duration_months: int
    max_users: int
    max_clients: int
    logo: Optional[str] = "Logo1.png"

    class Config:
        from_attributes = True


# ---------------------------


class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    password: Optional[str] = None
    name: Optional[str] = None
    header: Optional[List[bool]] = None

    class Config:
        from_attributes = True


class ClientUpdate(BaseModel):
    ruc: Optional[str] = None
    name: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    city: Optional[str] = None
    whatsapp: Optional[str] = None
    client_id: int
    logo: Optional[str] = "Logo1.png"

    class Config:
        from_attributes = True


class SellerUpdate(BaseModel):
    email: Optional[EmailStr] = None
    password: Optional[str] = None
    name: Optional[str] = None
    ruc: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    city: Optional[str] = None
    whatsapp: Optional[str] = None
    duration_months: Optional[int] = None
    max_users: Optional[int] = None
    max_clients: Optional[int] = None
    seller_id: int
    logo: Optional[str] = "Logo1.png"

    class Config:
        from_attributes = True
