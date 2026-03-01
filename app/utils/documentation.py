from fastapi.openapi.utils import get_openapi

def generate_openapi_for_version(version_prefix: str, app):
    """
    Génère un schéma OpenAPI filtré pour une version spécifique de l'API.
    
    Args:
        version_prefix (str): Le préfixe de version (ex: '/api/v1' ou '/api/v2')
        app: L'instance de l'application FastAPI.
    
    Returns:
        dict: Schéma OpenAPI filtré pour la version spécifiée.
    """
    # Filtrer les routes qui commencent par le préfixe de version
    filtered_routes = [
        route for route in app.routes 
        if hasattr(route, 'path') and route.path.startswith(version_prefix)
    ]
    
    # Extraire la version du préfixe
    version = version_prefix.split('/')[-1]  # 'v1' ou 'v2'
    
    # Générer le schéma OpenAPI avec les routes filtrées
    openapi_schema = get_openapi(
        title=f"Campus Afrique API {version.upper()}",
        version=f"{version}.0.0",
        description=f"Documentation complète de l'API {version.upper()} - Campus Afrique",
        routes=filtered_routes
    )
    
    # Ajouter les informations de contact et serveurs
    if openapi_schema:
        openapi_schema['info']['contact'] = {
            'name': 'Équipe Campus Afrique',
            'email': 'support@panafricacampus.com',
            'url': 'https://api.panafricacampus.com'
        }
        
        openapi_schema['servers'] = [
            {
                'url': f'https://api.panafricacampus.com{version_prefix}',
                'description': f'Serveur de production - API {version.upper()}'
            },
            {
                'url': f'http://localhost:8000{version_prefix}',
                'description': f'Serveur de développement - API {version.upper()}'
            }
        ]
        
        # Filtrer les paths pour ne garder que ceux du version_prefix
        if 'paths' in openapi_schema:
            filtered_paths = {}
            for path, path_item in openapi_schema['paths'].items():
                # Vérifier que le path commence bien par le version_prefix
                full_path = f"{version_prefix}{path}" if not path.startswith(version_prefix) else path
                if full_path.startswith(version_prefix):
                    # Garder le path relatif (sans le préfixe)
                    relative_path = path if path.startswith('/') else f"/{path}"
                    filtered_paths[relative_path] = path_item
            
            openapi_schema['paths'] = filtered_paths
    
    return openapi_schema
