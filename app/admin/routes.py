from fastapi import status
from sqlalchemy.exc import IntegrityError

from app.schemas.user import UserRegister, UserResponse
from app.auth.security import hash_password