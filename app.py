import streamlit as st  # 웹 화면을 만드는 라이브러리
import pandas as pd  # 표 형태 데이터를 다루는 라이브러리

# 페이지를 넓게 쓰도록 설정 (반드시 다른 st 명령보다 먼저 써야 함)
st.set_page_config(page_title="매출 현황", layout="wide")

SALES_FILE = "sales_sample.csv"  # 매출 데이터 파일 이름
SALES_COLUMNS = ["date", "region", "category", "sales", "quantity"]  # 매출 데이터에 꼭 있어야 하는 열
MENU_FILE = "menu.csv"  # 메뉴 데이터 파일 이름
MENU_COLUMNS = ["name", "category", "price"]  # 메뉴 데이터에 꼭 있어야 하는 열

# 조건에 맞는 데이터가 0건일 때 보여 줄 안내 문구
EMPTY_MESSAGE = "선택한 조건에 맞는 데이터가 없습니다. 사이드바에서 조건을 넓혀 보세요."


# @st.cache_data: 처음 한 번만 파일을 읽고, 그 뒤에는 저장해 둔 결과를 재사용
# (사이드바 조건을 바꿀 때마다 화면 코드가 다시 실행되어도 파일은 다시 읽지 않음)
@st.cache_data
def load_csv(file_name):
    return pd.read_csv(file_name)


def check_data(file_name, required_columns):
    """파일을 읽고 필요한 열이 다 있는지 검사한다.
    문제가 없으면 (표, None), 문제가 있으면 (None, 안내 문구)를 돌려준다."""
    try:
        data = load_csv(file_name)
    except FileNotFoundError:  # 파일이 없을 때
        return None, (f"데이터 파일 '{file_name}'을(를) 찾을 수 없습니다. "
                      f"app.py와 같은 폴더에 이 이름의 파일이 있는지 확인해 주세요.")
    except pd.errors.EmptyDataError:  # 파일은 있지만 내용이 비어 있을 때
        return None, (f"데이터 파일 '{file_name}'이(가) 비어 있습니다. "
                      f"파일에 열 이름과 데이터가 들어 있는지 확인해 주세요.")
    except Exception:  # 그 밖에 파일을 읽지 못한 경우 (형식이 CSV가 아님 등)
        return None, (f"데이터 파일 '{file_name}'을(를) 읽을 수 없습니다. "
                      f"CSV UTF-8 형식으로 저장했는지 확인해 주세요.")

    # 필요한 열 중에서 파일에 없는 열만 골라냄
    missing = [col for col in required_columns if col not in data.columns]
    if missing:
        return None, (f"데이터 파일 '{file_name}'에 필요한 열이 없습니다: {', '.join(missing)}. "
                      f"파일 첫 줄의 열 이름을 확인하고 고쳐 주세요.")
    return data, None


st.title("영업팀 매출 현황")  # 화면 맨 위 큰 제목 (오류가 나도 제목은 보이도록 먼저 그림)
st.caption("데이터 기준: 2026년 1~10월 · 출처: 수업 예시 데이터(sales_sample.csv)")  # 기준일과 출처

# ----- 매출 데이터 불러오기 + 검사 (문제가 있으면 안내하고 멈춤) -----
df, error = check_data(SALES_FILE, SALES_COLUMNS)
if error:
    st.error(error)  # 빨간 에러 화면 대신, 무엇을 하면 되는지 알려 주는 안내 상자
    st.stop()  # 아래 코드는 실행하지 않음

# 글자를 날짜/숫자로 바꿈. errors="coerce": 바꿀 수 없는 값(빈칸, 오타)은 에러 대신 빈 값으로 둠
df["date"] = pd.to_datetime(df["date"], errors="coerce")
df["sales"] = pd.to_numeric(df["sales"], errors="coerce")
df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")

