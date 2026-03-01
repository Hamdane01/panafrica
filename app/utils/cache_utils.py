# app/utils/cache_utils.py

import json
from functools import wraps
from typing import Any, Callable, List, Optional

from redis import Redis
from app.utils.redis_config import get_redis_client
from app.utils.config import settings

from inspect import signature, _empty


# Durée de vie par défaut du cache en secondes
DEFAULT_TTL = settings.REDIS_TTL

def cache_json(
    namespace: str,
    prefix: str,
    expire: Optional[int] = DEFAULT_TTL
) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """
    Décorateur pour mettre en cache la sortie d’une fonction renvoyant un dict,
    sous forme de JSON dans Redis.

    Args:
      - namespace: espace de noms global (ex. "dashboard").
      - prefix:  sous-catégorie ou regroupement (ex. "school").
      - expire:  TTL en secondes.
    """
    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            # 1. Client Redis
            redis: Redis = get_redis_client()

            # 2. Construction de la clé
            #    ex. "dashboard:school:get_school_dashboard_statistics"
            key = f"{settings.CACHE_PREFIX}:{namespace}:{prefix}:{func.__name__}"

            # 3. Tentative de lecture du cache
            cached = redis.get(key)
            if cached is not None:
                return json.loads(cached)

            # 4. Exécution réelle
            result = func(*args, **kwargs)

            # 5. Sérialisation et stockage
            redis.set(key, json.dumps(result, ensure_ascii=False), ex=expire)
            return result

        return wrapper
    return decorator


def cache_json_with_params(
    namespace: str,
    prefix: str,
    expire: Optional[int] = DEFAULT_TTL,
    ignore_params: Optional[List[str]] = None,
    extras: Optional[List[str]] = None
) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """
    Décorateur qui met en cache la sortie (dict → JSON) d’une fonction, en construisant
    la clé Redis selon :
      "<namespace>:<prefix>:<func_name>"
      + pour chaque paramètre (sauf ignore_params) ":<name>=<val!r>"
      + pour chaque extras (ex. "user:id") ":user.id=<val!r>"

    Args:
      - namespace:   ex. "dashboard"
      - prefix:      ex. "statistics"
      - expire:      TTL en secondes
      - ignore_params: noms de params à ignorer (e.g. ["db"])
      - extras:         liste de chaînes "param:attr1.attr2" à inclure
    """
    ignore_params = ignore_params or []
    extras = extras or []

    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        sig = signature(func)

        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            # 1) Bind args → noms, appliquer valeurs par défaut
            bound = sig.bind_partial(*args, **kwargs)
            bound.apply_defaults()

            # 2) Construction de la clé
            parts = [settings.CACHE_PREFIX, namespace, prefix, func.__name__]

            # 2.a) paramètres normaux
            for name, value in bound.arguments.items():
                if name in ignore_params:
                    continue
                parts.append(f"{name}={value!r}")

            # 2.b) attributs supplémentaires
            for spec in extras:
                # spec attendue sous forme "param:attr1.attr2..."
                if ":" not in spec:
                    continue
                param, attr_path = spec.split(":", 1)
                obj = bound.arguments.get(param)
                if obj is None:
                    continue
                # Descendre dans la chaîne d'attributs
                val = obj
                for attr in attr_path.split("."):
                    val = getattr(val, attr, None)
                    if val is None:
                        break
                parts.append(f"{param}.{attr_path}={val!r}")

            key = ":".join(parts)

            # 3) Lecture du cache
            redis: Redis = get_redis_client()
            cached = redis.get(key)
            if cached is not None:
                return json.loads(cached)

            # 4) Exécution réelle
            result = func(*args, **kwargs)

            # 5) Sérialisation et stockage
            redis.set(key, json.dumps(result, ensure_ascii=False), ex=expire)
            return result

        return wrapper
    return decorator

