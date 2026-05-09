from fastapi import Depends, FastAPI
from app.api.deps import get_db
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.api.routes import user   # ✅ correct

app = FastAPI()  

app.include_router(user.router, prefix="/users")

@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {
            "status": "OK",
            "database": "connected"
        }
    except Exception as e:
        return {
            "status": "OK",
            "database": "failed",
            "error": str(e)
        }