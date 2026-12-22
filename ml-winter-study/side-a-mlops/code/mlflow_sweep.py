"""MLflow 맛보기: 02장 로지스틱 회귀를 규제 세기(alpha)별로 돌리며 파라미터·지표·그림을 자동 기록한다.

실행:  python mlflow_sweep.py        → 같은 폴더에 mlflow.db (SQLite) 가 생긴다
확인:  mlflow ui --backend-store-uri sqlite:///mlflow.db   → 브라우저에서 http://127.0.0.1:5000
(최신 MLflow는 ./mlruns 파일 저장소 대신 SQLite 같은 DB 저장소를 권장한다)
"""
import sys
from pathlib import Path
import numpy as np
import mlflow
from sklearn.model_selection import GroupKFold, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "02-ml-basics" / "examples"))
from candidates import make_candidates  # noqa: E402

df = make_candidates()
feats = ["peak", "fwhm", "elong", "motion"]
X, y, g = df[feats].to_numpy(), df["y"].to_numpy(), df["session"].to_numpy()

mlflow.set_tracking_uri("sqlite:///" + (HERE / "mlflow.db").as_posix())
mlflow.set_experiment("candidates-logreg")
for alpha in [0.1, 1.0, 10.0, 100.0]:
    with mlflow.start_run(run_name=f"alpha={alpha}"):
        mlflow.log_params({"alpha": alpha, "features": ",".join(feats), "cv": "GroupKFold(4)", "data_seed": 1})
        model = make_pipeline(StandardScaler(), LogisticRegression(alpha=alpha))
        s = cross_val_score(model, X, y, cv=GroupKFold(4), groups=g, scoring="average_precision")
        mlflow.log_metrics({"ap_mean": float(s.mean()), "ap_std": float(s.std()), "ap_min": float(s.min())})
        for k, v in enumerate(s):
            mlflow.log_metric("ap_fold", float(v), step=k)     # step을 쓰면 곡선으로 보인다
        print(f"alpha={alpha:<6} AP {s.mean():.3f} ± {s.std():.3f}")

best = mlflow.search_runs(order_by=["metrics.ap_mean DESC"]).iloc[0]
print("최고 실행:", best["tags.mlflow.runName"], round(best["metrics.ap_mean"], 3))