# 왼쪽 사이드바: 매출 데이터용 조건(필터) 위젯을 넣는 곳
with st.sidebar:
    st.header("조건 선택")

    # 선택지 목록: 데이터에 있는 지역/카테고리를 중복 없이 가나다순으로 (빈칸은 dropna로 뺌)
    region_list = sorted(df["region"].dropna().unique())
    category_list = sorted(df["category"].dropna().unique())

    # multiselect: 여러 개를 고를 수 있는 위젯 (default로 처음엔 전부 선택)
    regions = st.multiselect("지역", region_list, default=region_list)
    # selectbox: 하나만 고르는 드롭다운. 목록 맨 앞에 '전체'를 붙여서 처음엔 '전체'가 선택됨
    category = st.selectbox("카테고리", ["전체"] + category_list)

    # slider에 값 두 개(1, 10)를 주면 '시작~끝' 범위를 고르는 슬라이더가 됨
    start_month, end_month = st.slider("기간(월)", min_value=1, max_value=10, value=(1, 10))

# 고른 조건에 맞는 행만 남기기 (지역, 기간 두 조건을 &로 모두 만족해야 함)
filtered = df[
    df["region"].isin(regions)  # isin: 고른 지역 목록 안에 들어 있으면 True
    & df["date"].dt.month.between(start_month, end_month)  # between: 시작~끝 월 사이면 True
]
# 카테고리는 '전체'가 아닐 때만 한 번 더 거름 ('전체'면 모든 카테고리를 그대로 둠)
if category != "전체":
    filtered = filtered[filtered["category"] == category]

# 필터 아래(사이드바)에 건수 표시: 걸러진 행 수 / 원래 전체 행 수
st.sidebar.markdown(f"**선택 조건: {len(filtered):,}건 / 전체 {len(df):,}건**")

# 본문을 탭 세 개로 나누기
summary_tab, detail_tab, menu_tab = st.tabs(["요약", "상세 데이터", "메뉴"])

with summary_tab:  # '요약' 탭 안에 들어갈 내용
    # 0건이면 안내만 보여 주고 지표·그래프는 그리지 않음
    if filtered.empty:
        st.warning(EMPTY_MESSAGE)
    else:
        # 핵심 숫자 세 개 계산 (조건이 적용된 filtered를 씀)
        total_sales = filtered["sales"].sum()  # 총 매출: sales 열을 모두 더함
        order_count = len(filtered)  # 주문 건수: 행 개수
        avg_order = filtered["sales"].mean()  # 평균 주문액: sales 열의 평균

        # 화면을 세로로 3칸 나눠서 숫자를 가로로 나란히 배치
        col1, col2, col3 = st.columns(3)
        # f"{숫자:,.0f}원": 천 단위 쉼표(,), 소수점 없이(.0f) 표시하고 뒤에 '원'을 붙임
        col1.metric("총 매출", f"{total_sales:,.0f}원")
        col2.metric("주문 건수", f"{order_count:,}건")
        col3.metric("평균 주문액", f"{avg_order:,.0f}원")

        # 그래프 두 개를 좌우로 나란히 배치
        left, right = st.columns(2)

        with left:
            st.subheader("월별 매출 추이")  # 그래프 소제목
            # 날짜를 '2026-01' 같은 연-월 글자로 바꾼 뒤, 월별로 묶어 매출 합계
            monthly = filtered.groupby(filtered["date"].dt.strftime("%Y-%m"))["sales"].sum()
            st.line_chart(monthly, x_label="월", y_label="매출(원)")  # 선 그래프

        with right:
            st.subheader("지역별 매출")  # 그래프 소제목
            # 지역별로 묶어 매출 합계 → reset_index()로 region, sales 두 열짜리 표로 만듦
            by_region = filtered.groupby("region")["sales"].sum().reset_index()
            # sort="-sales": sales가 큰 순서대로 막대를 정렬 (-는 내림차순)
            st.bar_chart(by_region, x="region", y="sales", sort="-sales",
                         x_label="지역", y_label="매출(원)")  # 막대 그래프

