# # 🌡️ 과거 기온 비교 분석 대시보드 (Seoul Temperature Analyzer)

이 프로젝트는 1907년부터 현재까지의 서울 기온 데이터를 분석하여, **"오늘이 역대 같은 날에 비해 얼마나 더운지 혹은 추운지"**를 한눈에 시계열로 비교해주는 Streamlit 웹 애플리케이션입니다.

## 🚀 주요 기능
* **데이터 자동 전처리**: CSV 파일 내의 특수문자(`\t`, `"`) 및 날짜 포맷 자동 정제.
* **실시간 비교 분석**: 특정 날짜를 선택하면 역대 같은 날(Month/Day)의 평균 기온과 비교하여 수치 제공.
* **인터랙티브 시각화**: `Plotly`를 사용하여 역대 기온 변화 추이를 인터랙티브한 산점도로 표현.
* **동적 데이터 로드**: 기본 탑재된 데이터 외에도 사용자가 직접 같은 형식의 CSV를 업로드하여 분석 가능.

## 🛠️ 기술 스택
* **Language**: Python 3.9+
* **Framework**: Streamlit
* **Data Analysis**: Pandas
* **Visualization**: Plotly

## 📦 설치 및 실행 방법

### 1. 저장소 클론
```bash
git clone [https://github.com/사용자계정/저장소이름.git](https://github.com/사용자계정/저장소이름.git)
cd 저장소이름
