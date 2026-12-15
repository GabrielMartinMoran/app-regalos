from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from src.infrastructure.persistence.orm.base import Base


class GiftRecord(Base):
    __tablename__ = "gifts"

    gift_id: Mapped[str] = mapped_column(String, primary_key=True)
    username: Mapped[str] = mapped_column(
        String,
        ForeignKey("users.username", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String, nullable=False)
    detail: Mapped[str] = mapped_column(Text, nullable=False, default="")
    claimer: Mapped[str | None] = mapped_column(
        String,
        ForeignKey("users.username", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
