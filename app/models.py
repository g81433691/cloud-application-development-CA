from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Integer, String
from .database import Base


class Scan(Base):
    __tablename__ = "scans"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True, nullable=False)
    version = Column(String, index=True)
    verdict = Column(String, nullable=False)
    vulns = Column(String, nullable=False, default="")  # comma-joined OSV IDs
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))# might need to fix witg timezone