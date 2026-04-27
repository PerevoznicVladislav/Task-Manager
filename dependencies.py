from contextlib import closing

from fastapi import Depends, HTTPException, status
from jose import JWTError, jwt

from config import ALGORITHM, SECRET_KEY
from database import get_db_connection
from schemas import AdminOut, TokenData
from security import oauth2_scheme


def get_current_admin(token: str = Depends(oauth2_scheme)) -> AdminOut:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email = payload.get("sub")
        if email is None:
            raise credentials_exception
        token_data = TokenData(sub=email)
    except JWTError as exc:
        raise credentials_exception from exc

    with closing(get_db_connection()) as db:
        admin = db.execute(
            "SELECT id, email FROM admins WHERE email = ?",
            (token_data.sub,),
        ).fetchone()

    if admin is None:
        raise credentials_exception

    return AdminOut(id=admin["id"], email=admin["email"])
