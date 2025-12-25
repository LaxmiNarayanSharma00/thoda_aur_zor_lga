from app.core.database import SessionLocal, engine, Base
from app.models.articles import Article
import logging

# Configure logging to see what's happening
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def seed_data():
    # Create the database tables if they don't exist yet
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()

    # Check if data already exists to avoid duplicates
    if db.query(Article).first():
        logger.info("Database already contains data. Skipping seed.")
        return

    # Dummy Data: List of dictionaries
    sample_articles = [
        {
            "title": "DSA vs CP: What should you choose?",
            "slug": "dsa-vs-cp-what-should-you-choose",
            "content": """
## The Eternal Debate
If you are aiming for FAANG companies, **DSA (Data Structures & Algorithms)** is non-negotiable. 

**Competitive Programming (CP)** is a sport. It sharpens your brain but isn't strictly necessary for most jobs. 
* **Recommendation:** Start with DSA. Once comfortable, try CP if you enjoy the thrill.
            """,
            "category": "Career Tracks",
            "author": "GuideYard Admin",
            "is_published": True
        },
        {
            "title": "Building a LinkedIn Profile that Recruiter's Love",
            "slug": "building-linkedin-profile-recruiters-love",
            "content": """
## Key Elements
1. **Headline:** Don't just write "Student". Write "CS Undergrad | Python Enthusiast | Building @GuideYard".
2. **About:** Tell a story. Who are you? What solves are you solving?
3. **Featured:** Pin your best GitHub projects here.
            """,
            "category": "Profile Building",
            "author": "GuideYard Admin",
            "is_published": True
        },
        {
            "title": "Is CGPA Important?",
            "slug": "is-cgpa-important",
            "content": """
## The Honest Truth
Yes and No.
* **Yes:** For on-campus placements, many companies have a cutoff (usually 7.0 or 7.5).
* **No:** Once you have skills and experience, your CGPA matters less for off-campus roles.
* **Verdict:** Maintain a safe 7.5+ to keep doors open.
            """,
            "category": "Academics",
            "author": "GuideYard Admin",
            "is_published": True
        }
    ]

    try:
        for article_data in sample_articles:
            article = Article(**article_data) # Unpack dictionary to Article model
            db.add(article)
        
        db.commit()
        logger.info("Successfully added dummy articles!")
        
    except Exception as e:
        logger.error(f"Error seeding data: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_data()