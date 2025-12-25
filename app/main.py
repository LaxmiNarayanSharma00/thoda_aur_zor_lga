from fastapi import FastAPI, Request, Depends,HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from fastapi.responses import HTMLResponse
import markdown
import secrets
from fastapi import Form, status
from fastapi.responses import RedirectResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials

# Import DB setup and models
from app.core.database import engine, get_db, Base
from app.models.articles import Article

# Create tables (if they don't exist)
Base.metadata.create_all(bind=engine)

app = FastAPI()

app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request, db: Session = Depends(get_db)):
    # Query the database: Get all articles where is_published is True
    # We order by created_at desc so the newest posts appear first
    articles = db.query(Article).filter(Article.is_published == True).order_by(Article.created_at.desc()).all()
    
    context = {
        "request": request, 
        "title": "GuideYard - Student Roadmap",
        "articles": articles  # Pass the data to the template
    }
    return templates.TemplateResponse("index.html", context)


@app.get("/article/{slug}", response_class=HTMLResponse)
async def read_article(slug: str, request: Request, db: Session = Depends(get_db)):
    # 1. Fetch the article by slug
    article = db.query(Article).filter(Article.slug == slug).first()
    
    # 2. Handle errors (Article not found)
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    
    # 3. Convert Markdown content to HTML
    # 'fenced_code' allows code blocks (useful for your tech guides)
    html_content = markdown.markdown(article.content, extensions=['fenced_code'])
    
    context = {
        "request": request,
        "article": article,
        "content": html_content, # Pass the converted HTML separately
        "title": f"{article.title} - GuideYard"
    }
    return templates.TemplateResponse("article.html", context)

# Security: Setup simple username/password
security = HTTPBasic()

def get_current_username(credentials: HTTPBasicCredentials = Depends(security)):
    # CHANGE THESE to whatever you want your login to be
    correct_username = secrets.compare_digest(credentials.username, "admin")
    correct_password = secrets.compare_digest(credentials.password, "password123")
    
    if not (correct_username and correct_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Basic"},
        )
    return credentials.username

# 1. GET Route: Render the form (Protected)
@app.get("/admin/create", response_class=HTMLResponse)
async def create_article_form(request: Request, username: str = Depends(get_current_username)):
    return templates.TemplateResponse("admin_create.html", {"request": request, "title": "Admin Panel"})

# 2. POST Route: Handle the form submission (Protected)
@app.post("/admin/create", response_class=HTMLResponse)
async def create_article_submit(
    request: Request,
    title: str = Form(...),
    slug: str = Form(...),
    category: str = Form(...),
    content: str = Form(...),
    db: Session = Depends(get_db),
    username: str = Depends(get_current_username)
):
    # Create the new article object
    new_article = Article(
        title=title,
        slug=slug,
        category=category,
        content=content,
        is_published=True # Auto-publish
    )
    
    try:
        db.add(new_article)
        db.commit()
        # Redirect to the home page to see the new post
        return RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)
    except Exception as e:
        # If slug is not unique, database will error
        db.rollback()
        return templates.TemplateResponse("admin_create.html", {
            "request": request, 
            "error": "Error: URL Slug must be unique."
        })