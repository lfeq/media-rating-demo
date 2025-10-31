# app/core/config.py
from starlette.config import Config

config = Config(".env")

SECRET_KEY = config('SECRET_KEY')
if SECRET_KEY is None:
    print("SECRET_KEY is not set")
ALGORITHM = config('ALGORITHM', default='HS256')
ACCESS_TOKEN_EXPIRE_MINUTES = int(config('ACCESS_TOKEN_EXPIRE_MINUTES', default='30'))
FERNET_KEY = config('FERNET_KEY')
if FERNET_KEY is None:
    print("FERNET_KEY is not set")