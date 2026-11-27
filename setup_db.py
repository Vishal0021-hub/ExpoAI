"""Interactive setup & migration script for local PostgreSQL database.

Usage:
    python setup_db.py
    python setup_db.py --password your_password
"""

import argparse
import os
import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))

import psycopg
from alembic import command
from alembic.config import Config


def main():
    parser = argparse.ArgumentParser(description="Setup local PostgreSQL for ExpoAI")
    parser.add_argument("--user", default="postgres", help="PostgreSQL user (default: postgres)")
    parser.add_argument("--password", default=None, help="PostgreSQL password")
    parser.add_argument("--host", default="localhost", help="PostgreSQL host (default: localhost)")
    parser.add_argument("--port", default="5432", help="PostgreSQL port (default: 5432)")
    parser.add_argument("--dbname", default="expoai", help="Database name (default: expoai)")
    args = parser.parse_args()

    print("\n" + "=" * 60)
    print("  ExpoAI — Local PostgreSQL Setup & Migration")
    print("=" * 60 + "\n")

    user = args.user
    host = args.host
    port = args.port
    dbname = args.dbname
    password = args.password

    if not password:
        try:
            import getpass
            password = getpass.getpass(f"Enter PostgreSQL password for user '{user}': ")
        except Exception:
            password = input(f"Enter PostgreSQL password for user '{user}': ")

    # 1. Test connection to the target database
    print(f"\n[*] Testing connection to PostgreSQL ({user}@{host}:{port}/{dbname})...")
    try:
        conn = psycopg.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            dbname=dbname,
            connect_timeout=5,
        )
        conn.close()
        print(f"    [+] Successfully connected to database '{dbname}'!")
    except Exception as e:
        err_msg = str(e).strip()
        print(f"    [-] Connection failed: {err_msg}")
        if "does not exist" in err_msg:
            print(f"\n[!] Database '{dbname}' was not found. Attempting to create it automatically...")
            try:
                mconn = psycopg.connect(
                    host=host, port=port, user=user, password=password, dbname="postgres", autocommit=True
                )
                with mconn.cursor() as cur:
                    cur.execute(f"CREATE DATABASE {dbname};")
                mconn.close()
                print(f"    [+] Successfully created database '{dbname}'!")
            except Exception as ce:
                print(f"    [-] Could not auto-create database: {ce}")
                print(f"    Please create it in pgAdmin 4 or verify your password and retry.\n")
                sys.exit(1)
        else:
            print(f"\n[!] Please verify your password and that PostgreSQL is running on port {port}.\n")
            sys.exit(1)

    # 2. Update .env file with PostgreSQL connection string
    db_url = f"postgresql+psycopg://{user}:{password}@{host}:{port}/{dbname}"
    env_path = PROJECT_ROOT / ".env"
    print(f"\n[*] Updating project .env configuration with PostgreSQL URL...")
    env_content = f"""# ExpoAI Local PostgreSQL Configuration
APP_ENV=development
LOG_LEVEL=INFO
DATABASE_URL={db_url}
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173,http://localhost
JWT_SECRET=expoai-super-secret-key-local-development-32chars
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440
"""
    env_path.write_text(env_content, encoding="utf-8")
    os.environ["DATABASE_URL"] = db_url
    print(f"    [+] Saved .env file successfully!")

    # 3. Run Alembic Migrations
    print(f"\n[*] Running Alembic database schema migrations ('upgrade head')...")
    try:
        alembic_cfg = Config(str(PROJECT_ROOT / "alembic.ini"))
        alembic_cfg.set_main_option("script_location", str(PROJECT_ROOT / "backend" / "alembic"))
        alembic_cfg.set_main_option("sqlalchemy.url", db_url)
        command.upgrade(alembic_cfg, "head")
        print(f"    [+] Database tables created successfully via Alembic!")
    except Exception as me:
        print(f"    [-] Migration error: {me}")
        sys.exit(1)

    # 4. Run Seed Script
    print(f"\n[*] Seeding database with historical commodity, freight, port, and user data...")
    try:
        from backend.app.database.seed import seed_all
        from backend.app.database.session import get_engine, get_session_factory

        engine = get_engine(db_url)
        session_factory = get_session_factory(engine)
        with session_factory() as session:
            stats = seed_all(session)
        print(f"    [+] Database seeded successfully!")
        print(f"        • Commodities:   {stats.get('commodities', 0)}")
        print(f"        • Price records: {stats.get('prices', 0)}")
        print(f"        • Freight proxy: {stats.get('freight', 0)}")
        print(f"        • Ports:         {stats.get('ports', 0)}")
        print(f"        • AI Metrics:    {stats.get('metrics', 0)}")
        print(f"        • Users:         {stats.get('users', 0)} (Captain Rajesh Sharma & Ananya Deshmukh)")
    except Exception as se:
        print(f"    [-] Seeding error: {se}")
        sys.exit(1)

    print("\n" + "=" * 60)
    print("  [SUCCESS] Local PostgreSQL setup complete!")
    print(f"  Database '{dbname}' is now active, migrated, and seeded.")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()
