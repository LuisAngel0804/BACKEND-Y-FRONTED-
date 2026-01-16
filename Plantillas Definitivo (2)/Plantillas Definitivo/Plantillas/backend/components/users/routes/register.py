from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from database.database import get_db
from database.models.user import User
from database.models.client import Client
from database.models.seller import Seller
from components.users.users_schema import UserCreate, ClientCreate, SellerCreate
from components.utils.security_vps import get_current_user
from datetime import date
from dateutil.relativedelta import relativedelta

creation_date = date.today()

router_users_register = APIRouter()


def check_admin(authorization: str, db: Session) -> User:

    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Falta token")

    token = authorization.split(" ")[1]
    current_user: User = get_current_user(token, db)

    if not current_user:
        raise HTTPException(status_code=403, detail="Fallo de autorización")

    if current_user.role.value != "admin":
        raise HTTPException(status_code=403, detail="No autorizado, solo administradores")

    return current_user


@router_users_register.post("/register_user")
def register_user(
    user_create: UserCreate,
    authorization: str = Header(None),
    db: Session = Depends(get_db)
):
    check_admin(authorization, db)

    existing_user = (db.query(User).filter(User.email == user_create.email).first())
    if existing_user:
        raise HTTPException(status_code=400, detail="El correo ya existe.")

    new_user = User(
        email=user_create.email,
        password=user_create.password,
        role=user_create.role,
        name=user_create.name,
        client_id=user_create.client_id
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {"mensaje": "Usuario registrado exitosamente"}


@router_users_register.post("/register_client")
def register_client(
    client_create: ClientCreate,
    authorization: str = Header(None),
    db: Session = Depends(get_db)
):
    check_admin(authorization, db)

    new_client = Client(
        ruc=client_create.ruc,
        name=client_create.name,
        address=client_create.address,
        phone=client_create.phone,
        email=client_create.email,
        city=client_create.city,
        whatsapp=client_create.whatsapp,
        expiration=creation_date + relativedelta(months=client_create.expiration_months),
        max_users=client_create.max_users,
        created_at=creation_date,
        logo=client_create.logo,
        seller_id=client_create.seller_id
    )

    db.add(new_client)
    db.commit()
    db.refresh(new_client)

    return {"mensaje": "Cliente registrado exitosamente"}


@router_users_register.post("/register_seller")
def register_seller(
    seller_create: SellerCreate,
    authorization: str = Header(None),
    db: Session = Depends(get_db)
):
    check_admin(authorization, db)

    existing_seller = (db.query(User).filter(
        (User.email == seller_create.email) |
        (User.name == seller_create.name) |
        (User.ruc == seller_create.ruc)
    ).first())
    if existing_seller:
        raise HTTPException(status_code=400, detail="El vendedor ya existe.")

    new_seller = Seller(
        email=seller_create.email,
        password=seller_create.password,
        name=seller_create.name,
        ruc=seller_create.ruc,
        address=seller_create.address,
        phone=seller_create.phone,
        city=seller_create.city,
        whatsapp=seller_create.whatsapp,
        duration_months=seller_create.duration_months,
        max_users=seller_create.max_users,
        max_clients=seller_create.max_clients,
        logo=seller_create.logo,
    )

    db.add(new_seller)
    db.commit()
    db.refresh(new_seller)

    return {"mensaje": "Vendedor registrado exitosamente"}
