"""01~03장 예제와 풀이를 모두 실행해 고장 난 것이 없는지 확인한다. (공부용이 아니라 점검용)
04장(YOLO)과 사이드 트랙은 시간이 오래 걸리거나 계정이 필요해서 제외한다."""
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
dirs = [ROOT / c / sub for c in ["01-python-math", "02-ml-basics", "03-deep-learning"] for sub in ["examples", "solutions"]]
env = dict(os.environ, MPLBACKEND="Agg", PYTHONWARNINGS="ignore")
failed = []
for d in dirs:
    for f in sorted(d.glob("*.py")):
        if f.name in {"candidates.py", "patches.py", "ex03_cnn_helpers.py"}:
            continue
        t = time.time()
        r = subprocess.run([sys.executable, f.name], cwd=d, env=env, capture_output=True, text=True)
        status = "OK " if r.returncode == 0 else "ERR"
        print(f"{status} {time.time() - t:5.1f}s  {f.relative_to(ROOT)}")
        if r.returncode:
            failed.append(f); print(r.stderr[-1500:])
print("\n모두 통과" if not failed else f"\n실패 {len(failed)}개")
sys.exit(1 if failed else 0)
