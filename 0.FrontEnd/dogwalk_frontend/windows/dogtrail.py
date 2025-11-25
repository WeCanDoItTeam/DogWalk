import streamlit as st
from streamlit_geolocation import streamlit_geolocation
from streamlit_folium import st_folium
import folium
from folium import CustomIcon
from folium import Element
import os
import osmnx as ox
import networkx as nx
from datetime import datetime, date
from backend.main import *
from backend.func.dataclass import *
from backend.func.cons import *
from backend.func.redis_connect import *
from dbmanager import get_connection

# [최적화] 그래프 캐싱 (네트워크 비용 절감)
@st.cache_resource(ttl=3600, show_spinner="주변 도보 경로 정보를 불러오는 중...")
def get_walk_graph(lat, lon, dist=1500):
    # network_type='walk'로 도보 경로만 가져옴
    return ox.graph_from_point((lat, lon), dist=dist, network_type='walk')

def get_dog_info():
    print("st.session_state.dog_id",st.session_state.dog_id)
    """st.session_state.dog_id와 일치하는 강아지 정보를 가져오는 함수"""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("""SELECT d.birthdate, c.code_nm as breed, d.gender, d.weight 
                       FROM dogs d
                       LEFT JOIN comm_code c ON d.breed = c.code_id and code_cd='breed'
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
    st.markdown("<h2 style='text-align: center;'>반려견 산책로 추천</h1>", unsafe_allow_html=True)
    
    # 세션 상태 초기화
    if 'locations' not in st.session_state: st.session_state.locations = [] 
    if 'selected_poi_idx' not in st.session_state: st.session_state.selected_poi_idx = None 
    if 'selected_sample_poi_idx' not in st.session_state: st.session_state.selected_sample_poi_idx = None
    if 'walk_start_finish_time' not in st.session_state: st.session_state.walk_start_finish_time = [] 
    if 'is_walking' not in st.session_state: st.session_state.is_walking = False # 산책 상태 플래그
    
    # API 캐싱용 상태
    if 'cached_poi_result' not in st.session_state: st.session_state.cached_poi_result = None
    if 'cached_gps_for_api' not in st.session_state: st.session_state.cached_gps_for_api = None   
    if 'selected_sample_location' not in st.session_state: st.session_state.selected_sample_location = None
    if 'use_sample_location' not in st.session_state: st.session_state.use_sample_location = False

    st.markdown("<h6 style='text-align: center;'>산책 시작/종료 시 버튼을 눌러 기록해주세요</h6>", unsafe_allow_html=True)

    col1, col2 = st.columns([1, 1])
    # 산책 시작/종료 버튼
    with col1:
        if not st.session_state.is_walking:
            if st.button("🏃 산책 시작", type="primary", use_container_width=True):
                st.session_state.is_walking = True
                start_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                st.session_state.walk_start_finish_time.append({
                    "start_time": start_time,
                    "finish_time": None
                })
                st.success(f"산책을 시작합니다! ({start_time})")
                st.rerun()
        else:
            st.info("산책 중입니다... 🐾")
            if st.button("🛑 산책 종료", type="secondary", use_container_width=True):
                st.session_state.is_walking = False
                finish_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                if st.session_state.walk_start_finish_time:
                    st.session_state.walk_start_finish_time[-1]["finish_time"] = finish_time
                st.success(f"산책을 종료합니다! ({finish_time})")
                st.rerun()

    # GPS 정보 수집
    with col2:
        gps_data = streamlit_geolocation()
        
        if gps_data and gps_data.get("latitude"):
            new_lat = gps_data["latitude"]
            new_lon = gps_data["longitude"]
            
            # 기존 위치와 다르거나, 위치 정보가 아예 없을 때 저장
            current_gps = (new_lat, new_lon)
            last_saved_gps = None
            if st.session_state.locations:
                last_loc = st.session_state.locations[-1]
                last_saved_gps = (last_loc['user_lat'], last_loc['user_lon'])
            
            # 위치가 변경되었을 때만 업데이트
            if current_gps != last_saved_gps:
                st.session_state.locations.append({
                    "user_lat": new_lat, 
                    "user_lon": new_lon, 
                })
                st.session_state.use_sample_location = False
                st.rerun()

    st.warning("현재 위치 중심의 산책로를 보려면 위 GPS 버튼을 눌러 위치 권한을 허용해주세요.")
    st.markdown("---")
    
    user_lat = None
    user_lon = None

    # 세션에 저장된 최신 위치 가져오기
    if st.session_state.locations:
        last_loc = st.session_state.locations[-1]
        user_lat = last_loc['user_lat']
        user_lon = last_loc['user_lon']

    # 현위치 정보가 저장 안되어있을 경우
    if not st.session_state.locations or st.session_state.use_sample_location:

        # 샘플 위치
        sample_locations = {
            "청량리동": (37.59094571331159, 127.04619665151604),
            "합정동": (37.54899580614449, 126.91426443292971),
            "봉원동": (37.56832355360488, 126.94733420432392)
        }

        st.markdown("###### 위치 선택")

        cols = st.columns(3)
        for idx, (location_name, coords) in enumerate(sample_locations.items()):
            button_type = "primary" if st.session_state.selected_sample_poi_idx == idx else "secondary"
            if cols[idx].button(f"🚩 {location_name}", key=f"sample_location_{idx}", type=button_type, use_container_width=True):
                st.session_state.selected_sample_location = coords
                st.session_state.use_sample_location = True
                st.session_state.locations.append({
                    "user_lat" : coords[0],
                    "user_lon" : coords[1]
                })
                st.session_state.selected_sample_poi_idx = idx
                st.session_state.selected_poi_idx = 0
                st.rerun()
                
        # 위치 데이터가 없으면 서울 시청을 중심으로 한 지도를 일단 먼저 보여줘라
        if st.session_state.selected_sample_location is None:        
            default_m = folium.Map(location=[37.5665, 126.9780], zoom_start=16, zoom_control=False) # 서울 시청
            st_folium(default_m, width=700, height=500, returned_objects=[])
            return
        else:
            user_lat, user_lon = st.session_state.selected_sample_location

    # 위치 데이터 확보
    current_gps = (user_lat, user_lon)
    
    # 강아지 정보 및 API 호출
    dog_details = get_dog_info()
    
    if dog_details:
        dog_info = DogInfoData(age=dog_details[0], breed=dog_details[1], gender=dog_details[2], weight=dog_details[3])
        user_pos = UserPosData(user_lat=user_lat, user_lon=user_lon)
        
        # API 호출 (캐싱 적용)
        if st.session_state.cached_gps_for_api != current_gps or st.session_state.cached_poi_result is None:
            with st.spinner("산책로를 불러오는 중입니다. 잠시만 기다려주세요!"):
                result = api_course_recommend(CourseRcommendRequest(dog_info=dog_info, user_pos=user_pos))
                st.session_state.cached_poi_result = result
                st.session_state.cached_gps_for_api = current_gps
        else:
            result = st.session_state.cached_poi_result
        
        poi_coordinates = [[p.latitude, p.longitude] for p in result.poi] if result.poi else []

        # POI 선택 버튼 UI
        st.markdown("###### 추천 산책로 선택")

        # CSS 스타일 추가
        st.markdown("""
        <style>
            /* 선택된 버튼 스타일 */
            div[data-testid="column"] button[kind="secondary"] {
            border: 3px solid red !important;
            background-color: #ffe6e6 !important;
            }
        </style>
        """, unsafe_allow_html=True)

        cols = st.columns(3)
        for idx, poi in enumerate(result.poi):
            button_type = "primary" if st.session_state.selected_poi_idx == idx else "secondary"
            
            if cols[idx].button(f"📍 {poi.place_nm}", key=f"poi_{idx}", type=button_type, use_container_width=True):
                st.session_state.selected_poi_idx = idx
                st.rerun()
                    
        # 지도 생성 (기본값: 유저 위치 중심)
        BASE_DIR = os.path.dirname(os.path.abspath(__file__))
        ICON_PATH = os.path.join(BASE_DIR, "..", "assets", "icons8-marker.apng")
        
        custom_icon = CustomIcon(
        icon_image=ICON_PATH,
        icon_size=(32, 32)
        )
        
        m = folium.Map(location=current_gps, zoom_start=16, zoom_control=False)
        folium.Marker(
            location=current_gps,
            radius=10,
            tooltip="현위치",
            icon=custom_icon
        ).add_to(m)
        
        # POI 마커 표시
        for idx, coords in enumerate(poi_coordinates):
            popup_text = f"""
                <b>{result.poi[idx].place_nm}</b><br>
                주소: {result.poi[idx].land_address}<br>
                {f"경로: {result.poi[idx].cours_dc}<br>" if result.poi[idx].cours_dc else ""}
                """
            icon_color = 'yellow' if st.session_state.selected_poi_idx == idx else 'blue'
            folium.Marker(
                location=coords,
                popup=folium.Popup(popup_text, max_width=300),
                icon=folium.Icon(color=icon_color, icon='info-sign')
            ).add_to(m)
            
        # 경로 탐색 및 그리기
        if st.session_state.selected_poi_idx is not None:
            dest_lat, dest_lon = poi_coordinates[st.session_state.selected_poi_idx]
    
            try:
                G = get_walk_graph(user_lat, user_lon)
                
                orig_node = ox.nearest_nodes(G, user_lon, user_lat)
                dest_node = ox.nearest_nodes(G, dest_lon, dest_lat)
                
                route = nx.shortest_path(G, orig_node, dest_node, weight='length')
                
                route_coords = [(G.nodes[node]['y'], G.nodes[node]['x']) for node in route]
                    
                route_length = 0
                for u, v in zip(route[:-1], route[1:]):
                    edge_data = G.get_edge_data(u, v)
                    length = min([d.get('length', 0) for d in edge_data.values()])
                    route_length += length
                
                folium.PolyLine(
                    locations=route_coords,
                    color='blue', weight=5, opacity=0.7,
                    tooltip=f"거리: {route_length/1000:.2f}km"
                ).add_to(m)
                
                sw = [min(lat for lat, lon in route_coords), min(lon for lat, lon in route_coords)]
                ne = [max(lat for lat, lon in route_coords), max(lon for lat, lon in route_coords)]
                m.fit_bounds([sw, ne])

                # 지도 위에 거리 정보 표시 (HTML 박스)
                distance_km = route_length / 1000
                estimated_time = int(route_length / 80)

                distance_html = f"""
                <div style="position: fixed; 
                            top: 10px; 
                            left: 50%; 
                            transform: translateX(-50%);
                            width: auto;
                            padding: 10px 20px;
                            background-color: rgba(255, 255, 255, 0.95);
                            border: 2px solid #FF0000;
                            border-radius: 10px;
                            box-shadow: 0 4px 6px rgba(0,0,0,0.3);
                            z-index: 9999;
                            text-align: center;
                            font-family: Arial, sans-serif;">
                    <div style="font-size: 16px; font-weight: bold; color: #333; margin-bottom: 5px;">
                        🐾 예상 산책 정보
                    </div>
                    <div style="font-size: 14px; color: #333;">
                        <span style="font-weight: bold;">거리:</span> {distance_km:.2f}km<br>
                        <span style="font-weight: bold;">소요시간:</span> 약 {estimated_time}분
                    </div>
                </div>
                """

                # HTML을 지도에 추가
                m.get_root().html.add_child(Element(distance_html))
                
            except Exception as e:
                st.error(f"경로를 찾을 수 없습니다: {e}")

        # 지도 출력
        st_folium(m, width=700, height=500, returned_objects=[])

    st.markdown("---")
    if st.button("산책 일지", key="walktime", type="primary", use_container_width=True):
        st.session_state.page = 'walkstats'
        st.rerun()