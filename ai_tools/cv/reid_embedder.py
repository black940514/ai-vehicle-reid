"""
FastReID 임베딩 모듈 - 독립 실행 가능

다른 프로젝트에 복사해서 사용 가능한 최소 의존성 버전
"""

import io
import os
import sys
from pathlib import Path
from typing import Optional

# FastReID 경로 추가 (현재 파일 기준) - import 전에 반드시 먼저 실행
current_file = Path(__file__).resolve()
CV_DIR = current_file.parent
FASTREID_ROOT = CV_DIR / "fast-reid"

# sys.path에 FastReID 추가 (중복 방지)
if str(FASTREID_ROOT) not in sys.path:
    sys.path.insert(0, str(FASTREID_ROOT))

# CV 디렉토리도 추가 (fastreid 내부에서 상대 경로 import를 사용할 수 있음)
if str(CV_DIR) not in sys.path:
    sys.path.insert(0, str(CV_DIR))

# 환경 변수로도 추가 (IDE 인식용)
if 'PYTHONPATH' in os.environ:
    paths_to_add = [str(FASTREID_ROOT), str(CV_DIR)]
    existing_paths = os.environ['PYTHONPATH'].split(os.pathsep)
    for path in paths_to_add:
        if path not in existing_paths:
            os.environ['PYTHONPATH'] = f"{path}{os.pathsep}{os.environ['PYTHONPATH']}"
else:
    os.environ['PYTHONPATH'] = os.pathsep.join([str(FASTREID_ROOT), str(CV_DIR)])

import cv2
import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image

