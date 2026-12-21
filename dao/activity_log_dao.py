from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
from util.mongo_conn_util import MongoConnUtil


class ActivityLogDAO:
    """MongoDB activity log DAO (Python Track requirement)."""

    def __init__(self, collection_name: str = "activity_log", db=None):
        self._db = db if db is not None else MongoConnUtil.get_database()
        self._collection = self._db[collection_name]

    def log_operation(self, operation_name: str, record_id: Any, performed_by: str,
                      details: Dict[str, Any]) -> str:
        doc = {
            "operation_name": operation_name,
            "record_id": str(record_id),
            "performed_by": performed_by,
            "timestamp": datetime.now(timezone.utc),
            "details": details,
        }
        result = self._collection.insert_one(doc)
        return str(result.inserted_id)

    def find_by_record_id(self, record_id: Any) -> List[Dict[str, Any]]:
        return list(self._collection.find({"record_id": str(record_id)}).sort("timestamp", -1))

    def find_by_date_range(self, start_dt: datetime, end_dt: datetime) -> List[Dict[str, Any]]:
        return list(
            self._collection.find({"timestamp": {"$gte": start_dt, "$lte": end_dt}}).sort("timestamp", -1)
        )

    def count_by_operation(self) -> List[Dict[str, Any]]:
        pipeline = [
            {"$group": {"_id": "$operation_name", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}},
        ]
        return list(self._collection.aggregate(pipeline))
