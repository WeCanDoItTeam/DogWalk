import streamlit as st
from streamlit_geolocation import streamlit_geolocation
from streamlit_folium import st_folium
import folium
from folium.plugins import MarkerCluster
import osmnx as ox
import networkx as nx
from datetime import datetime, date
from backend.main import *
from backend.func.dataclass import *
from backend.func.cons import *
from backend.func.redis_connect import *
from dbmanager import get_connection

@st.cache_resource(ttl=3600)
def get_walk_graph(lat, lon, dist=1500):
    # network_type='walk': 도보 경로만
    return ox.graph_from_point((lat, lon), dist=dist, network_type='walk')

def get_dog_info():
    """st.session_state.dog_id와 일치하는 강아지 정보를 가져오는 함수"""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("""SELECT d.birthdate, c.code_nm as breed, d.gender, d.weight 
                       FROM dogs d
                       LEFT JOIN comm_code c ON d.breed = c.code_id
                       WHERE d.dog_id = %s""",
                       (st.session_state.dog_id,))
        result = cursor.fetchone()
        if result:
            birthdate = result["birthdate"]
            age = (date.today().year - birthdate.year) * 12 + (date.today().month - birthdate.month)
            breed = result["breed"]
            gender = result["gender"]
            weight = float(result["weight"])
            return age, breed, gender, weight
        else:
            st.error("강아지 정보를 찾을 수 없습니다.")
            return None
    except Exception as e:
        st.error(f"데이터베이스 오류: {e}")
        return None
    finally:
        cursor.close()
        conn.close()