class ReIDEmbedder:
    """
    FastReID 임베딩 추출기
    
    사용법:
        embedder = ReIDEmbedder(config_file, weights_file)
        
        with open("car.jpg", "rb") as f:
            embedding = embedder.embed(f.read())
    """
    
    def __init__(
        self,
        config_file: str,
        weights_file: str,
        device: str = "auto"
    ):
        """
        Args:
            config_file: FastReID .yml 설정 파일 경로
            weights_file: .pth 가중치 파일 경로  
            device: "cpu", "cuda", "cuda:0" 등
        """
        # FastReID import (동적 import로 경로 문제 해결)
        try:
            from fastreid.config import get_cfg
            from fastreid.modeling import build_model
            from fastreid.utils.checkpoint import Checkpointer
        except ImportError as e:
            # 디버깅 정보 수집
            fastreid_exists = FASTREID_ROOT.exists()
            fastreid_package_exists = (FASTREID_ROOT / "fastreid" / "__init__.py").exists()
            
            error_msg = [
                "=" * 60,
                "❌ FastReID Import Error",
                "=" * 60,
                f"오류: {e}",
                "",
                "📂 경로 정보:",
                f"  - CV 디렉토리: {CV_DIR}",
                f"  - FastReID 루트: {FASTREID_ROOT}",
                f"  - FastReID 루트 존재: {fastreid_exists}",
                f"  - FastReID 패키지 존재: {fastreid_package_exists}",
                "",
                "🔍 sys.path 확인:",
            ]
            for i, path in enumerate(sys.path[:5], 1):
                error_msg.append(f"  {i}. {path}")
            
            error_msg.extend([
                "",
                "✅ 해결 방법:",
                "1. FastReID 폴더 확인:",
                f"   {FASTREID_ROOT}/fastreid/__init__.py 파일이 있는지 확인",
                "",
                "2. 권한 문제:",
                "   폴더 읽기 권한이 있는지 확인",
                "",
                "3. __pycache__ 정리:",
                f"   {FASTREID_ROOT}/__pycache__ 폴더 삭제 후 재시도",
                "",
                "4. Python 버전:",
                f"   현재 Python: {sys.version}",
                "   FastReID는 Python 3.7+ 필요",
                "=" * 60,
            ])
            
            raise ImportError("\n".join(error_msg))
        
        # 디바이스 해석 및 자동 선택
        requested_device = (device or "auto").lower()
        resolved_device_str = "cpu"
        if requested_device == "auto":
            resolved_device_str = "cuda" if torch.cuda.is_available() else "cpu"
        elif requested_device.startswith("cuda"):
            if torch.cuda.is_available():
                resolved_device_str = requested_device
            else:
                print("⚠️  CUDA가 사용 불가하여 CPU로 대체합니다.")
                resolved_device_str = "cpu"
        else:
            resolved_device_str = "cpu"

        self.device = torch.device(resolved_device_str)
        self.use_amp = self.device.type == "cuda"
        if self.device.type == "cuda":
            try:
                torch.backends.cudnn.benchmark = True
            except Exception:
                pass
        
        # Config 로드
        cfg = get_cfg()
        cfg.merge_from_file(config_file)
        cfg.MODEL.WEIGHTS = weights_file
        cfg.MODEL.DEVICE = "cuda" if self.device.type == "cuda" else "cpu"
        cfg.MODEL.BACKBONE.PRETRAIN = False
        cfg.freeze()
        
        self.cfg = cfg
        self.input_size = tuple(cfg.INPUT.SIZE_TEST[::-1])  # (W, H)
        
        # 모델 로드
        self.model = build_model(cfg)
        self.model.eval()
        Checkpointer(self.model).load(weights_file)
        self.model.to(self.device)
        
        # 그래디언트 비활성화
        for param in self.model.parameters():
            param.requires_grad = False
    
    def embed(self, image_bytes: bytes) -> np.ndarray:
        """
        이미지 바이트에서 임베딩 추출
        
        Args:
            image_bytes: JPEG/PNG 등 이미지 바이트
            
        Returns:
            (D,) L2 정규화된 임베딩 벡터 (numpy.ndarray)
        """
        # 1. bytes → BGR numpy
        img_bgr = self._bytes_to_bgr(image_bytes)
        
        # 2. 전처리 → 텐서
        tensor = self._preprocess(img_bgr)
        
        # 3. 추론
        embedding = self._forward(tensor)
        
        return embedding
    
    def embed_from_file(self, image_path: str) -> np.ndarray:
        """
        파일에서 직접 임베딩 추출 (편의 메서드)
        
        Args:
            image_path: 이미지 파일 경로
            
        Returns:
            (D,) 임베딩 벡터
        """
        with open(image_path, "rb") as f:
            return self.embed(f.read())
    
    def _bytes_to_bgr(self, image_bytes: bytes) -> np.ndarray:
        """bytes → BGR numpy array (768×576 기준 리사이즈 포함)"""
        img = Image.open(io.BytesIO(image_bytes))
        
        # 이미지 크기 제한 (768×576 기준, aspect ratio 유지)
        MAX_WIDTH = 768
        MAX_HEIGHT = 576
        w, h = img.size
        
        if w > MAX_WIDTH or h > MAX_HEIGHT:
            # 비율 유지하면서 768×576 안에 맞춤
            scale = min(MAX_WIDTH / w, MAX_HEIGHT / h)
            new_w, new_h = int(w * scale), int(h * scale)
            img = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
            # print(f"⚠️ ReID 입력 리사이즈: {w}×{h} → {new_w}×{new_h}")
        
        arr = np.array(img)
        
        # Grayscale
        if len(arr.shape) == 2:
            return cv2.cvtColor(arr, cv2.COLOR_GRAY2BGR)
        
        # RGBA
        if arr.shape[2] == 4:
            return cv2.cvtColor(arr, cv2.COLOR_RGBA2BGR)
        
        # RGB → BGR
        return cv2.cvtColor(arr, cv2.COLOR_RGB2BGR)
    
    def _preprocess(self, img_bgr: np.ndarray) -> torch.Tensor:
        """BGR → RGB, Resize, Normalize, Tensor"""
        # BGR → RGB
        img_rgb = img_bgr[:, :, ::-1]
        
        # Resize
        img_resized = cv2.resize(img_rgb, self.input_size, interpolation=cv2.INTER_CUBIC)
        
        # (H,W,C) → (1,C,H,W)
        tensor = torch.as_tensor(
            img_resized.astype("float32").transpose(2, 0, 1)
        )[None]
        
        return tensor
    
    def _forward(self, tensor: torch.Tensor) -> np.ndarray:
        """모델 추론 + 정규화"""
        inputs = {"images": tensor.to(self.device, non_blocking=True)}
        
        with torch.no_grad():
            if self.use_amp:
                try:
                    with torch.cuda.amp.autocast(dtype=torch.float16):
                        features = self.model(inputs)  # (1, D)
                except Exception:
                    features = self.model(inputs)
            else:
                features = self.model(inputs)  # (1, D)
        
        # L2 정규화
        features = F.normalize(features, dim=1)
        
        # numpy 변환
        return features.cpu().numpy().squeeze()


