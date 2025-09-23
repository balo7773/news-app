from .base import Base
from .category import Category
from .news import News
from .source import Source
from .user import User
from .user_alert import UserAlert

# A list of all model classes for easier management (e.g., in Alembic).
__all__ = ["Base", "Category", "News", "Source", "User", "UserAlert"]