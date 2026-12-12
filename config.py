import os

class Config:
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        "postgresql+psycopg://postgres:postgres123@localhost:5432/revoshop_db"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False