# This file defines the SQLAlchemy model for the 'user_alerts' table.
# It links users to specific categories or sources they want to be notified about.
from typing import TYPE_CHECKING, Optional

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

if TYPE_CHECKING:
    from .category import Category
    from .source import Source
    from .user import User


class UserAlert(Base):
    __tablename__ = "user_alerts"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    category_id: Mapped[Optional[int]] = mapped_column(ForeignKey("categories.id"))
    source_id: Mapped[Optional[int]] = mapped_column(ForeignKey("sources.id"))

    user: Mapped["User"] = relationship(back_populates="alerts")
    category: Mapped[Optional["Category"]] = relationship(back_populates="user_alerts")
    source: Mapped[Optional["Source"]] = relationship(back_populates="user_alerts")