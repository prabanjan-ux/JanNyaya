import os

from dotenv import load_dotenv

load_dotenv()


class Neo4jConfig:

    URI = os.getenv(
        "NEO4J_URI",
        "bolt://localhost:7687",
    )

    USERNAME = os.getenv(
        "NEO4J_USERNAME",
        "neo4j",
    )

    PASSWORD = os.getenv(
        "NEO4J_PASSWORD",
        "password",
    )

    DATABASE = os.getenv(
        "NEO4J_DATABASE",
        "neo4j",
    )