with detail_tab:  # '상세 데이터' 탭 안에 들어갈 내용
    if filtered.empty:  # 0건이면 표를 그리지 않음
        st.warning(EMPTY_MESSAGE)
    else:
        # width="stretch": 화면 폭에 맞춰 표를 늘림 / hide_index=True: 왼쪽 행 번호 숨김
        st.dataframe(filtered, width="stretch", hide_index=True)

with menu_tab:  # '메뉴' 탭: 카테고리와 최대 가격으로 메뉴 고르기
    # 메뉴 파일에 문제가 있어도 매출 탭은 그대로 쓸 수 있도록, 이 탭 안에서만 안내함
    menu, menu_error = check_data(MENU_FILE, MENU_COLUMNS)
    if menu_error:
        st.error(menu_error)
    else:
        menu["price"] = pd.to_numeric(menu["price"], errors="coerce")  # 가격을 숫자로 (빈칸은 빈 값)
        menu = menu.dropna(subset=["price"])  # 가격이 빈 메뉴는 가격 비교를 할 수 없으므로 뺌

        if menu.empty:
            st.warning("가격이 들어 있는 메뉴가 없습니다. menu.csv의 price 열을 채워 주세요.")
        else:
            # 메뉴 조건 위젯 두 개를 좌우로 배치 (사이드바 조건은 매출용이라 여기에 따로 둠)
            m_left, m_right = st.columns(2)
            menu_category = m_left.selectbox(
                "메뉴 카테고리", ["전체"] + sorted(menu["category"].dropna().unique())
            )
            low, high = int(menu["price"].min()), int(menu["price"].max())  # 가장 싼/비싼 가격
            if low < high:
                # 슬라이더 범위: 가장 싼 가격 ~ 가장 비싼 가격, 처음엔 가장 비싼 가격(=전부 보임)
                max_price = m_right.slider("최대 가격(원)", min_value=low, max_value=high,
                                           value=high, step=500)
            else:
                # 가격이 모두 같으면 슬라이더를 만들 수 없으므로 그 가격을 그대로 씀
                max_price = high
                m_right.caption(f"모든 메뉴 가격이 {high:,}원으로 같아 가격 조건은 생략합니다.")

            # 조건에 맞는 메뉴만 남기기: 가격이 최대 가격 이하
            menu_filtered = menu[menu["price"] <= max_price]
            # 카테고리는 '전체'가 아닐 때만 한 번 더 거름
            if menu_category != "전체":
                menu_filtered = menu_filtered[menu_filtered["category"] == menu_category]

            st.markdown(f"**선택 조건: {len(menu_filtered)}개 / 전체 {len(menu)}개**")

            if menu_filtered.empty:  # 0건이면 표·그래프를 그리지 않음
                st.warning("선택한 조건에 맞는 메뉴가 없습니다. 최대 가격을 올리거나 카테고리를 바꿔 조건을 넓혀 보세요.")
            else:
                st.subheader("메뉴 목록")  # 표 소제목
                st.dataframe(menu_filtered, width="stretch", hide_index=True)

                st.subheader("메뉴별 가격")  # 그래프 소제목
                # 메뉴 이름(name)을 가로축, 가격(price)을 세로축으로 비싼 순서대로 막대 그래프
                st.bar_chart(menu_filtered, x="name", y="price", sort="-price",
                             x_label="메뉴", y_label="가격(원)")

# ----- 화면 맨 아래: 이 화면으로 내릴 수 있는 경영 판단 (전체 데이터 기준) -----
st.divider()  # 가로 구분선
st.subheader("이 화면으로 내릴 수 있는 경영 판단")
st.markdown(
    "- 전자제품은 주문 수는 27건(18%)뿐이지만 전체 매출의 약 68%를 차지하므로, "
    "전자제품 고객 관리와 재고 확보에 영업 자원을 우선 배치한다.\n"
    "- 부산·대전 두 지역이 매출의 절반 이상(약 52%)을 내고 광주는 약 10%에 그치므로, "
    "광주는 원인을 점검해 판촉을 강화할지 결정한다."
)
