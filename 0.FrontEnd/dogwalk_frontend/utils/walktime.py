from datetime import datetime, timedelta
import pandas as pd

def calculate_daily_walk_stats(walk_records):
    """
    st.session_state.walk_start_finish_time 리스트를 받아 
    일별 총 산책 시간(분)을 계산하여 DataFrame으로 반환합니다.
    (산책하지 않은 날짜도 0으로 채워서 연속된 그래프를 그릴 수 있게 합니다)
    """
    daily_stats = {}

    # 1. 기록 파싱 및 합산
    for record in walk_records:
        start_str = record.get("start_time")
        finish_str = record.get("finish_time")

        if start_str and finish_str:
            try:
                start_dt = datetime.strptime(start_str, "%Y-%m-%d %H:%M:%S")
                finish_dt = datetime.strptime(finish_str, "%Y-%m-%d %H:%M:%S")
                
                date_key = start_dt.strftime("%Y-%m-%d")
                duration_minutes = (finish_dt - start_dt).total_seconds() / 60
                
                if date_key in daily_stats:
                    daily_stats[date_key] += duration_minutes
                else:
                    daily_stats[date_key] = duration_minutes
            except ValueError:
                continue

    if not daily_stats:
        return pd.DataFrame(columns=["날짜", "산책시간"])

    # 2. DataFrame 변환
    df = pd.DataFrame(list(daily_stats.items()), columns=["날짜", "산책시간"])
    
    # 3. [중요] 날짜 형식을 datetime으로 변환 (연속성 확보를 위해)
    df["날짜"] = pd.to_datetime(df["날짜"])
    
    # 4. 빈 날짜 채우기 (그래프가 끊기지 않게 하기 위함)
    # 기록된 날짜 중 가장 옛날 날짜부터 오늘까지의 범위를 생성
    min_date = df["날짜"].min()
    max_date = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    
    # 만약 기록이 오늘보다 미래에 있을 순 없지만, 안전장치로 max 처리
    if min_date > max_date:
        min_date = max_date

    full_range = pd.date_range(start=min_date, end=max_date, freq='D')
    
    # 인덱스로 설정 후 재조정(Reindexing)하여 빈 날짜 생성 및 0으로 채우기
    df = df.set_index("날짜").reindex(full_range, fill_value=0).reset_index()
    
    # 컬럼명 정리
    df.columns = ["날짜", "산책시간"]
    
    # 5. 최종 포맷팅
    df["산책시간"] = df["산책시간"].round(1)
    
    return df