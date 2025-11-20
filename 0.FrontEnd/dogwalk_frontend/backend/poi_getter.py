from backend.func.cons import *
from backend.func.dataclass import *
from backend.func.openai_llm import *
from backend.func.redis_connect import *

#=========== [ POI 요청 메서드 ] =============

# 입력: 카테고리, 반경, 위치
# 출력: 카테고리 별 반경 내 모든 poi
poi_list = [POI_CULTURE, POI_EAT, POI_WALK, POI_HOSPITAL, POI_TRIP, POI_SERVICE, POI_SHOP]
def poi_placeview(data:POIPlaceViewRequest):
    # 카테고리 키 검증
    filtered_values: list[POIData] = []

    if data.category not in poi_list:
        print(f"[경고] 잘못된 카테고리: {data.category}")
        return POIData_List()

    try:
        r = get_redis()

        nearby = r.georadius(data.category + "_geo", data.user_pos.user_lon, data.user_pos.user_lat, data.radius, unit="km")
        if nearby:
            for key in nearby:
                raw = r.hgetall(key)
                if not raw: continue
                
                try:
                    poi = POIData(
                        category=raw.get("category"),
                        place_nm=raw.get("place_nm"),
                        latitude=float(raw.get("latitude")),
                        longitude=float(raw.get("longitude")),
                        land_address=raw.get("land_address", ""),
                        cours_dc=raw.get("cours_dc", ""),
                        poi_title=raw.get("poi_title", None)
                    )
                    filtered_values.append(poi)

                except Exception as e:
                    print(f"[에러] POIData 변환 실패: {key}, {e}")

    except redis.ConnectionError as e:
        print("Redis 서버 연결 실패:", e)

    except redis.TimeoutError as e:
        print("Redis 명령 수행 중 타임아웃 발생:", e)

    except Exception as e:
        print("Redis 처리 중 기타 예외:", e)

    return POIData_List(poi=filtered_values)
