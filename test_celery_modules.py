#!/usr/bin/env python3
"""Test de tous les modules Celery"""

modules_to_test = [
    'celery',
    'celery.schedules',
    'celery.schedules.crontab',
    'celery.beat',
    'celery.bin.celery',
    'celery.worker',
    'celery.app',
    'celery.backends',
    'kombu',
    'billiard',
    'vine'
]

print("Test des modules Celery...")
failed = []

for module in modules_to_test:
    try:
        __import__(module)
        print(f"✓ {module}")
    except Exception as e:
        print(f"✗ {module}: {e}")
        failed.append(module)

if failed:
    print(f"\nModules échoués: {len(failed)}")
    for module in failed:
        print(f"  - {module}")
    print("\nInstallation:")
    print("  pip install --force-reinstall celery[redis]")
else:
    print("\nTous les modules OK")
