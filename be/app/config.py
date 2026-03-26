from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "mysql+pymysql://tableuser:tablepass@localhost:3306/tableflow"
    secret_key: str = "supersecretkey_change_in_production"
    token_expire_minutes: int = 60
    algorithm: str = "HS256"
    kitchen_grpc_host: str = "localhost"
    kitchen_grpc_port: int = 50051


settings = Settings()
