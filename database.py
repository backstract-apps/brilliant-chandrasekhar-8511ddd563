

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-9317bdd869ed4e669d020331d635a132-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODAxMjE5MDUsInAiOnsicm9hIjp7Im5zIjpbIjAxOWU3Nzg4LWExMDEtNzM1Yy04ZGRmLTQxYjBlNzMyNDM3ZCJdfSwicnciOnsibnMiOlsiMDE5ZTc3ODgtYTEwMS03MzVjLThkZGYtNDFiMGU3MzI0MzdkIl19fSwicmlkIjoiZDAzMzViNzUtOWZmOS00ZGU2LWI3NzItZGFlYTU1NzIyOWU3In0.9qeKzrLTeu4Yra7XmAIZrCPENN4OtaBppZVf7VaTfJltAed1CEF4qHyj7CHgxbl00_D6Dp-By5tYOwfDQNIHDA",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

