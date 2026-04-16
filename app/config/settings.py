from decouple import config
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    MONGO_URL: str = config('MONGO_URL')
    MONGO_DB_NAME: str = config('MONGO_DB_NAME')

    GENDERIZE_API_URL: str = "https://api.genderize.io"
    AGIFY_API_URL: str = "https://api.agify.io"
    NATIONALIZE_API_URL: str = "https://api.nationalize.io"

    REQUEST_TIMEOUT: float = 5.0

    model_config = SettingsConfigDict(
        env_file='.env'
    )

settings = Settings()
