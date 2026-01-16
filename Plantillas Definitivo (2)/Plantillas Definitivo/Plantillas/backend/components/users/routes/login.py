import shutil
import os

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database.database import get_db
from database.models.user import User
from components.users.users_schema import (UserLogin, LoginResponse)
from components.utils.security_vps import create_access_token

router_users_login = APIRouter()


@router_users_login.post("/login", response_model=LoginResponse)
def login(usuario: UserLogin, db: Session = Depends(get_db)):

    db_user = db.query(User).filter(User.email == usuario.email).first()

    base_path = os.getcwd()
    folder_to_remove = os.path.join(base_path, "components", "printer", "dicom")
    if os.path.exists(folder_to_remove):
        shutil.rmtree(folder_to_remove)

    if db_user is None:
        raise HTTPException(status_code=403, detail="El usuario no existe.")

    if not db_user.verify_password(usuario.password):
        raise HTTPException(status_code=403, detail="Contraseña incorrecta")

    if db_user.client:
        db_user.client.validate_expiration()
        if not bool(db_user.state_user):
            raise HTTPException(status_code=403, detail="El cliente del usuario está deshabilitado")

    token = create_access_token({
        "sub": str(db_user.id),
        "name": db_user.name,
        "role": db_user.role.value
    })

    return LoginResponse(
        mensaje="Login exitoso",
        access_token=token,
        nombre=db_user.name,
        client=db_user.client.name if db_user.client else "ADMINISTRADOR"
    )
