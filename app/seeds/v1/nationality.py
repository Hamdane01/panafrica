from sqlalchemy.orm import Session
from app.seeds.v1.seed_utils import execute_sql_file

def seed_nationalities(db: Session):
    print("Seeding nationalities...")
    execute_sql_file(db, "app/seeds/v1/data/nationalities.sql")

