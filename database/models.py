from sqlalchemy import Column, Integer, String, DateTime, Text, Float
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase):
    pass

class Alert(Base):
    __tablename__ = "alerts"
    
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    type: Mapped[str] = mapped_column(String, index=True)
    time: Mapped[str] = mapped_column(String)
    details: Mapped[str] = mapped_column(Text, nullable=True)
    confidence: Mapped[float] = mapped_column(Float, nullable=True)
    severity: Mapped[str] = mapped_column(String, nullable=True)

class Report(Base):
    __tablename__ = "reports"
    
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String)
    generated_at: Mapped[str] = mapped_column(String)
    total_alerts: Mapped[int] = mapped_column(Integer)
    high_priority_alerts: Mapped[int] = mapped_column(Integer)
    summary: Mapped[str] = mapped_column(Text)
    alerts_data: Mapped[str] = mapped_column(Text)  # JSON string of alerts
