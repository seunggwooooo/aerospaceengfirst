# 02장 예제를 어느 컴퓨터에서나 같은 환경으로 돌리기 위한 최소 Dockerfile (CPU용)
# 빌드:  docker build -t ml-winter -f ml-winter-study/side-a-mlops/code/Dockerfile .
# 실행:  docker run --rm ml-winter
FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir numpy pandas scikit-learn matplotlib
COPY ml-winter-study/02-ml-basics/examples/ ./examples/
WORKDIR /app/examples
CMD ["python", "ex04_cross_validation.py"]
