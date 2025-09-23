from typing import TYPE_CHECKING, List

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

if TYPE_CHECKING:
    from .news import News
    from .user_alert import UserAlert

class Source(Base):
    __tablename__ = "sources"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)
    url: Mapped[str] = mapped_column(String(512), nullable=False)

    news: Mapped[List["News"]] = relationship(back_populates="source")
    user_alerts: Mapped[List["UserAlert"]] = relationship(back_populates="source")