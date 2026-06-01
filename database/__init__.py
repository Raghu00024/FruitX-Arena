"""Database package helpers.

Provides a small helper to locate the schema file inside the database folder.
"""
import os


def get_schema_path():
	root = os.path.dirname(__file__)
	return os.path.join(root, "schema.sql")


__all__ = ["get_schema_path"]
