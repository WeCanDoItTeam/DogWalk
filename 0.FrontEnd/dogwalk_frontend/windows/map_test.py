# 도보 경로 안정화
# 경로 그리는 타겟 마커 메서드화 (출발, 도착)
# 사용자 고정 마커 추가, 실시간 마커(현재 있음)
# 아이콘 이미지, 팝업 글귀 및 UI 기능 추가
# 전체 모듈화

import streamlit as st
from streamlit.components.v1 import html
import json

st.set_page_config(page_title="실시간 위치 + 도보 최단 경로", layout="wide")
st.title("실시간 위치 추적 지도 + 고정 마커 + 도보 경로")

# Python에서 고정 마커 정보
fixed_markers = [
    {"lat": 37.5670, "lon": 126.9770, "iconUrl": "https://cdn-icons-png.flaticon.com/512/25/25694.png", "popup": "고정 마커 1"},
    {"lat": 37.5655, "lon": 126.9760, "iconUrl": "https://cdn-icons-png.flaticon.com/512/25/25694.png", "popup": "고정 마커 2"}
]

# JSON으로 변환
fixed_markers_json = json.dumps(fixed_markers)

# Leaflet + JS 코드
leaflet_code = f"""
<div id="map" style="width: 100%; height: 500px;"></div>
<div id="coords" style="margin-top: 10px; font-weight: bold;">위치: 가져오는 중...</div>

<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>

<script>
var map = L.map('map').setView([37.5665, 126.9780], 16);
L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
    attribution: '&copy; OpenStreetMap contributors'
}}).addTo(map);

// Python에서 전달한 고정 마커 정보
var fixedMarkers = {fixed_markers_json};

// 각 마커 객체에 routeLine 속성 추가
fixedMarkers.forEach(function(marker) {{
    var icon = L.icon({{iconUrl: marker.iconUrl, iconSize: [30, 30]}});
    marker.leafletMarker = L.marker([marker.lat, marker.lon], {{icon: icon}}).addTo(map)
                            .bindPopup(marker.popup);
    marker.routeLine = null;  // 경로 선 초기화
}});

// 실시간 이동 마커
var userMarker = L.marker([37.5665, 126.9780], {{
    icon: L.icon({{
        iconUrl: 'https://cdn-icons-png.flaticon.com/512/684/684908.png',
        iconSize: [30, 30]
    }})
}}).addTo(map);

var firstMove = true;

// OSRM 도보 경로 가져오기 함수
function updateRoutes(lat, lon) {{
    fixedMarkers.forEach(function(dest) {{
        const osrm_url = `https://router.project-osrm.org/route/v1/foot/${{lon}},${{lat}};${{dest.lon}},${{dest.lat}}?overview=full&geometries=geojson`;
        fetch(osrm_url)
            .then(response => response.json())
            .then(data => {{
                if (data.routes && data.routes.length > 0) {{
                    const coords = data.routes[0].geometry.coordinates.map(c => [c[1], c[0]]);
                    if (!dest.routeLine) {{
                        dest.routeLine = L.polyline(coords, {{color: 'green', weight: 4, opacity: 0.7}}).addTo(map);
                    }} else {{
                        dest.routeLine.setLatLngs(coords);
                    }}
                }} else {{
                    console.log("경로 없음: ", dest.popup);
                    if (dest.routeLine) {{
                        map.removeLayer(dest.routeLine);
                        dest.routeLine = null;
                    }}
                }}
            }})
            .catch(err => console.log("OSRM 요청 실패: ", err));
    }});
}}

// 사용자 위치 업데이트
function updateLocation() {{
    if (navigator.geolocation) {{
        navigator.geolocation.getCurrentPosition(
            function(pos) {{
                const lat = pos.coords.latitude;
                const lon = pos.coords.longitude;

                userMarker.setLatLng([lat, lon]);
                if (firstMove) {{
                    map.setView([lat, lon]);
                    firstMove = false;
                }}
                document.getElementById("coords").innerText = "위치: 위도 " + lat.toFixed(6) + ", 경도 " + lon.toFixed(6);

                // 도보 경로 업데이트
                updateRoutes(lat, lon);
            }},
            function(err) {{
                let msg = "";
                switch(err.code) {{
                    case err.PERMISSION_DENIED: msg = "사용자가 위치 정보 사용을 거부했습니다."; break;
                    case err.POSITION_UNAVAILABLE: msg = "위치 정보를 사용할 수 없습니다."; break;
                    case err.TIMEOUT: msg = "위치 정보 요청이 시간 초과되었습니다."; break;
                    default: msg = "알 수 없는 오류가 발생했습니다.";
                }}
                document.getElementById("coords").innerText = msg;
            }}
        );
    }} else {{
        document.getElementById("coords").innerText = "브라우저가 Geolocation API를 지원하지 않습니다.";
    }}
}}

// 1초마다 위치 및 경로 갱신
setInterval(updateLocation, 1000);

</script>
"""

html(leaflet_code, height=550)


# import streamlit as st
# from streamlit.components.v1 import html
# import json

# st.set_page_config(page_title="실시간 위치 + 도보 최단 경로", layout="wide")
# st.title("실시간 위치 추적 지도 + 고정 마커 + 도보 경로")

