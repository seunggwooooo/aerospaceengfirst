"""환경 점검: 필요한 라이브러리 버전과 GPU 사용 가능 여부를 출력한다."""
import importlib

for name in ["numpy", "pandas", "matplotlib", "sklearn", "scipy", "PIL", "torch", "torchvision",
             "ultralytics", "pypdf", "anthropic"]:
    try:
        m = importlib.import_module(name)
        print(f"  OK  {name:12s} {getattr(m, '__version__', '')}")
    except ImportError:
        print(f"  --  {name:12s} 설치 안 됨")
try:
    import torch
    if torch.cuda.is_available():
        print("GPU:", torch.cuda.get_device_name(0), "| CUDA", torch.version.cuda)
    else:
        print("GPU: 사용 불가 (CPU로 실행). GPU가 있다면 PyTorch를 CUDA 버전으로 다시 설치할 것")
except ImportError:
    pass
