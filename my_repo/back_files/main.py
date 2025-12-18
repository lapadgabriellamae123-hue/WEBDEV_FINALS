from contextlib import asynccontextmanager
from typing import List, Optional
from fastapi import FastAPI, Depends, HTTPException, status, Form
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import create_engine, Session, select, SQLModel
from fastapi.middleware.cors import CORSMiddleware

# This is the "Engine" that connects to your database file
sqlite_file_name = "database.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"

engine = create_engine(sqlite_url, echo=True)

# This is the function your other code is looking for
def get_session_engine():
    return engine

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)
    
# Absolute imports
from database import create_db_and_tables, get_session
from models import User, Post, PostPublic, Comment, CommentPublic

# Helper for simulated hashing
def hash_password(password: str) -> str:
    return f"hashed_{password}"

# Mock User ID for development (The user who is "logged in" for posts)
CURRENT_USER_ID = 1 

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    with Session(engine) as session:
        # List of characters and their posts to add to the database
        seed_data = [
            {
                "username": "jenna_b", "fullname": "Jenna Blair", "avatar": "../assets/images/jenna.jpg",
                "content": "No notifications. No noise. Just this view, crisp air, and a reminder that life is so much more than a to-do list. #DigitalDetox #AuraLife",
                "post_img": "../assets/images/post-jenna.jpg"
            },
            {
                "username": "luna_r", "fullname": "Luna Roth", "avatar": "../assets/images/luna.jpg",
                "content": "I think my favorite kind of love is the quiet kind. The one that doesn't scream or chase, but stays. The one that feels like home. ❤️",
                "post_img": ""
            },
            {
                "username": "alice_g", "fullname": "Alice Green", "avatar": "../assets/images/alice.jpg",
                "content": "The beauty of intentional architecture. Finding structure and order is a palate cleanser for the mind. ✨ #Architecture #Minimal",
                "post_img": "../assets/images/alice post.jpg"
            },
            {
                "username": "maya_s", "fullname": "Maya Santos", "avatar": "../assets/images/maya.jpg",
                "content": "Just listening to the quiet hum of my new record player and tending to the indoor garden. 🪴 #SlowLiving",
                "post_img": "../assets/images/maya-post.jpg"
            }
        ]

        for data in seed_data:
            # Check if user already exists so we don't add them twice
            user = session.exec(select(User).where(User.username == data["username"])).first()
            if not user:
                # 1. Add User
                user = User(
                    username=data["username"], 
                    fullname=data["fullname"], 
                    email=f"{data['username']}@aura.com",
                    avatar_url=data["avatar"],
                    hashed_password="password123"
                )
                session.add(user)
                session.commit()
                session.refresh(user)

                # 2. Add User's Post
                new_post = Post(
                    content=data["content"],
                    author_id=user.id,
                    image_url=data["post_img"]
                )
                session.add(new_post)
                session.commit()
    yield

app = FastAPI(lifespan=lifespan)

# CORS Configuration - Allows your frontend to talk to this API
# In your main.py
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # This allows Axios to talk to the server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "Candyfloss API is live!"}

# --- USER AUTHENTICATION ---

@app.post("/users/signup", status_code=status.HTTP_201_CREATED)
def register_user(
    fullname: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    session: Session = Depends(get_session)
):
    user_check = session.exec(select(User).where(User.email == email)).first()
    if user_check:
        raise HTTPException(status_code=400, detail="Email already registered.")

    db_user = User(
        fullname=fullname,
        email=email,
        username=email.split('@')[0], 
        hashed_password=hash_password(password)
    )
    
    session.add(db_user)
    session.commit()
    return {"message": "Registration successful!"}

@app.post("/users/login")
def login_user(
    email: str = Form(...), 
    password: str = Form(...),
    session: Session = Depends(get_session)
):
    # Search by email
    user = session.exec(
        select(User).where((User.username == email) | (User.email == email))
    ).first()

    if not user or user.hashed_password != hash_password(password):
        raise HTTPException(status_code=401, detail="Invalid credentials.")

    return {
        "message": "Login successful!", 
        "fullname": user.fullname,
        "email": user.email,
        "id": user.id
    }

# --- POST & FEED ENDPOINTS ---

@app.get("/posts/", response_model=List[PostPublic])
def get_feed_posts(user_id: Optional[int] = None, session: Session = Depends(get_session)):
    # If a user_id is provided, only get their posts. 
    # Otherwise, get everything (for a global feed).
    query = select(Post)
    if user_id:
        query = query.where(Post.author_id == user_id)
    
    posts_data = session.exec(query.order_by(Post.timestamp.desc())).all()
    
    posts_data = session.exec(select(Post).order_by(Post.timestamp.desc())).all()
    posts_public = []
    
    for post in posts_data:
        author = session.get(User, post.author_id)
        if not author:
            continue 
            
        # 1. FETCH THE ACTUAL COMMENTS
        comments_query = select(Comment).where(Comment.post_id == post.id)
        comments_data = session.exec(comments_query).all()
        
        # 2. FORMAT COMMENTS INTO A LIST
        post_comments = []
        for c in comments_data:
            c_author = session.get(User, c.author_id)
            post_comments.append({
                "content": c.content,
                "author_username": c_author.fullname if c_author else "Anonymous"
            })
        
        # 3. INSERT THE LIST INTO YOUR RESPONSE
        posts_public.append(PostPublic(
            id=post.id, 
            author_id=post.author_id, 
            content=post.content,
            timestamp=post.timestamp,
            author_username=author.fullname, 
            author_avatar_url=author.avatar_url,
            likes_count=getattr(post, 'likes_count', 0) or 0, # Handles Like count safely
            comments_count=len(post_comments), # Replaces the crashing .count()
            comments=post_comments # This is the "missing" part you needed!
        ))
    return posts_public

@app.post("/posts/", response_model=PostPublic, status_code=201)
def create_post(
    content: str = Form(...), 
    author_id: int = Form(...), # This receives the ID from JS
    session: Session = Depends(get_session)
):
    # Check if this user exists in the database
    author = session.get(User, author_id)
    if not author:
        raise HTTPException(status_code=404, detail="User not found")
        
    db_post = Post(content=content, author_id=author.id)
    session.add(db_post)
    session.commit()
    session.refresh(db_post)
    
    return PostPublic(
        id=db_post.id, 
        author_id=db_post.author_id, 
        content=db_post.content,
        timestamp=db_post.timestamp, 
        author_username=author.fullname, 
        author_avatar_url=author.avatar_url,
        likes_count=0,
        comments_count=0
    )

# --- COMMENT ENDPOINTS ---

@app.post("/posts/{post_id}/comments", status_code=201)
def create_comment(
    post_id: int, 
    content: str = Form(...), 
    session: Session = Depends(get_session)
):
    # Check if post exists
    post = session.get(Post, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    db_comment = Comment(
        content=content, 
        post_id=post_id, 
        author_id=CURRENT_USER_ID
    )
    session.add(db_comment)
    session.commit()
    return {"message": "Comment added successfully!"}

@app.post("/posts/{post_id}/like/") # Make sure there is a slash after 'like'
def toggle_like(post_id: int, session: Session = Depends(get_session)):
    post = session.get(Post, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    # Update the count
    post.likes_count = (post.likes_count or 0) + 1
    session.add(post)
    session.commit()
    session.refresh(post)
    return {"likes_count": post.likes_count}