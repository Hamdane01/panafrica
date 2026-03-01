import os
from logging.config import fileConfig

from sqlalchemy import engine_from_config, pool

from alembic import context

# Import Base and engine from your application
from app.utils.database import Base, engine

# Import all models to ensure they're registered with the metadata
from app.models.v1 import (
    permissions_category, permissions_groupe ,access_condition,
    access_condition_domain, action_history, billing_info,
    certificate, city, contact_message, country, country_currency_association,
    currency, diploma_type, document_to_provide, domain, education_level, fee,
    filiere, filiere_school_site_access_condition, filiere_school_site_session,
    gallery, gallery_website_image, interview, motif, nationality, notification,
    notification_setting, notification_setting_user, payment, permission, rating,
    request, role, role_permission, school, school_admin_registration, school_site,
    school_site_training_level, session, setting, student, student_certificate,
    student_document_provided, student_education_level, student_filiere,
    student_notification, student_session, training_level, user, user_notification,
    user_role, website_image, favorite_filter, information_request,student_response, template_letter,
    tag_template_letter, default_template_letter,legal_document

)

# this is the Alembic Config object, which provides
# access to the values within the .ini file in use.
config = context.config

# Interpret the config file for Python logging.
fileConfig(config.config_file_name)

# Set target metadata to the application's metadata
target_metadata = Base.metadata

# Get the database URL from the engine
database_url = str(engine.url)
config.set_main_option("sqlalchemy.url", database_url)

def run_migrations_offline():
    """Run migrations in 'offline' mode."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()

def run_migrations_online():
    """Run migrations in 'online' mode."""
    # Use the application's engine directly
    with engine.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()

# Execute the appropriate function based on the mode
if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()