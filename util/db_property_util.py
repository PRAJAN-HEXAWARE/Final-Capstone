import os
from typing import Dict


class DBPropertyUtil:
    DEFAULT_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "config", "db.properties")

    @staticmethod
    def load_properties(file_path: str = DEFAULT_PATH) -> Dict[str, str]:
        props: Dict[str, str] = {}
        with open(file_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                props[k.strip()] = v.strip()
        return props

    @staticmethod
    def get_connection_string(file_path: str = DEFAULT_PATH) -> str:
        p = DBPropertyUtil.load_properties(file_path)
        return (
        f"DRIVER={{{p['db.driver']}}};"
        f"SERVER={p['db.server']};"
        f"DATABASE={p['db.database']};"
        f"Trusted_Connection=yes;"
        f"TrustServerCertificate=yes;"
    )