# # Python에서 고정 마커 정보
# fixed_markers = [
#     {"lat": 37.5670, "lon": 126.9770, "iconUrl": "https://cdn-icons-png.flaticon.com/512/25/25694.png", "popup": "고정 마커 1"},
#     {"lat": 37.5655, "lon": 126.9760, "iconUrl": "https://cdn-icons-png.flaticon.com/512/25/25694.png", "popup": "고정 마커 2"}
# ]

# # JSON으로 변환
# fixed_markers_json = json.dumps(fixed_markers)

# # Leaflet + JS 코드
# leaflet_code = f"""
# <div id="map" style="width: 100%; height: 500px;"></div>
# <div id="coords" style="margin-top: 10px; font-weight: bold;">위치: 가져오는 중...</div>

# <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
# <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>

# <script>
# var map = L.map('map').setView([37.5665, 126.9780], 16);
# L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
#     attribution: '&copy; OpenStreetMap contributors'
# }}).addTo(map);

# // Python에서 전달한 고정 마커 정보
# var fixedMarkers = {fixed_markers_json};

# // 각 마커 객체에 routeLine 속성 추가
# fixedMarkers.forEach(function(marker) {{
#     var icon = L.icon({{iconUrl: marker.iconUrl, iconSize: [30, 30]}});
#     marker.leafletMarker = L.marker([marker.lat, marker.lon], {{icon: icon}}).addTo(map)
#                             .bindPopup(marker.popup);
#     marker.routeLine = null;  // 경로 선 초기화
# }});

# // 실시간 이동 마커
# var userMarker = L.marker([37.5665, 126.9780], {{
#     icon: L.icon({{
#         iconUrl: 'https://cdn-icons-png.flaticon.com/512/684/684908.png',
#         iconSize: [30, 30]
#     }})
# }}).addTo(map);

# var firstMove = true;

# // OSRM 도보 경로 가져오기 함수
# function updateRoutes(lat, lon) {{
#     fixedMarkers.forEach(function(dest) {{
#         const osrm_url = `https://router.project-osrm.org/route/v1/foot/${{lon}},${{lat}};${{dest.lon}},${{dest.lat}}?overview=full&geometries=geojson`;
#         fetch(osrm_url)
#             .then(response => response.json())
#             .then(data => {{
#                 if (data.routes && data.routes.length > 0) {{
#                     const coords = data.routes[0].geometry.coordinates.map(c => [c[1], c[0]]);
#                     if (!dest.routeLine) {{
#                         dest.routeLine = L.polyline(coords, {{color: 'green', weight: 4, opacity: 0.7}}).addTo(map);
#                     }} else {{
#                         dest.routeLine.setLatLngs(coords);
#                     }}
#                 }} else {{
#                     console.log("경로 없음: ", dest.popup);
#                     if (dest.routeLine) {{
#                         map.removeLayer(dest.routeLine);
#                         dest.routeLine = null;
#                     }}
#                 }}
#             }})
#             .catch(err => console.log("OSRM 요청 실패: ", err));
#     }});
# }}

# // 사용자 위치 업데이트
# function updateLocation() {{
#     if (navigator.geolocation) {{
#         navigator.geolocation.getCurrentPosition(
#             function(pos) {{
#                 const lat = pos.coords.latitude;
#                 const lon = pos.coords.longitude;

#                 userMarker.setLatLng([lat, lon]);
#                 if (firstMove) {{
#                     map.setView([lat, lon]);
#                     firstMove = false;
#                 }}
#                 document.getElementById("coords").innerText = "위치: 위도 " + lat.toFixed(6) + ", 경도 " + lon.toFixed(6);

#                 // 도보 경로 업데이트
#                 updateRoutes(lat, lon);
#             }},
#             function(err) {{
#                 let msg = "";
#                 switch(err.code) {{
#                     case err.PERMISSION_DENIED: msg = "사용자가 위치 정보 사용을 거부했습니다."; break;
#                     case err.POSITION_UNAVAILABLE: msg = "위치 정보를 사용할 수 없습니다."; break;
#                     case err.TIMEOUT: msg = "위치 정보 요청이 시간 초과되었습니다."; break;
#                     default: msg = "알 수 없는 오류가 발생했습니다.";
#                 }}
#                 document.getElementById("coords").innerText = msg;
#             }}
#         );
#     }} else {{
#         document.getElementById("coords").innerText = "브라우저가 Geolocation API를 지원하지 않습니다.";
#     }}
# }}

# // 1초마다 위치 및 경로 갱신
# setInterval(updateLocation, 1000);

# </script>
# """

# html(leaflet_code, height=550)






# icon_url = "https://cdn-icons-png.flaticon.com/512/64/64113.png"  # 원하는 이미지 URL
# icon = folium.CustomIcon(
#     icon_image=icon_url,
#     icon_size=(40, 40),  # 아이콘 크기 조절
#     icon_anchor=(20, 20) # 아이콘 중심점
# )

# # 커스텀 아이콘 마커 추가
# folium.Marker(
#     location=[lat, lon],
#     icon=icon,
#     popup="현재 위치"
# ).add_to(m)