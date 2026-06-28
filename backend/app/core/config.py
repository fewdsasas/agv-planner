from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "AGV Planner"
    database_url: str = "sqlite+aiosqlite:///./data/agv_planner.db"
    mqtt_broker: str = "localhost"
    mqtt_port: int = 1883
    redis_url: str = "redis://localhost:6379/0"
    cors_origins: list[str] = ["http://localhost:5173"]

    class Config:
        env_file = ".env"


settings = Settings()
