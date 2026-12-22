"""1장 예제: 파이썬 기본 문법을 항공우주 계산으로 연습한다."""
import math

# 1) 변수와 함수: 원궤도 속도 v = sqrt(mu / r)
MU_EARTH = 3.986004418e14  # 지구 중력상수 [m^3/s^2]
R_EARTH = 6371e3           # 지구 평균 반지름 [m]


def circular_speed(altitude_km: float) -> float:
    """고도 [km]에서 원궤도 속도 [m/s]."""
    r = R_EARTH + altitude_km * 1e3
    return math.sqrt(MU_EARTH / r)


def orbital_period_min(altitude_km: float) -> float:
    r = R_EARTH + altitude_km * 1e3
    return 2 * math.pi * math.sqrt(r**3 / MU_EARTH) / 60


# 2) 리스트, for, f-string
altitudes = [400, 800, 1500, 20200, 35786]
for h in altitudes:
    print(f"고도 {h:>6} km  속도 {circular_speed(h):8.1f} m/s  주기 {orbital_period_min(h):8.1f} 분")

# 3) 리스트 컴프리헨션과 조건
leo = [h for h in altitudes if h < 2000]
print("LEO 고도:", leo)

# 4) 딕셔너리: 이름 → 값
satellites = {"ISS": 420, "CASSIOPE": 700, "GPS": 20200}
for name, h in satellites.items():
    print(f"{name:9s} 주기 {orbital_period_min(h):.1f} 분")

# 5) 예외 처리: 잘못된 입력을 거른다
def safe_speed(altitude_km):
    if altitude_km < 0:
        raise ValueError(f"고도는 음수일 수 없다: {altitude_km}")
    return circular_speed(altitude_km)

try:
    safe_speed(-10)
except ValueError as e:
    print("에러 잡음:", e)
