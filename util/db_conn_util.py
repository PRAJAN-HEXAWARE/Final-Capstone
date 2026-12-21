import pyodbc
from util.db_property_util import DBPropertyUtil


class DBConnUtil:
    _connection = None

    @staticmethod
    def get_connection(config_path: str = DBPropertyUtil.DEFAULT_PATH):
        if DBConnUtil._connection is None:
            conn_str = DBPropertyUtil.get_connection_string(config_path)
            DBConnUtil._connection = pyodbc.connect(conn_str, autocommit=False)
        return DBConnUtil._connection

    @staticmethod
    def close_connection():
        if DBConnUtil._connection is not None:
            DBConnUtil._connection.close()
            DBConnUtil._connection = None
