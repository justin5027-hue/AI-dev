import pandas as pd  # 표 형태 데이터를 다루는 라이브러리

# CSV 파일을 불러와서 df(데이터프레임, 표)라는 이름에 담기
df = pd.read_csv("sales_sample.csv")

# 1) 행·열 개수: shape는 (행 개수, 열 개수) 묶음을 돌려줌
print("=== 1. 행·열 개수 ===")
print("행 개수:", df.shape[0])
print("열 개수:", df.shape[1])

# 2) 열 이름과 자료형: dtypes는 각 열이 숫자인지 글자인지 알려줌
print("\n=== 2. 열 이름과 자료형 ===")
print(df.dtypes)

# 3) 빈칸 개수: isna()로 빈칸을 찾고 sum()으로 열마다 개수를 셈
print("\n=== 3. 열별 빈칸 개수 ===")
print(df.isna().sum())

# 4) 숫자 열 요약: describe()는 개수·평균·최소·최대 등을 한 번에 계산
print("\n=== 4. 숫자 열 요약 ===")
print(df.describe())

# ----- 수업 코드: 같은 내용을 더 짧게 확인하는 방법 -----
print("\n=== 5. 수업 코드 ===")
print(df.head())  # 위에서 5행 미리보기
print(df.shape)  # (행 수, 열 수)
df.info()  # 열 이름, 빈칸, 자료형 (스스로 출력하므로 print 불필요)
print(df.describe())  # 숫자 열의 평균·최소·최대

# ----- 6. 조건으로 골라내기: 서울 + 매출 10만 원 이상 -----
print("\n=== 6. 서울 지역, 매출 10만 원 이상 주문 ===")
is_seoul = df["region"] == "서울"  # 지역이 서울이면 True, 아니면 False
is_big = df["sales"] >= 100000  # 매출이 10만 원 이상이면 True
seoul_big = df[is_seoul & is_big]  # 두 조건이 모두 True인 행만 남김 (&는 '그리고')
print("건수:", len(seoul_big))  # len()은 행 개수를 셈

# ----- 7. 수업 코드 세 줄 -----
print("\n=== 7-1. 부산 지역 매출 합계 ===")
print(df[df["region"] == "부산"]["sales"].sum())  # 부산 행만 골라 sales 열을 모두 더함

print("\n=== 7-2. 카테고리별 평균 매출 (큰 순서) ===")
print(df.groupby("category")["sales"].mean().sort_values(ascending=False))  # 카테고리로 묶어 평균 → 내림차순 정렬

print("\n=== 7-3. 3월 중 매출 20만 원 이상 주문 건수 ===")
df["date"] = pd.to_datetime(df["date"])  # 글자로 된 날짜를 진짜 날짜로 변환 (.dt를 쓰려면 필요)
print(len(df[(df["date"].dt.month == 3) & (df["sales"] >= 200000)]))  # 3월이면서 20만 원 이상인 행 개수
