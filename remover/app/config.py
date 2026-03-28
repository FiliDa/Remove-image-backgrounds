from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    coreapi_username: str | None = None
    coreapi_password: str | None = None
    default_user_id: str = "test"
    default_app_id: str = "com.test.test"
    prompt_default: str = (
        "Replace the background with a uniform, solid bright green (#00FF00) chroma key. "
        "Do NOT modify the subject or any pixels of the image: no color changes, lighting, sharpening, "
        "upscaling, generative edits or retouch. Preserve original resolution and content exactly. "
        "Background must be perfectly flat #00FF00 without gradients or texture."
    )
    database_url: str = "sqlite:///remover.db"

    class Config:
        env_prefix = "COREAPI_"

settings = Settings()
