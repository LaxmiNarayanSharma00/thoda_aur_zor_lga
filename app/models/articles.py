from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime
from sqlalchemy.sql import func
from app.core.database import Base

class Article(Base):
    __tablename__ = "articles"

    # Unique ID for the database
    id = Column(Integer, primary_key=True, index=True)

    # Title of the resource (e.g., "How to start DSA")
    title = Column(String, index=True)

    # URL-friendly version of title (e.g., "how-to-start-dsa")
    # This is crucial for SEO and sharing links!
    slug = Column(String, unique=True, index=True)

    # The actual content (We will store Markdown here)
    content = Column(Text)

    # Category (e.g., "DSA", "LinkedIn", "Resume")
    category = Column(String, index=True)

    # Author name (e.g., "Your Name")
    author = Column(String, default="Admin")

    # Is it ready to show? False = Draft, True = Public
    is_published = Column(Boolean, default=True)

    # Timestamps (Auto-generated)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self):
        return f"<Article(title={self.title}, category={self.category})>"