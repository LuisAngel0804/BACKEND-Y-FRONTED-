from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from database.database import get_db
from database.models.user import User
from database.models.client import Client
from database.models.seller import Seller
from components.users.users_schema import UserUpdate, ClientUpdate, SellerUpdate
from components.utils.security_vps import get_current_user
from datetime import date

creation_date = date.today()

router_users_update = APIRouter()


def check_user(authorization: str, db: Session) -> User:

    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Falta token")

    token = authorization.split(" ")[1]
    current_user: User = get_current_user(token, db)

    if not current_user:
        raise HTTPException(status_code=403, detail="Fallo de autorización")

    return current_user


@router_users_update.put("/update_user")
def update_user(
    user_update: UserUpdate,
    authorization: str = Header(None),
    db: Session = Depends(get_db)
):
    current_user: User = check_user(authorization, db)

    duplicate = (db.query(User).filter(
        (User.id != current_user.id) & (User.email == user_update.email)
    ).first())
    if duplicate:
        raise HTTPException(status_code=400, detail="Email ya existe")

    if user_update.name is not None:
        current_user.name = user_update.name  # type: ignore
    if user_update.email is not None:
        current_user.email = user_update.email  # type: ignore
    if user_update.password is not None:
        current_user.password = user_update.password  # type: ignore
    if user_update.header is not None:
        current_user.header = user_update.header  # type: ignore

    db.commit()
    db.refresh(current_user)

    return {"mensaje": "Usuario actualziado exitosamente"}


@router_users_update.put("/update_client")
def update_client(
    client_update: ClientUpdate,
    authorization: str = Header(None),
    db: Session = Depends(get_db)
):
    current_user: User = check_user(authorization, db)

    if current_user.role.value != "admin":
        raise HTTPException(status_code=403, detail="No autorizado, solo administradores")

    current_client = db.query(Client).filter(
        Client.id == client_update.client_id
    ).first()
    if not current_client:
        raise HTTPException(status_code=404, detail="Cliente no encontrado")

    if client_update.ruc is not None:
        current_client.ruc = client_update.ruc  # type: ignore
        print(client_update.ruc)
    if client_update.name is not None:
        current_client.name = client_update.name  # type: ignore
    if client_update.address is not None:
        current_client.address = client_update.address  # type: ignore
    if client_update.phone is not None:
        current_client.phone = client_update.phone  # type: ignore
    if client_update.email is not None:
        current_client.email = client_update.email  # type: ignore
    if client_update.city is not None:
        current_client.city = client_update.city  # type: ignore
    if client_update.whatsapp is not None:
        current_client.whatsapp = client_update.whatsapp  # type: ignore
    if client_update.logo is not None:
        current_client.logo = client_update.logo  # type: ignore

    db.commit()
    db.refresh(current_client)

    return {"mensaje": "Cliente actualizado exitosamente"}


@router_users_update.put("/update_seller")
def update_seller(
    seller_update: SellerUpdate,
    authorization: str = Header(None),
    db: Session = Depends(get_db)
):
    current_user: User = check_user(authorization, db)

    if current_user.role.value != "admin":
        raise HTTPException(status_code=403, detail="No autorizado, solo administradores")

    current_seller = db.query(Seller).filter(
        Seller.id == seller_update.seller_id
    ).first()
    if not current_seller:
        raise HTTPException(status_code=404, detail="Vendedor no encontrado")

    if seller_update.email is not None:
        current_seller.email = seller_update.email  # type: ignore
    if seller_update.password is not None:
        current_seller.password = seller_update.password  # type: ignore
    if seller_update.name is not None:
        current_seller.name = seller_update.name  # type: ignore
    if seller_update.ruc is not None:
        current_seller.ruc = seller_update.ruc  # type: ignore
    if seller_update.address is not None:
        current_seller.address = seller_update.address  # type: ignore
    if seller_update.phone is not None:
        current_seller.phone = seller_update.phone  # type: ignore
    if seller_update.city is not None:
        current_seller.city = seller_update.city  # type: ignore
    if seller_update.whatsapp is not None:
        current_seller.whatsapp = seller_update.whatsapp  # type: ignore
    if seller_update.duration_months is not None:
        current_seller.duration_months = seller_update.duration_months  # type: ignore
    if seller_update.max_users is not None:
        current_seller.max_users = seller_update.max_users  # type: ignore
    if seller_update.max_clients is not None:
        current_seller.max_clients = seller_update.max_clients  # type: ignore
    if seller_update.logo is not None:
        current_seller.logo = seller_update.logo  # type: ignore

    db.commit()
    db.refresh(current_seller)

    return {"mensaje": "Vendedor actualizado exitosamente"}
