# uvicorn app.main:app --reload -
# http://127.0.0.1:8000/docs

from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
import logging
from .database import SessionLocal, engine
from . import models
from . import schemas
from pkgcheck.metadata import normalise_name
from pkgcheck.typosquat import find_similar

# Create all tables in the database
models.Base.metadata.create_all(bind=engine)

# create log file
logging.basicConfig(filename='server.log',
                    encoding='utf-8', level=logging.DEBUG)

# Create the FastAPI application
app = FastAPI(title="pkgcheck")

POPULAR = ["requests", "urllib3", "numpy", "django", "flask", "pydantic", "sqlalchemy"]


def verdict_for(name):
    similar = find_similar(normalise_name(name), POPULAR)
    return "typosquat" if similar else "ok"


# Dependency to get database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ROOT
@app.get("/")
def read_root():
    return {"message": "Use the RESTful API"}


# CREATE - scan a package name
@app.post("/scans/", response_model=schemas.Scan)
def create_scan(scan: schemas.ScanCreate, db: Session = Depends(get_db)):
    logging.info("CREATE : %s ", scan)
    db_scan = models.Scan(
        name=normalise_name(scan.name),
        version=scan.version,
        verdict=verdict_for(scan.name),
    )
    db.add(db_scan)
    db.commit()
    db.refresh(db_scan)
    return db_scan


# READ - Get all scans
@app.get("/scans/", response_model=list[schemas.Scan])
def read_scans(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    logging.info("READ ALL : skip=%s limit=%s", skip, limit)
    return db.query(models.Scan).offset(skip).limit(limit).all()


# READ - Get a single scan by ID
@app.get("/scans/{scan_id}", response_model=schemas.Scan)
def read_scan(scan_id: int, db: Session = Depends(get_db)):
    logging.info("READ ONE : %s", scan_id)
    scan = db.query(models.Scan).filter(models.Scan.id == scan_id).first()
    if scan is None:
        logging.error("READ ONE : Scan %s not found", scan_id)
        raise HTTPException(status_code=404, detail="Scan not found")
    return scan


# UPDATE - Re-scan an existing record
@app.put("/scans/{scan_id}", response_model=schemas.Scan)
def update_scan(scan_id: int, scan: schemas.ScanCreate, db: Session = Depends(get_db)):
    logging.info("UPDATE : scan_id=%s new data={%s}", scan_id, scan)
    db_scan = db.query(models.Scan).filter(models.Scan.id == scan_id).first()
    if db_scan is None:
        logging.error("UPDATE : Scan %s not found", scan_id)
        raise HTTPException(status_code=404, detail="Scan not found")

    db_scan.name = normalise_name(scan.name)
    db_scan.version = scan.version
    db_scan.verdict = verdict_for(scan.name)

    db.commit()
    db.refresh(db_scan)
    return db_scan


# DELETE - Remove a scan
@app.delete("/scans/{scan_id}")
def delete_scan(scan_id: int, db: Session = Depends(get_db)):
    logging.info("DELETE : %s", scan_id)
    scan = db.query(models.Scan).filter(models.Scan.id == scan_id).first()
    if scan is None:
        logging.error("DELETE : Scan %s not found", scan_id)
        raise HTTPException(status_code=404, detail="Scan not found")

    db.delete(scan)
    db.commit()
    return {"message": "Scan deleted successfully"}


# SEARCH - look up a keyword
@app.get("/search/{keyword}", response_model=list[schemas.Scan])
def search_scans(keyword: str, limit: int = 100, db: Session = Depends(get_db)):
    logging.info("SEARCH : keyword=%s limit=%s", keyword, limit)
    return db.query(models.Scan)\
        .filter(models.Scan.name.like(f"%{keyword}%"))\
        .limit(limit).all()