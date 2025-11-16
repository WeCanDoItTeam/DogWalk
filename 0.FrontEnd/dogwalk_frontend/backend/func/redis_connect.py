import redis
from cons import *

#======== [ Redis ] ========

try:
    # TODO 커넥션풀 만들기
    r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=0, decode_responses=True)
    
    r.ping()
    print("Redis 연결 성공")
except Exception as e:
    print("Redis 연결 실패 : ", e)