

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-4c4236398650401fa58bc1925850cd88-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3NzIxOTIyODAsInAiOnsicm9hIjp7Im5zIjpbIjAxOWM5ZWU0LTBiMDEtN2YwNi1iM2Y4LWNlYWUzNmQwMWIxOSJdfSwicnciOnsibnMiOlsiMDE5YzllZTQtMGIwMS03ZjA2LWIzZjgtY2VhZTM2ZDAxYjE5Il19fSwicmlkIjoiOWEwOTJkODYtMjc5ZC00MDE4LThiYTItMTI0M2JkZDdhNmQ3In0.uBQqJ2jHPxoxqT2R2JKXFvZVR72lKJazv_28a4vQdkAsarn_B-OtTJLPkjJIcLarURe78rAo6Hkm1vt_qT7uCw",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

