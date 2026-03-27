from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql://inkscale:inkscale@localhost:5432/inkscale"
    jwt_secret: str = "change-me-in-production-use-openssl-rand"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60 * 24 * 7
    logistics_percent: float = 0.04
    parse_admin_token: str = "dev-parse-token"
    distributor_a_url: str = ""
    distributor_b_url: str = ""
    distributor_c_url: str = ""
    redis_url: str = "redis://localhost:6379/0"
    client_base_per_cm2: float = 42.0
    client_range_low_pct: float = 0.92
    client_range_high_pct: float = 1.12


settings = Settings()
