from sqlalchemy.orm import Session
from app.seeds.v1.seed_utils import execute_sql_file

def seed_countries(db: Session):
    print("Seeding countries...")
    execute_sql_file(db, "app/seeds/v1/data/countries.sql")

