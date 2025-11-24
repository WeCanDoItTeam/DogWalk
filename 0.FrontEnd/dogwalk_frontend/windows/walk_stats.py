import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
from utils.walktime import calculate_daily_walk_stats 

def walk_stats_window():
    """
    일별 산책 시간 통계 및 그래프를 표시하는 Streamlit 화면 함수입니다.
    """
    st.title("산책 통계")
    
    # 세션 상태 초기화 (다른 화면에서 초기화되었다고 가정)
    if 'walk_start_finish_time' not in st.session_state: 
        st.session_state.walk_start_finish_time = [] 

    walk_records = st.session_state.walk_start_finish_time
    
    # 산책 기록 계산
    df_stats = calculate_daily_walk_stats(walk_records)

    st.subheader("🗓️ 요약 정보")

    if df_stats.empty:
        st.info("아직 완료된 산책 기록이 없습니다. 산책을 시작하고 종료하여 기록을 만들어보세요!")
        col1, col2, col3 = st.columns(3)
        col1.metric(label="오늘 산책 시간", value="0 분")
        col2.metric(label="총 산책 횟수", value="0 회")
        col3.metric(label="총 산책 시간", value="0 시간")
    else:
        # 오늘 산책 시간
        today_str = datetime.now().strftime("%Y-%m-%d")
        today_record = df_stats[df_stats["날짜"] == pd.to_datetime(today_str)]
        today_minutes = today_record["산책시간"].sum() if not today_record.empty else 0
        
        # 전체 통계
        total_walks = len(walk_records)
        total_minutes = df_stats["산책시간"].sum()
        
        col1, col2, col3 = st.columns(3)
        col1.metric(label="오늘 산책 시간", value=f"{today_minutes:.1f} 분")
        col2.metric(label="총 산책 횟수", value=f"{total_walks} 회")
        col3.metric(label="총 산책 시간", value=f"{total_minutes/60:.1f} 시간")

        # --- 그래프 표시 ---
        st.subheader("일별 산책 시간 추이 (최근 7일)")

        # 최근 7일 데이터 필터링 (그래프는 보통 최근 데이터를 보여줌)
        end_date = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        start_date = end_date - timedelta(days=6)
        
        df_recent = df_stats[
            (df_stats["날짜"] >= start_date) & 
            (df_stats["날짜"] <= end_date)
        ]
        
        if not df_recent.empty:
            # X축을 날짜로 설정하고 Y축을 산책시간으로 하는 바 차트 생성
            chart_data = df_recent.set_index("날짜")
            
            st.bar_chart(
                chart_data, 
                y="산책시간", # 산책시간 컬럼을 사용
                color = "#E00F21", # 건강 앱처럼 초록색 계열로 설정
                height=300
            )
        else:
            st.warning("최근 7일간의 산책 기록이 없습니다.")

        st.subheader("전체 기록")
        
        # DataFrame을 보기 좋은 형태로 변환하여 출력 (날짜는 다시 문자열로)
        df_display = df_stats.copy()
        df_display["날짜"] = df_display["날짜"].dt.strftime("%Y-%m-%d")
        df_display.columns = ["날짜", "총 산책 시간(분)"]
        
        st.dataframe(
            df_display.sort_values(by="날짜", ascending=False), 
            use_container_width=True,
            hide_index=True
        )

    if st.button("뒤로가기"):
        st.session_state.page = 'dogtrail'