import os


class Config:
    """Application configuration loaded from environment variables."""

    SQLALCHEMY_DATABASE_URI: str
    SQLALCHEMY_TRACK_MODIFICATIONS: bool = False
    JWT_SECRET_KEY: str

    def __init__(self) -> None:
        db_user = os.environ.get("DB_USER", "root")
        db_password = os.environ.get("DB_PASSWORD", "")
        db_host = os.environ.get("DB_HOST", "localhost")
        db_port = os.environ.get("DB_PORT", "3306")
        db_name = os.environ.get("DB_NAME", "job_portal")

        # Using PyMySQL driver
        self.SQLALCHEMY_DATABASE_URI = (
            f"mysql+pymysql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"
        )

        jwt_secret = os.environ.get("JWT_SECRET_KEY")
        if not jwt_secret:
            # For safety, fail fast if secret is not configured
            raise RuntimeError("JWT_SECRET_KEY environment variable must be set")
        self.JWT_SECRET_KEY = jwt_secret


