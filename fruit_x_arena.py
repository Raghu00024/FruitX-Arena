import argparse
import os
from auth.database import DatabaseManager
from engine.game_engine import FruitXEngine


def main(argv=None):
    parser = argparse.ArgumentParser(description="FRUIT X ARENA ⚔️ launcher")
    parser.add_argument("--test", action="store_true", help="Run initialization in headless mode and exit")
    args = parser.parse_args(argv)

    project_root = os.path.dirname(os.path.abspath(__file__))
    database_path = os.path.join(project_root, "database", "game_data.db")

    db = DatabaseManager(database_path)
    db.initialize()

    engine = FruitXEngine(db, headless=args.test)
    engine.run()


if __name__ == "__main__":
    main()