# ==================== 사용 예제 ====================

def example_usage():
    """사용 예제"""
    
    # 1. 초기화
    embedder = ReIDEmbedder(
        config_file=str(repo_root / "ai_tools/cv/models/fast_reid/VERIWild/bagtricks_R50-ibn.yml"),
        weights_file=str(repo_root / "ai_tools/cv/models/fast_reid/VERIWild/veriwild_bot_R50-ibn.pth"),
        device="cpu"
    )
    
    # 2. 파일에서 임베딩
    embedding = embedder.embed_from_file("car.jpg")
    print(f"Shape: {embedding.shape}")  # (2048,)
    print(f"Norm: {np.linalg.norm(embedding):.6f}")  # 1.0
    
    # 3. bytes에서 임베딩
    with open("car.jpg", "rb") as f:
        img_bytes = f.read()
    embedding = embedder.embed(img_bytes)
    
    # 4. 여러 이미지 처리
    embeddings = []
    for img_path in ["car1.jpg", "car2.jpg"]:
        emb = embedder.embed_from_file(img_path)
        embeddings.append(emb)
    
    # 5. 유사도 계산
    sim = np.dot(embeddings[0], embeddings[1])
    print(f"Similarity: {sim:.4f}")


if __name__ == "__main__":
    import sys
    
    # 경로 설정
    repo_root = Path(__file__).resolve().parents[2]
    
    print("=" * 60)
    print("FastReID Embedder 테스트")
    print("=" * 60)
    
    # 초기화
    embedder = ReIDEmbedder(
        config_file=str(repo_root / "ai_tools/cv/models/fast_reid/VERIWild/bagtricks_R50-ibn.yml"),
        weights_file=str(repo_root / "ai_tools/cv/models/fast_reid/VERIWild/veriwild_bot_R50-ibn.pth"),
        device="cpu"
    )
    
    print(f"✅ 모델 로드 완료")
    print(f"📐 입력 크기: {embedder.input_size}")
    print(f"🖥️  디바이스: {embedder.device}")
    print()
    
    # 테스트 이미지
    test_dir = repo_root / "ai_tools/cv/data/images"
    test_images = list(test_dir.glob("*.jpg"))
    
    if not test_images:
        print("⚠️  테스트 이미지가 없습니다.")
        sys.exit(0)
    
    # 단일 이미지 테스트
    img_path = test_images[0]
    print(f"📷 이미지: {img_path.name}")
    
    embedding = embedder.embed_from_file(str(img_path))
    
    print(f"✅ 임베딩 추출 완료")
    print(f"   Shape: {embedding.shape}")
    print(f"   Dtype: {embedding.dtype}")
    print(f"   Norm: {np.linalg.norm(embedding):.6f}")
    print(f"   Range: [{embedding.min():.3f}, {embedding.max():.3f}]")
    print(f"   First 10: {embedding[:10]}")
    print()
    
    # 배치 테스트
    if len(test_images) >= 2:
        print(f"📊 배치 테스트 ({min(3, len(test_images))}장)")
        embeddings = []
        
        for img in test_images[:3]:
            emb = embedder.embed_from_file(str(img))
            embeddings.append(emb)
            print(f"   ✓ {img.name}")
        
        print()
        print(f"🔍 유사도 매트릭스")
        for i, emb1 in enumerate(embeddings):
            sims = [np.dot(emb1, emb2) for emb2 in embeddings]
            sims_str = "  ".join([f"{s:.4f}" for s in sims])
            print(f"   [{sims_str}]")
    
    print()
    print("=" * 60)
    print("✅ 테스트 완료")
    print("=" * 60)

