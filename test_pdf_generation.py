"""
Script de test pour la génération de PDF de documentation API.
"""

from app.utils.pdf_generator import generate_api_pdf
import json

# Exemple de schéma OpenAPI minimal pour tester
test_schema = {
    "openapi": "3.0.0",
    "info": {
        "title": "Campus Afrique API - Test",
        "version": "1.0.0",
        "description": "API de gestion pour Campus Afrique",
        "contact": {
            "name": "Équipe Campus Afrique",
            "email": "contact@campusafrique.com"
        }
    },
    "servers": [
        {
            "url": "http://localhost:8000",
            "description": "Serveur de développement"
        }
    ],
    "paths": {
        "/api/v1/users": {
            "get": {
                "tags": ["Users"],
                "summary": "Lister tous les utilisateurs",
                "description": "Récupère la liste de tous les utilisateurs avec pagination",
                "parameters": [
                    {
                        "name": "skip",
                        "in": "query",
                        "required": False,
                        "description": "Nombre d'enregistrements à sauter"
                    },
                    {
                        "name": "limit",
                        "in": "query",
                        "required": False,
                        "description": "Nombre maximum d'enregistrements à retourner"
                    }
                ],
                "responses": {
                    "200": {
                        "description": "Liste des utilisateurs récupérée avec succès"
                    },
                    "401": {
                        "description": "Non authentifié"
                    },
                    "403": {
                        "description": "Permissions insuffisantes"
                    }
                }
            },
            "post": {
                "tags": ["Users"],
                "summary": "Créer un nouvel utilisateur",
                "description": "Crée un nouveau profil utilisateur dans le système",
                "parameters": [
                    {
                        "name": "user",
                        "in": "body",
                        "required": True,
                        "description": "Données de l'utilisateur à créer"
                    }
                ],
                "responses": {
                    "201": {
                        "description": "Utilisateur créé avec succès"
                    },
                    "400": {
                        "description": "Données invalides"
                    },
                    "409": {
                        "description": "Email déjà utilisé"
                    }
                }
            }
        },
        "/api/v1/students": {
            "get": {
                "tags": ["Students"],
                "summary": "Lister tous les étudiants",
                "description": "Récupère la liste de tous les étudiants inscrits",
                "responses": {
                    "200": {
                        "description": "Liste des étudiants récupérée avec succès"
                    }
                }
            }
        }
    }
}

if __name__ == "__main__":
    print("🚀 Génération du PDF de test...")
    
    try:
        output_path = "/root/api_panafrica/docs/test_api_documentation.pdf"
        result = generate_api_pdf(test_schema, output_path)
        
        print(f"✅ PDF généré avec succès !")
        print(f"📄 Fichier créé : {result}")
        print(f"\n💡 Vous pouvez maintenant ouvrir le fichier PDF pour vérifier le résultat.")
        
    except Exception as e:
        print(f"❌ Erreur lors de la génération : {str(e)}")
        import traceback
        traceback.print_exc()