def cache_objects_with_params(
    namespace: str,
    prefix: str,
    expire: Optional[int] = DEFAULT_TTL,
    ignore_params: Optional[List[str]] = None,
    extras: Optional[List[str]] = None,
    serializer: Optional[Callable[[Any], Any]] = None
) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """
    Décorateur qui met en cache la sortie d'une fonction retournant des objets SQLAlchemy, en construisant
    la clé Redis selon :
      "<namespace>:<prefix>:<func_name>"
      + pour chaque paramètre (sauf ignore_params) ":<n>=<val!r>"
      + pour chaque extras (ex. "user:id") ":user.id=<val!r>"

    Args:
      - namespace:    ex. "api"
      - prefix:       ex. "countries"
      - expire:       TTL en secondes
      - ignore_params: noms de params à ignorer (e.g. ["db"])
      - extras:       liste de chaînes "param:attr1.attr2" à inclure
      - serializer:   fonction pour sérialiser des objets non-JSON (par défaut to_dict() est utilisé)
    """
    ignore_params = ignore_params or []
    extras = extras or []

    def default_serializer(obj):
        """Sérialiser par défaut avec to_dict() si disponible, sinon vars()"""
        # Si l'objet possède une méthode to_dict(), l'utiliser
        if hasattr(obj, "to_dict") and callable(getattr(obj, "to_dict")):
            return obj.to_dict()
        # Sinon, essayer de construire un dictionnaire à partir des attributs non-relationnels
        elif hasattr(obj, "__dict__"):
            # Filtrer les attributs qui sont des relations SQLAlchemy ou des attributs privés
            data = {}
            for key, value in vars(obj).items():
                # Ignorer les relations SQLAlchemy et les attributs privés
                if not key.startswith('_') and not isinstance(value, (list, dict)):
                    # Traiter les dates/timestamps
                    if hasattr(value, 'isoformat'):
                        data[key] = value.isoformat()
                    else:
                        data[key] = value
            return data
        return str(obj)

    def serialize_item(item):
        """Sérialise un item unique ou une liste d'items"""
        if serializer:
            return serializer(item)
        
        if isinstance(item, list):
            return [serialize_item(i) for i in item]
        elif isinstance(item, dict):
            return {k: serialize_item(v) for k, v in item.items()}
        
        return default_serializer(item)

    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        sig = signature(func)

        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            # 1) Bind args → noms, appliquer valeurs par défaut
            bound = sig.bind_partial(*args, **kwargs)
            bound.apply_defaults()

            # 2) Construction de la clé
            parts = [settings.CACHE_PREFIX, namespace, prefix, func.__name__]

            # 2.a) paramètres normaux
            for name, value in bound.arguments.items():
                if name in ignore_params:
                    continue
                # Pour les objets complexes, utiliser __str__ ou id si disponible
                if hasattr(value, "id"):
                    parts.append(f"{name}.id={value.id!r}")
                else:
                    parts.append(f"{name}={value!r}")

            # 2.b) attributs supplémentaires
            for spec in extras:
                # spec attendue sous forme "param:attr1.attr2..."
                if ":" not in spec:
                    continue
                param, attr_path = spec.split(":", 1)
                obj = bound.arguments.get(param)
                if obj is None:
                    continue
                # Descendre dans la chaîne d'attributs
                val = obj
                for attr in attr_path.split("."):
                    val = getattr(val, attr, None)
                    if val is None:
                        break
                parts.append(f"{param}.{attr_path}={val!r}")

            key = ":".join(parts)

            # 3) Lecture du cache
            redis: Redis = get_redis_client()
            cached = redis.get(key)
            if cached is not None:
                cached_data = json.loads(cached)
                # Retourner directement les données désérialisées
                return cached_data

            # 4) Exécution réelle
            result = func(*args, **kwargs)

            # 5) Sérialisation et stockage
            serialized_result = serialize_item(result)
            redis.set(key, json.dumps(serialized_result, ensure_ascii=False), ex=expire)
            
            # Retourner le résultat original (non-sérialisé)
            return result

        return wrapper
    return decorator