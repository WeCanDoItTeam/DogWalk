import streamlit as st
import folium
from folium.plugins import MarkerCluster
from streamlit_folium import st_folium  # 상단으로 이동: streamlit-folium 설치 필수 (pip install streamlit-folium)
from streamlit_geolocation import streamlit_geolocation
from datetime import datetime
from folium import CustomIcon
from utils.menu import change_page_button
import sys
import os


# 현재 파일 기준으로 상위(부모) 디렉터리 경로를 얻은 뒤, backend 하위 폴더를 붙임
parent_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.append(parent_dir)
from backend.main import api_poi_placeview  # backend/main.py에서 함수 import 가정
from backend.func.dataclass import POIPlaceViewRequest, UserPosData, POIData, POIData_List  # dataclass.py에서 import

from typing import List
import math  # 거리 계산용 (필요시)

def map_poi_window():
    # Streamlit 앱 시작
    st.markdown("""
        <h2 style='text-align: center;'>
            🐶 플레이스 지도 🐾
        </h2>
        """, unsafe_allow_html=True)

    # 사용자 입력 섹션
    st.sidebar.header("검색 조건")
    # category = st.sidebar.selectbox("카테고리", ["walk", "culture", "eat", "hospital", "trip", "service", "shop"])  # dataclass.py에 맞춤
    # radius = st.sidebar.number_input("탐색 반경 (km)", min_value=0.1, max_value=10.0, value=3.0, step=1.0)
    user_lat, user_lon = 0.0, 0.0

    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    ICON_PATH = os.path.join(BASE_DIR, "..", "assets", "icons8-marker.apng")

    custom_icon = CustomIcon(
        icon_image=ICON_PATH,
        icon_size=(32, 32)
    )

    location_loaded = False
    # side_bar = False
    location= {}
    location2 = {}
    # === 1. 위치 정보 초기화 ===
    if "locations" not in st.session_state:
        st.session_state.locations = []
    else:
        location_loaded = True if st.session_state.locations else False

    # === 2. Geolocation 컴포넌트 호출 ===
    st.sidebar.markdown("### 📍 위치 정보")
    if not location_loaded:
        if st.button("내 위치 불러오기", type="primary"):
            # with st.spinner("위치 정보를 가져오는 중..."):
            location = streamlit_geolocation()  # 여기서 브라우저 GPS 요청
            # print("가져온 위치 정보(location) 버튼 클릭 후:", location)
            if location and location.get("latitude") and location.get("longitude"):
                # print("가져온 위치 정보(location):", location)
                st.session_state.locations.append({
                    "user_lat": location["latitude"],
                    "user_lon": location["longitude"]
                    # "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                })
                location_loaded = True
                # print("가져온 위치(st.session_state.locations):", st.session_state.locations)
                st.rerun()
            else:
                st.sidebar.error("위치를 가져오지 못했습니다. 위치 권한을 확인해주세요.")
        st.info("**내 위치 불러오기** 버튼을 눌러주세요.")
        map_container = st.empty()  # 컨테이너로 감싸서 안정화
        map_container.empty()
        m = folium.Map(location=[37.5665, 126.9780], zoom_start=16)
        with map_container.container():
            st_folium(m, use_container_width=True, height=500, returned_objects=[], key="basic_map")
        change_page_button()
        st.stop()        # ← 여기서 멈춤 → 아래 코드는 절대 실행되지 않음
    # location_rs = st.session_state.get("locations", [])
    if st.session_state.get('locations'):
        location2 = st.session_state.locations[-1]

    # 현재 위치 표시
    # location = st.session_state.locations
    print("세션 위치(location):", location2)
    # print("location[user_lat]:", location["user_lat"])
    # print("location[user_lon]:", location["user_lon"])
    if location2:
        user_lat = location2["user_lat"]
        user_lon = location2["user_lon"]
        # st.sidebar.markdown("### 현재 위치")
        st.sidebar.success(f"{user_lat:.6f}\n{user_lon:.6f}")
        # st.button
    # if not side_bar:
    #     st.info(">> 버튼을 눌러 메뉴에서 검색해주세요.")
    
    # 1) 현재 위치 확보 전
    if (location2):
        # st.sidebar.info("현재 위치가 확인되면 검색 기능이 활성화됩니다.")
    # else:
        col1, col2 = st.columns(2)

        with col1:
            category_options = {
                "산책": "walk",
                "문화": "culture",
                "식당": "eat",
                "병원": "hospital",
                "여행": "trip",
                "미용": "service",
                "동물샵": "shop"
            }
            category_korean = st.selectbox(
                "카테고리", category_options.keys()
            )
            category = category_options[category_korean]

        with col2:
            radius = st.number_input(
                "탐색 반경 (km)",
                min_value=0.1,
                max_value=10.0,
                value=3.0,
                step=1.0
            )
        st.markdown("""
            <style>
                [data-testid="column"] {
                    width: calc(50% - 2rem) !important;
                    flex: 1 1 calc(50% - 2rem) !important;
                    min-width: 100px !important;   /* 너무 좁아지는 것 방지 */
                }
                [data-testid="column"]:nth-child(1) {
                    margin-right: 1rem !important;
                }
            </style>
            """, unsafe_allow_html=True)
        # category = st.selectbox("카테고리", ["walk", "culture", "eat", "hospital", "trip", "service", "shop"])  # dataclass.py에 맞춤
        # radius = st.number_input("탐색 반경 (km)", min_value=0.1, max_value=10.0, value=3.0, step=1.0)
        # 2) 현재 위치 확보 후
        # 검색 버튼
        if (user_lat and user_lon):
            m = folium.Map(location=[user_lat, user_lon], zoom_start=15)
            marker_cluster = MarkerCluster().add_to(m)

            user_pos = UserPosData(user_lat=user_lat, user_lon=user_lon)
            request_data = POIPlaceViewRequest(category=category, radius=radius, user_pos=user_pos)
            
            with st.spinner("POI 데이터를 불러오는 중..."):
                result = api_poi_placeview(request_data)
            
            if result and hasattr(result, 'poi') and result.poi:
                for poi in result.poi:
                    # 팝업 정보
                    popup_text = f"""
                    <b>{poi.place_nm}</b><br>
                    주소: {poi.land_address}<br>
                    {f"경로: {poi.cours_dc}<br>" if poi.cours_dc else ""}{f"제목: {poi.poi_title}" if poi.poi_title else ""}
                    """
                    
                    # 마커 색상: 카테고리에 따라 동적
                    color_map = {
                        'walk': 'blue',
                        'eat': 'red',
                        'culture': 'green',
                        'hospital': 'orange',
                        'trip': 'purple',
                        'service': 'darkblue',
                        'shop': 'pink'
                    }
                    icon_color = color_map.get(poi.category, 'gray')
                    
                    # 마커 추가 (클러스터링)
                    folium.Marker(
                        location=[poi.latitude, poi.longitude],
                        popup=folium.Popup(popup_text, max_width=300),sssssssss
                        tooltip=poi.place_nm,
                        icon=folium.Icon(color=icon_color, icon='paw', prefix='fa')
                    ).add_to(marker_cluster)
                
                # 사용자 위치 마커 (강아지)
                folium.Marker(
                    location=[user_lat, user_lon],
                    radius=10,
                    tooltip="사용자 위치",
                    icon=custom_icon
                ).add_to(m)
        else:
            m = folium.Map(location=[37.5665, 126.9780], zoom_start=16)
        map_container = st.empty()  # 컨테이너로 감싸서 안정화
        map_container.empty()
        with map_container.container():
            st_folium(m, use_container_width=True, height=500, returned_objects=[],key="main_map2")
                
        # if st.sidebar.button("POI 검색"):
        #     # 요청 데이터 생성
        #     user_pos = UserPosData(user_lat=user_lat, user_lon=user_lon)
        #     request_data = POIPlaceViewRequest(category=category, radius=radius, user_pos=user_pos)
            
        #     # API 호출
        #     with st.spinner("POI 데이터를 불러오는 중..."):
        #         result = api_poi_placeview(request_data)
            
        if not(result and hasattr(result, 'poi') and result.poi):
        #         # 지도 생성 (사용자 위치 중심)
        #         m = folium.Map(location=[user_lat, user_lon], zoom_start=15)
        #         marker_cluster = MarkerCluster().add_to(m)
                
        #         # POI 데이터로 마커 추가
        #         for poi in result.poi:
        #             # 팝업 정보
        #             popup_text = f"""
        #             <b>{poi.place_nm}</b><br>
        #             주소: {poi.land_address}<br>
        #             {f"경로: {poi.cours_dc}<br>" if poi.cours_dc else ""}{f"제목: {poi.poi_title}" if poi.poi_title else ""}
        #             """
                    
        #             # 마커 색상: 카테고리에 따라 동적
        #             color_map = {
        #                 'walk': 'blue',
        #                 'eat': 'red',
        #                 'culture': 'green',
        #                 'hospital': 'orange',
        #                 'trip': 'purple',
        #                 'service': 'darkblue',
        #                 'shop': 'pink'
        #             }
        #             icon_color = color_map.get(poi.category, 'gray')
                    
        #             # 마커 추가 (클러스터링)
        #             folium.Marker(
        #                 location=[poi.latitude, poi.longitude],
        #                 popup=folium.Popup(popup_text, max_width=300),
        #                 tooltip=poi.place_nm,
        #                 icon=folium.Icon(color=icon_color, icon='info-sign')
        #             ).add_to(marker_cluster)
                
        #         # 사용자 위치 마커 (강아지)
        #         folium.Marker(
        #             location=[user_lat, user_lon],
        #             radius=10,
        #             tooltip="사용자 위치",
        #             icon=custom_icon
        #         ).add_to(m)
                
        #         # 지도 표시: 빈 컨테이너로 동적 업데이트 (재렌더링 안정화)
        #         #st.subheader("개이버 플레이스 지도")
        #         map_container.empty()  # 컨테이너로 감싸서 안정화
        #         with map_container.container():
        #             st_folium(m, width=700, height=500, returned_objects=[],key="main_map")
                
            # else:
            st.warning("검색 결과가 없습니다. 조건을 변경해 보세요.")

    # 참고: 브라우저 위치 자동 사용 시, 아래 JavaScript 컴포넌트 추가 가능
    # st.components.v1.html("""
    # <script>
    # if (navigator.geolocation) {
    #   navigator.geolocation.getCurrentPosition(function(position) {
    #     // 위치를 Streamlit에 전달하는 로직 (e.g., st.session_state 업데이트)
    #   });
    # }
    # </script>
    # """, height=0)

if __name__ == "__main__":
    map_poi_window()
