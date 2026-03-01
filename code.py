#!/usr/bin/env python3
"""
Script de test pour RabbitMQ et Redis
Usage: python test_connections.py
"""

import pika
import redis
import sys
from datetime import datetime

# Configuration
RABBITMQ_USER = "admin"
RABBITMQ_PASSWORD = "fYmqFQ9QpNKp4qyw"
RABBITMQ_HOST = "localhost"
RABBITMQ_VHOST = "/"

REDIS_HOST = "localhost"
REDIS_PORT = 6379
REDIS_DB = 0
REDIS_PASSWORD = "fYmqFQ9QpNKp4qyw"
REDIS_TTL = 1800
CACHE_PREFIX = "campus_afrique_cache"

def test_rabbitmq():
    """Test de connexion RabbitMQ"""
    print("🐰 Test RabbitMQ...")
    try:
        # Paramètres de connexion
        credentials = pika.PlainCredentials(RABBITMQ_USER, RABBITMQ_PASSWORD)
        parameters = pika.ConnectionParameters(
            host=RABBITMQ_HOST,
            virtual_host=RABBITMQ_VHOST,
            credentials=credentials
        )
        
        # Connexion
        connection = pika.BlockingConnection(parameters)
        channel = connection.channel()
        
        # Test création d'une queue
        queue_name = "test_queue"
        channel.queue_declare(queue=queue_name, durable=False)
        
        # Test envoi message
        test_message = f"Test message - {datetime.now()}"
        channel.basic_publish(
            exchange='',
            routing_key=queue_name,
            body=test_message
        )
        
        # Test réception message
        method_frame, header_frame, body = channel.basic_get(queue=queue_name)
        if method_frame:
            received_message = body.decode('utf-8')
            channel.basic_ack(method_frame.delivery_tag)
            print(f"   ✅ Connexion RabbitMQ: OK")
            print(f"   ✅ Message envoyé: {test_message}")
            print(f"   ✅ Message reçu: {received_message}")
        else:
            print("   ⚠️  Aucun message reçu")
        
        # Nettoyage
        channel.queue_delete(queue=queue_name)
        connection.close()
        
        return True
        
    except Exception as e:
        print(f"   ❌ Erreur RabbitMQ: {e}")
        return False

def test_redis():
    """Test de connexion Redis"""
    print("\n🔴 Test Redis...")
    try:
        # Connexion Redis
        r = redis.Redis(
            host=REDIS_HOST,
            port=REDIS_PORT,
            db=REDIS_DB,
            password=REDIS_PASSWORD,
            decode_responses=True
        )
        
        # Test ping
        pong = r.ping()
        print(f"   ✅ Ping Redis: {pong}")
        
        # Test set/get
        test_key = f"{CACHE_PREFIX}:test_key"
        test_value = f"test_value_{datetime.now().timestamp()}"
        
        # Set avec TTL
        r.setex(test_key, REDIS_TTL, test_value)
        print(f"   ✅ Clé définie: {test_key} = {test_value}")
        
        # Get
        retrieved_value = r.get(test_key)
        print(f"   ✅ Valeur récupérée: {retrieved_value}")
        
        # Test TTL
        ttl = r.ttl(test_key)
        print(f"   ✅ TTL restant: {ttl} secondes")
        
        # Test info
        info = r.info()
        print(f"   ✅ Version Redis: {info.get('redis_version', 'Unknown')}")
        print(f"   ✅ Clients connectés: {info.get('connected_clients', 'Unknown')}")
        
        # Nettoyage
        r.delete(test_key)
        print(f"   ✅ Clé supprimée: {test_key}")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Erreur Redis: {e}")
        return False

def test_redis_advanced():
    """Tests avancés Redis"""
    print("\n🔴 Tests avancés Redis...")
    try:
        r = redis.Redis(
            host=REDIS_HOST,
            port=REDIS_PORT,
            db=REDIS_DB,
            password=REDIS_PASSWORD,
            decode_responses=True
        )
        
        # Test hash
        hash_key = f"{CACHE_PREFIX}:test_hash"
        r.hset(hash_key, mapping={
            "user_id": "123",
            "username": "test_user",
            "email": "test@example.com"
        })
        
        hash_data = r.hgetall(hash_key)
        print(f"   ✅ Hash stocké: {hash_data}")
        
        # Test list
        list_key = f"{CACHE_PREFIX}:test_list"
        r.lpush(list_key, "item1", "item2", "item3")
        list_data = r.lrange(list_key, 0, -1)
        print(f"   ✅ Liste stockée: {list_data}")
        
        # Test set
        set_key = f"{CACHE_PREFIX}:test_set"
        r.sadd(set_key, "member1", "member2", "member3")
        set_data = r.smembers(set_key)
        print(f"   ✅ Set stocké: {set_data}")
        
        # Nettoyage
        r.delete(hash_key, list_key, set_key)
        
        return True
        
    except Exception as e:
        print(f"   ❌ Erreur tests avancés Redis: {e}")
        return False

def main():
    """Fonction principale"""
    print("=" * 50)
    print("🧪 TEST DE CONNEXIONS RABBITMQ & REDIS")
    print("=" * 50)
    
    results = []
    
    # Test RabbitMQ
    rabbitmq_ok = test_rabbitmq()
    results.append(("RabbitMQ", rabbitmq_ok))
    
    # Test Redis
    redis_ok = test_redis()
    results.append(("Redis Basic", redis_ok))
    
    # Test Redis avancé
    redis_advanced_ok = test_redis_advanced()
    results.append(("Redis Advanced", redis_advanced_ok))
    
    # Résumé
    print("\n" + "=" * 50)
    print("📊 RÉSUMÉ DES TESTS")
    print("=" * 50)
    
    all_ok = True
    for service, status in results:
        icon = "✅" if status else "❌"
        print(f"{icon} {service}: {'OK' if status else 'ÉCHEC'}")
        if not status:
            all_ok = False
    
    print("\n" + "=" * 50)
    if all_ok:
        print("🎉 TOUS LES TESTS SONT PASSÉS!")
        sys.exit(0)
    else:
        print("⚠️  CERTAINS TESTS ONT ÉCHOUÉ")
        sys.exit(1)

if __name__ == "__main__":
    main()
