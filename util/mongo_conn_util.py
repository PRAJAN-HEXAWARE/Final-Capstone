from pymongo import MongoClient
from util.db_property_util import DBPropertyUtil


class MongoConnUtil:
    _client = None

    @staticmethod
    def get_database(config_path: str = DBPropertyUtil.DEFAULT_PATH):
        props = DBPropertyUtil.load_properties(config_path)
        if MongoConnUtil._client is None:
            MongoConnUtil._client = MongoClient(props["mongo.uri"])
        return MongoConnUtil._client[props["mongo.database"]]
