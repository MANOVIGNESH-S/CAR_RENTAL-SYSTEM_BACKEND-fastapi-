from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Load from .env automatically
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="allow"
    )

    # App Info
    APP_NAME: str = "WheelzOn Car Rental System API"
    VERSION: str = "1.0.0"
    DEBUG: bool = True

    # PostgreSQL
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str

    # MongoDB
    MONGO_USER: str
    MONGO_PASSWORD: str
    MONGO_CLUSTER: str
    MONGO_DB: str

    # JWT / Security
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # GitHub Backup
    GITHUB_BACKUP_TOKEN: str
    GITHUB_BACKUP_REPO: str
    GITHUB_BACKUP_OWNER: str

    # SMTP / Email
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: str
    SMTP_PASSWORD: str
    SMTP_FROM: str

    # SMS Provider (Twilio or other)
    SMS_PROVIDER: str = "twilio"
    SMS_ACCOUNT_SID: str | None = None
    SMS_AUTH_TOKEN: str | None = None
    SMS_FROM: str | None = None

    # Notifications
    NOTIFICATION_WEBSOCKET_ENABLED: bool = True
    NOTIFICATION_EMAIL_ENABLED: bool = True
    NOTIFICATION_SMS_ENABLED: bool = False

    # Frontend
    FRONTEND_URL: str = "http://127.0.0.1:8000/api/docs"

    # Derived URLs
    @property
    def postgres_url(self) -> str:
        """Construct full PostgreSQL connection URI."""
        return (
            f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    @property
    def mongo_url(self) -> str:
        """Construct full MongoDB connection URI."""
        return (
            f"mongodb+srv://{self.MONGO_USER}:{self.MONGO_PASSWORD}"
            f"@{self.MONGO_CLUSTER}/{self.MONGO_DB}"
            f"?retryWrites=true&w=majority"
        )

    ENVIRONMENT: str = "development"
    
settings = Settings()
