from logging.config import fileConfig
import sys
from pathlib import Path
import importlib

from alembic import context
from sqlalchemy import engine_from_config, pool

backend_root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(backend_root))
sys.path.insert(0,str(backend_root.parent))

get_session_module=importlib.import_module("BackEndApis.FastApi"+chr(39)+"s.get_session")
orm_module=importlib.import_module("BackEndApis.FastApi"+chr(39)+"s.APIS.Orms.Users")
app_engine=get_session_module.engine
Base=orm_module.Base

config=context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata=Base.metadata


def run_migrations_offline():
    context.configure(
        url=str(app_engine.url),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle":"named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    with app_engine.connect() as connection:
        context.configure(connection=connection,target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
