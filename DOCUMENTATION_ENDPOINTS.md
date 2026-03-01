# 📚 Documentation des Endpoints - Campus Afrique API

## 🎯 Problème résolu

**Avant** : L'endpoint `/docs` affichait toute l'API et `/api/v1/docs/pdf` générait un PDF avec toutes les routes au lieu de seulement celles de v1.

**Après** : Chaque version de l'API a sa propre documentation isolée et son propre PDF.

## 🔧 Modifications apportées

### 1. Désactivation de la documentation globale (`main.py`)

```python
app = FastAPI(
    docs_url=None,      # Désactive /docs par défaut
    redoc_url=None,     # Désactive /redoc par défaut
    openapi_url=None    # Désactive /openapi.json par défaut
)
```

### 2. Amélioration du filtrage (`app/utils/documentation.py`)

La fonction `generate_openapi_for_version()` a été améliorée pour :
- Filtrer correctement les routes par préfixe de version
- Ajouter les informations de contact
- Configurer les serveurs (production + développement)
- Filtrer les paths dans le schéma OpenAPI généré

### 3. Nouveaux endpoints par version

#### API V1

| Endpoint | Description | Type |
|----------|-------------|------|
| `/api/v1/openapi.json` | Schéma OpenAPI JSON | JSON |
| `/api/v1/docs` | Interface Swagger UI | HTML |
| `/api/v1/redoc` | Interface ReDoc | HTML |
| `/api/v1/docs/pdf` | Téléchargement PDF | PDF |

#### API V2

| Endpoint | Description | Type |
|----------|-------------|------|
| `/api/v2/openapi.json` | Schéma OpenAPI JSON | JSON |
| `/api/v2/docs` | Interface Swagger UI | HTML |
| `/api/v2/redoc` | Interface ReDoc | HTML |
| `/api/v2/docs/pdf` | Téléchargement PDF | PDF |

## 🌐 URLs de production

### API V1
- **Swagger UI** : https://api.panafricacampus.com/api/v1/docs
- **ReDoc** : https://api.panafricacampus.com/api/v1/redoc
- **OpenAPI JSON** : https://api.panafricacampus.com/api/v1/openapi.json
- **PDF** : https://api.panafricacampus.com/api/v1/docs/pdf

### API V2
- **Swagger UI** : https://api.panafricacampus.com/api/v2/docs
- **ReDoc** : https://api.panafricacampus.com/api/v2/redoc
- **OpenAPI JSON** : https://api.panafricacampus.com/api/v2/openapi.json
- **PDF** : https://api.panafricacampus.com/api/v2/docs/pdf

## 📋 Contenu du PDF généré

Le PDF pour `/api/v1/docs/pdf` contient **uniquement** :
- Les endpoints qui commencent par `/api/v1/`
- Les informations de l'API V1
- Les serveurs configurés pour V1

Le PDF pour `/api/v2/docs/pdf` contient **uniquement** :
- Les endpoints qui commencent par `/api/v2/`
- Les informations de l'API V2
- Les serveurs configurés pour V2

## ✅ Vérification

Pour vérifier que tout fonctionne correctement :

### 1. Vérifier le schéma OpenAPI
```bash
curl https://api.panafricacampus.com/api/v1/openapi.json | jq '.paths | keys'
```
Devrait afficher uniquement les paths commençant par `/api/v1/`

### 2. Télécharger le PDF
```bash
curl -O https://api.panafricacampus.com/api/v1/docs/pdf
```
Le PDF devrait contenir uniquement la documentation V1

### 3. Accéder à Swagger UI
Ouvrir dans le navigateur :
```
https://api.panafricacampus.com/api/v1/docs
```
Devrait afficher uniquement les endpoints V1

## 🔍 Différences entre les versions

### Ancien comportement
- `/docs` → Affichait TOUTE l'API (v1 + v2 + autres)
- `/api/v1/docs/pdf` → Générait un PDF avec TOUTES les routes

### Nouveau comportement
- `/api/v1/docs` → Affiche UNIQUEMENT l'API v1
- `/api/v1/docs/pdf` → Génère un PDF avec UNIQUEMENT les routes v1
- `/api/v2/docs` → Affiche UNIQUEMENT l'API v2
- `/api/v2/docs/pdf` → Génère un PDF avec UNIQUEMENT les routes v2

## 🎨 Personnalisation

### Modifier les informations de contact
Éditer `/root/api_panafrica/app/utils/documentation.py` :
```python
openapi_schema['info']['contact'] = {
    'name': 'Votre nom',
    'email': 'votre@email.com',
    'url': 'https://votre-site.com'
}
```

### Modifier les serveurs
Éditer `/root/api_panafrica/app/utils/documentation.py` :
```python
openapi_schema['servers'] = [
    {
        'url': 'https://votre-serveur.com/api/v1',
        'description': 'Votre description'
    }
]
```

## 🚀 Déploiement

Après modification, redémarrer le serveur :
```bash
# Arrêter le serveur
pkill -f uvicorn

# Redémarrer
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

## 📊 Résumé des fichiers modifiés

1. **`main.py`**
   - Désactivation de la documentation globale
   - Ajout d'endpoints personnalisés par version
   - Configuration Swagger UI et ReDoc

2. **`app/utils/documentation.py`**
   - Amélioration du filtrage des routes
   - Ajout des informations de contact
   - Configuration des serveurs
   - Filtrage des paths dans le schéma

3. **`app/utils/pdf_generator.py`**
   - Génération PDF (inchangé, fonctionne avec le schéma filtré)

## ✨ Avantages

- ✅ Documentation isolée par version
- ✅ PDF contenant uniquement la version demandée
- ✅ URLs claires et organisées
- ✅ Meilleure expérience développeur
- ✅ Facilite la maintenance et les mises à jour

---

**Date de mise à jour** : 2025-01-07  
**Version** : 2.0.0  
**Status** : ✅ Production Ready
