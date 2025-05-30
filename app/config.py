# from pydantic_settings import BaseSettings, SettingsConfigDict
# from typing import ClassVar

# class Settings(BaseSettings):
#     SECRET_KEY: str
#     ALGORITHM: str = "HS256" 
#     DATABASE_URL: str
#     MY_GMAIL_SECRET_KEY_CONTACT: str

#     ACCESS_TOKEN_EXPIRE_MINUTES: ClassVar[int]= 30

#     model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")
# settings = Settings()

from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    SECRET_KEY: str
    ALGORITHM: str
    DATABASE_URL: str
    MY_GMAIL_SECRET_KEY_CONTACT: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int  # ❗️Now it's a real field

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

settings = Settings()