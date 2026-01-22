import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os

# 페이지 기본 설정
st.set_page_config(page_title="기온 데이터 분석기", layout="wide")

# ---------------------------------------------------------
# 1. 데이터 로드 및 전처리 함수
# ---------------------------------------------------------
@st.cache_data
def load_and_clean_data(file):
    try:
        # CSV 읽기 (인코딩 문제는 cp949 또는 utf-8 시도)
        try:
            df = pd.read_csv(file, encoding='cp949')
        except:
            df = pd.read_csv(file, encoding='utf-8')
        
        # 컬럼명 공백 제거
        df.columns = df.columns.str.strip()
        
        # 날짜 컬럼 전처리 (특수문자 제거: 탭, 따옴표 등)
        if '날짜' in df.columns:
            df['날짜'] = df['날짜'].astype(str).str.replace('\t', '').str.replace('"', '').str.strip()
            df['날짜'] = pd.to_datetime(df['날짜'], errors='coerce')
        
        return df
    except Exception as e:
        st.error(f"데이터를 읽는 중 오류가 발생했습니다: {e}")
        return None

# ---------------------------------------------------------
# 2. 사이드바: 파일 업로드 및 설정
# ---------------------------------------------------------
st.sidebar.header("📂 데이터 설정")
uploaded_file = st.sidebar.file_uploader("새로운 기온 데이터(CSV) 업로드", type=['csv'])

# 기본 파일 설정 (업로드 파일 없으면 로컬의 기온.csv 사용)
default_file = '기온.csv'
if uploaded_file is not None:
    data_source = uploaded_file
    st.sidebar.success("업로드된 파일을 사용합니다.")
elif os.path.exists(default_file):
    data_source = default_file
    st.sidebar.info("기본 제공 데이터(기온.csv)를 사용합니다.")
else:
    st.error("데이터 파일이 없습니다. CSV 파일을 업로드해주세요.")
    st.stop()

# 데이터 로딩
df = load_and_clean_data(data_source)

if df is not None:
    # ---------------------------------------------------------
    # 3. 메인 기능: 날짜 선택 및 비교 분석
    # ---------------------------------------------------------
    st.title("🌡️ 기온 데이터 분석 대시보드")
    
    # 데이터가 있는 날짜 범위 확인
    min_date = df['날짜'].min().date()
    max_date = df['날짜'].max().date()
    
    # 날짜 선택 (기본값: 데이터의 가장 최근 날짜)
    selected_date = st.date_input(
        "분석할 날짜를 선택하세요",
        value=max_date,
        min_value=min_date,
        max_value=max_date
    )
    
    # 선택된 날짜의 데이터 추출
    selected_data = df[df['날짜'].dt.date == selected_date]
    
    if selected_data.empty:
        st.warning("선택한 날짜의 데이터가 존재하지 않습니다.")
    else:
        # 선택된 날짜의 기온 정보
        current_temp = selected_data['평균기온(℃)'].values[0]
        current_low = selected_data['최저기온(℃)'].values[0]
        current_high = selected_data['최고기온(℃)'].values[0]
        
        # ---------------------------------------------------------
        # 4. 과거 동일 날짜 데이터 비교 (N년 전 같은 날)
        # ---------------------------------------------------------
        # 월, 일이 같은 과거 데이터 필터링 (선택된 연도 제외)
        historical_data = df[
            (df['날짜'].dt.month == selected_date.month) & 
            (df['날짜'].dt.day == selected_date.day) &
            (df['날짜'].dt.year != selected_date.year)
        ].dropna(subset=['평균기온(℃)'])
        
        # 과거 평균 계산
        hist_avg_temp = historical_data['평균기온(℃)'].mean()
        
        # 차이 계산
        diff_temp = current_temp - hist_avg_temp
        
        # ---------------------------------------------------------
        # 5. 지표(Metric) 표시
        # ---------------------------------------------------------
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric(
                label=f"{selected_date} 평균기온",
                value=f"{current_temp}℃",
                delta=f"{diff_temp:.1f}℃ (역대 평균 대비)",
                delta_color="inverse" # 더우면 빨강, 추우면 파랑 유도
            )
        with col2:
            st.metric(label="최저기온", value=f"{current_low}℃")
        with col3:
            st.metric(label="최고기온", value=f"{current_high}℃")
            
        st.markdown(f"👉 **{selected_date.year}년 {selected_date.month}월 {selected_date.day}일**은 역대 같은 날들의 평균 기온({hist_avg_temp:.1f}℃)보다 **약 {abs(diff_temp):.1f}℃ {'높았습니다' if diff_temp > 0 else '낮았습니다'}**.")

        # ---------------------------------------------------------
        # 6. Plotly Interactive 그래프
        # ---------------------------------------------------------
        st.divider()
        st.subheader(f"📊 {selected_date.month}월 {selected_date.day}일의 역대 기온 변화")

        # 그래프용 데이터 준비
        plot_df = historical_data.copy()
        plot_df['구분'] = '과거'
        
        # 선택된 날짜 데이터 추가
        sel_row = selected_data.copy()
        sel_row['구분'] = '선택된 날짜'
        
        # 합치기
        final_plot_df = pd.concat([plot_df, sel_row])
        final_plot_df = final_plot_df.sort_values('날짜')

        # Scatter Plot 그리기
        fig = px.scatter(
            final_plot_df, 
            x='날짜', 
            y='평균기온(℃)',
            color='구분',
            color_discrete_map={'과거': 'lightgray', '선택된 날짜': 'red'},
            hover_data=['최저기온(℃)', '최고기온(℃)'],
            title=f"역대 {selected_date.month}월 {selected_date.day}일 기온 분포"
        )
        
        # 평균선 추가
        fig.add_hline(y=hist_avg_temp, line_dash="dash", line_color="blue", annotation_text=f"역대 평균: {hist_avg_temp:.1f}℃")
        
        # 그래프 레이아웃 다듬기
        fig.update_layout(
            xaxis_title="연도",
            yaxis_title="평균기온 (℃)",
            hovermode="x unified"
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # (옵션) 전체 데이터 보기 체크박스
        if st.checkbox("전체 데이터 보기"):
            st.dataframe(final_plot_df[['날짜', '평균기온(℃)', '최저기온(℃)', '최고기온(℃)']].sort_values('날짜', ascending=False))
