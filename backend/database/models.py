
from sqlalchemy import String, Text, DateTime, Integer, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


# Base class for all database models
class Base(DeclarativeBase):
    pass


# Email table
class Email(Base):
    __tablename__ = "emails"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    gmail_message_id: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False
    )

    sender: Mapped[str] = mapped_column(
        String(255),
        nullable=True
    )

    recipient: Mapped[str] = mapped_column(
        String(255),
        nullable=True
    )

    direction: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        server_default="received"
    )

    subject: Mapped[str] = mapped_column(
        String(1000),
        nullable=True
    )

    body: Mapped[str] = mapped_column(
        Text,
        nullable=True
    )

    category: Mapped[str] = mapped_column(
        String(100),
        nullable=True
    )

    received_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )
