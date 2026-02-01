from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql://postgres@localhost:5432/yumistanbul-v2"
    cors_origins: list[str] = ["http://localhost:3000"]
    db_pool_min_size: int = 2
    db_pool_max_size: int = 5

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
