import redis
from backend.func.cons import *

#======== [ Redis ] ========

_redis_instance = None 

def get_redis():
    global _redis_instance
    if _redis_instance is None:
        pool = redis.ConnectionPool(
            host=REDIS_HOST,
            port=REDIS_PORT,
            db=0,
            username="dogAdmin",
            password=251107,
            decode_responses=True,
            max_connections=20 
        )
        _redis_instance = redis.Redis(connection_pool=pool)
        
        try:
            _redis_instance.ping()
            print("Redis 연결 성공")

        except Exception as e:
            print("Redis 연결 실패:", e)
            _redis_instance = None

    return _redis_instance



