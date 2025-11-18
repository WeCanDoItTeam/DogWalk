import streamlit as st
from streamlit_geolocation import streamlit_geolocation
import pandas as pd
import datetime as datetime
import folium
from streamlit_folium import st_folium

def dogtrail_window():
    st.title("메인화면")
    if 'locations' not in st.session_state:
        st.session_state.locations = []

    # 버튼 클릭 시에만 위치 요청
    if st.button("📡 내 위치 불러오기"):
        st.session_state["gps"] = streamlit_geolocation()

    location = st.session_state.get("gps", None)

    if location and location.get("latitude") is not None:
        user_lat = location['latitude']
        user_lon = location['longitude']
        st.success(f"현재 위치: {user_lat:.6f}, {user_lon:.6f}")
    else:
        st.info("아직 위치 정보가 없습니다. 위 버튼을 눌러 위치 권한을 허용하세요.")

    # 지도 생성
    map_center = [user_lat, user_lon] if location else [37.5665, 126.9780]  # 기본: 서울
    
    m = folium.Map(location=map_center, zoom_start=15)

    # 현재 위치 마커
    if location:
        folium.Marker(
            [user_lat, user_lon],
            popup="Your Current Location",
            icon=folium.Icon(color='blue')
        ).add_to(m)

    # 저장된 위치 마커
    for idx, loc in enumerate(st.session_state.locations):
        folium.Marker(
            [loc['latitude'], loc['longitude']],
            popup=f"Point {idx+1}<br>{loc['timestamp']}",
            icon=folium.Icon(color='red')
        ).add_to(m)

    m.add_child(folium.LatLngPopup())
    map_data = st_folium(m, width=700, height=500)

    # 현재 위치 저장
    if location and st.button("💾 현재 위치 저장"):
        st.session_state.locations.append({
            'latitude': user_lat,
            'longitude': user_lon,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'type': 'current_location'
        })
        st.success("저장 완료!")
        st.rerun()

    # 지도 클릭 저장
    if map_data and map_data.get("last_clicked"):
        lat = map_data["last_clicked"]["lat"]
        lng = map_data["last_clicked"]["lng"]
        st.write(f"선택한 위치: {lat:.6f}, {lng:.6f}")

        if st.button("💾 선택 위치 저장"):
            st.session_state.locations.append({
                'latitude': lat,
                'longitude': lng,
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'type': 'map_click'
            })
            st.rerun()

    # 저장 데이터 출력
    if st.session_state.locations:
        st.subheader(f"저장된 위치 ({len(st.session_state.locations)})")
        df = pd.DataFrame(st.session_state.locations)
        st.dataframe(df, use_container_width=True)

        csv = df.to_csv(index=False)
        st.download_button("📥 CSV 다운로드", csv, "gps_data.csv")

        if st.button("🗑️ 전체 삭제"):
            st.session_state.locations = []
            st.rerun()

    #로그아웃 기능
    if st.button("로그아웃", key="logout_button"):
        st.session_state.logged_in = False
        st.session_state.user_id = None
        st.session_state.dog_id = None
        st.session_state.page = 'login'
        st.rerun()