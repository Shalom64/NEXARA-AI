from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "NEXARA AI"
    database_url: str = "sqlite:///./nexara.db"
    dexscreener_base_url: str = "https://api.dexscreener.com"
    poll_seconds: int = 60
    paper_start_balance: float = 5.0
    paper_fee_bps: float = 10.0
    paper_slippage_bps: float = 20.0
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