def dogtrail_window():
    st.title("반려견 산책로 추천")   
    
    # 세션 초기화
    if 'locations' not in st.session_state: st.session_state.locations = [] # 리스트 안 딕셔너리 형태
    if 'selected_poi_idx' not in st.session_state: st.session_state.selected_poi_idx = None # int
    if 'last_gps_data' not in st.session_state: st.session_state.last_gps_data = None # 튜플 (lat, lon)
    
    # API 결과 캐싱용 세션 상태
    if 'cached_poi_result' not in st.session_state:
        st.session_state.cached_poi_result = None
    if 'cached_gps_for_api' not in st.session_state:
        st.session_state.cached_gps_for_api = None   
         
    # 1. GPS 데이터 수신
    st.info("아래 버튼을 눌러 위치 권한을 허용해주세요.")
    gps_data = streamlit_geolocation()
    
    # 서울 시청을 중심으로 기본 지도만 먼저 보여주기
    if not (gps_data and gps_data.get("latitude")):
        default_m = folium.Map(location=[37.5665, 126.9780], zoom_start=16)
        st_folium(default_m, width=700, height=500, returned_objects=[])
        return

    if gps_data and gps_data.get("latitude"):
        user_lat = gps_data["latitude"]
        user_lon = gps_data["longitude"]
        default_m = folium.Map(location=[user_lat, user_lon], zoom_start=16)
        st_folium(default_m, width=700, height=500, returned_objects=[])
        
        # GPS 로그 저장 로직 (geolocation 버튼 누를 때마다 기록)
        current_gps = (user_lat, user_lon)
        if st.session_state.last_gps_data != current_gps:
            st.session_state.locations.append({
                "user_lat": user_lat, "user_lon": user_lon, 
                "time_stamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })
            st.session_state.last_gps_data = current_gps
        
        # 2. API 호출 및 POI 확보
        dog_details = get_dog_info()
        
        if dog_details:
            dog_info = DogInfoData(age=dog_details[0], breed=dog_details[1], gender=dog_details[2], weight=dog_details[3])
            user_pos = UserPosData(user_lat=user_lat, user_lon=user_lon)
            
            if st.session_state.cached_gps_for_api != current_gps or st.session_state.cached_poi_result is None:
                with st.spinner("주변 산책로를 검색 중입니다..."):
                    result = api_course_recommend(CourseRcommendRequest(dog_info=dog_info, user_pos=user_pos))
                    st.session_state.cached_poi_result = result
                    st.session_state.cached_gps_for_api = current_gps
            else:
                result = st.session_state.cached_poi_result
            
            poi_coordinates = [[p.latitude, p.longitude] for p in result.poi] if result.poi else []

            # 3. POI 선택 UI
            st.subheader("🎯 추천 산책로 선택")
            cols = st.columns(3)
            for idx, poi in enumerate(result.poi):
                if cols[idx].button(f"📍 {poi.place_nm}", key=f"poi_{idx}", use_container_width=True):
                    st.session_state.selected_poi_idx = idx
                    st.rerun()

            # 4. 지도 생성 (기본값)
            m = folium.Map(location=[user_lat, user_lon], zoom_start=16)
            folium.CircleMarker([user_lat, user_lon], radius=10, color='red', fill=True, fill_color='red', popup="현위치").add_to(m)

            # POI 마커 표시
            for idx, coords in enumerate(poi_coordinates):
                popup_text = f"""
                    <b>{result.poi.place_nm}</b><br>
                    주소: {result.poi.land_address}<br>
                    {f"경로: {result.poi.cours_dc}<br>" if result.poi.cours_dc else ""}{f"제목: {result.poi.poi_title}" if result.poi.poi_title else ""}
                    """
                icon_color = 'yellow' if st.session_state.selected_poi_idx == idx else 'blue'
                folium.Marker(
                    location=coords,
                    popup=folium.Popup(popup_text, max_width=300),
                    icon=folium.Icon(color=icon_color, icon='info sign')
                ).add_to(m)

            # 5. 경로 탐색 및 그리기
            if st.session_state.selected_poi_idx is not None:
                dest_lat, dest_lon = poi_coordinates[st.session_state.selected_poi_idx]
                
                with st.spinner("최적 산책 경로를 계산 중입니다..."):
                    try:
                        # 그래프 로드 (캐싱된 함수 사용)
                        G = get_walk_graph(user_lat, user_lon)
                        
                        # 노드 찾기
                        orig_node = ox.nearest_nodes(G, user_lon, user_lat)
                        dest_node = ox.nearest_nodes(G, dest_lon, dest_lat)
                        
                        # 경로 계산 (Dijkstra)
                        route = nx.shortest_path(G, orig_node, dest_node, weight='length')
                        
                        # 노드 ID 리스트를 위경도 좌표 리스트로 변환
                        route_coords = [(G.nodes[node]['y'], G.nodes[node]['x']) for node in route]
                        
                        # [버그 수정] AttributeError 방지를 위한 직접 계산
                        route_length = 0
                        for u, v in zip(route[:-1], route[1:]):
                            edge_data = G.get_edge_data(u, v)
                            length = min([d.get('length', 0) for d in edge_data.values()])
                            route_length += length
                        
                        # 경로 그리기
                        folium.PolyLine(
                            locations=route_coords,
                            color='blue', weight=5, opacity=0.7,
                            tooltip=f"거리: {route_length/1000:.2f}km"
                        ).add_to(m)
                        
                        # [UX 개선] 경로 전체가 보이도록 지도 영역 자동 맞춤 (Fit Bounds)
                        sw = [min(lat for lat, lon in route_coords), min(lon for lat, lon in route_coords)]
                        ne = [max(lat for lat, lon in route_coords), max(lon for lat, lon in route_coords)]
                        m.fit_bounds([sw, ne])
                        
                        st.success(f"🐾 예상 거리: {route_length/1000:.2f}km (약 {int(route_length/80)}분 소요)")
                        
                    except Exception as e:
                        st.error(f"경로를 찾을 수 없습니다: {e}")

            # 지도 출력 ==> returned_objects=[]: 지도 조작 시 리렌더링(화면 깜빡임/딜레이) 방지
            st_folium(m, width=700, height=500, returned_objects=[])