from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_title: str = "QRKot"
    database_url: str = "sqlite+aiosqlite:///./fastapi.db"

    @property
    def sync_database_url(self) -> str:
        return self.database_url.replace("+aiosqlite", "")

    class Config:
        env_file = ".env"


settings = Settings()
