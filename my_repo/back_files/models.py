# back_files/models.py
from typing import List, Optional
from datetime import datetime
from sqlmodel import Field, SQLModel, Relationship

# --- Core Schemas ---

class UserBase(SQLModel):
    """Base schema for User model."""
    username: str = Field(index=True, unique=True, nullable=False)
    fullname: str = Field(nullable=False)
    email: str = Field(index=True, unique=True, nullable=False)
    bio: Optional[str] = None
    avatar_url: Optional[str] = None

class UserCreate(UserBase):
    """Schema for creating a new user (includes password)."""
    password: str = Field(nullable=False)

class UserPublic(UserBase):
    """Schema for public display (excludes password)."""
    id: int
    followers_count: int = 0
    following_count: int = 0
    posts_count: int = 0

class PostBase(SQLModel):
    """Base schema for Post model."""
    content: str = Field(nullable=False)
    image_url: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class PostCreate(PostBase):
    """Schema for creating a new post."""
    pass

class CommentBase(SQLModel):
    """Base schema for Comment model."""
    content: str = Field(nullable=False)
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class CommentCreate(CommentBase):
    """Schema for creating a new comment."""
    post_id: int # Used only internally, but kept in schema for clarity

class CommentPublic(CommentBase):
    """Schema for public comment display."""
    id: int
    author_id: int
    author_username: str
    author_avatar_url: Optional[str]
    post_id: int # Include post_id for full context

class PostPublic(SQLModel):
    id: int
    author_id: int
    content: str
    timestamp: datetime
    author_username: str
    author_avatar_url: Optional[str] = None
    likes_count: int = 50
    comments_count: int = 0
    comments: List[dict] = [] # ADD THIS LINE

# --- Database Models (with Relationships) ---

class User(UserBase, table=True):
    """The database model for a User."""
    id: Optional[int] = Field(default=None, primary_key=True)
    hashed_password: str = Field(nullable=False)
    
    # Relationships
    posts: List["Post"] = Relationship(back_populates="author")
    comments: List["Comment"] = Relationship(back_populates="author")

class Post(PostBase, table=True):
    """The database model for a Post."""
    id: Optional[int] = Field(default=None, primary_key=True)
    author_id: int = Field(foreign_key="user.id", index=True)
    likes_count: int = Field(default=0)
    # Relationships
    author: User = Relationship(back_populates="posts")
    comments: List["Comment"] = Relationship(back_populates="post")

class Comment(CommentBase, table=True):
    """The database model for a Comment."""
    id: Optional[int] = Field(default=None, primary_key=True)
    author_id: int = Field(foreign_key="user.id", index=True)
    post_id: int = Field(foreign_key="post.id", index=True)

    # Relationships
    author: User = Relationship(back_populates="comments")
    post: Post = Relationship(back_populates="comments")