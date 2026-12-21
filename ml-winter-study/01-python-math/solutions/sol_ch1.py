"""01장 1절 연습문제 풀이."""
import math

MU, RE = 3.986004418e14, 6371e3


def period_min(h_km):
    r = RE + h_km * 1e3
    return 2 * math.pi * math.sqrt(r**3 / MU) / 60


# 1-1 호만 전이 Δv
def hohmann_dv(h1_km, h2_km):
    r1, r2 = RE + h1_km * 1e3, RE + h2_km * 1e3
    v1 = math.sqrt(MU / r1)
    v2 = math.sqrt(MU / r2)
    a = (r1 + r2) / 2
    v_peri = math.sqrt(MU * (2 / r1 - 1 / a))
    v_apo = math.sqrt(MU * (2 / r2 - 1 / a))
    dv1, dv2 = v_peri - v1, v2 - v_apo
    return dv1, dv2, dv1 + dv2


dv1, dv2, tot = hohmann_dv(300, 35786)
print(f"1-1 LEO300→GEO: dv1={dv1:.0f} m/s, dv2={dv2:.0f} m/s, 합 {tot:.0f} m/s (약 3.9 km/s가 정상)")

# 1-2 주기 90~100분인 고도
alts = list(range(200, 2001, 100))
picked = [h for h in alts if 90 <= period_min(h) <= 100]
print("1-2 주기 90~100분:", picked)

# 1-3 딕셔너리로 고도별 주기 표, 주기 오름차순 정렬
sats = {"GPS": 20200, "ISS": 420, "GEO": 35786, "CASSIOPE": 700}
for name, h in sorted(sats.items(), key=lambda kv: period_min(kv[1])):
    print(f"1-3 {name:9s} {period_min(h):8.1f} 분")
