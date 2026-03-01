import os
from sqlalchemy.orm import Session
from sqlalchemy.sql import text

def execute_sql_file(db: Session, sql_file_name: str):
    """
    Exécute un fichier SQL depuis le dossier `data/`, peu importe le point d'entrée.
    """
    # Récupérer le chemin absolu du dossier courant de ce fichier
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
    sql_file_path = os.path.join(base_dir, sql_file_name)

    try:
        with open(sql_file_path, "r", encoding="utf-8") as file:
            sql_commands = file.read()
            db.execute(text(sql_commands))
            db.commit()
            print(f"✅ Fichier SQL exécuté avec succès : {sql_file_path}")
    except Exception as e:
        db.rollback()
        print(f"❌ Erreur lors de l'exécution du fichier SQL : {e}")