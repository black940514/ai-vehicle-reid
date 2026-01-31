"""
FastReID 임베딩 모듈 - 독립 실행 가능

다른 프로젝트에 복사해서 사용 가능한 최소 의존성 버전
"""

import io
from pathlib import Path
from typing import Optional

import cv2
import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image
import sys
import os

# FastReID 경로 추가 (현재 파일 기준)
current_file = Path(__file__).resolve()
FASTREID_ROOT = current_file.parent / "fast-reid"

# sys.path에 FastReID 추가
if str(FASTREID_ROOT) not in sys.path:
    sys.path.insert(0, str(FASTREID_ROOT))

# 환경 변수로도 추가 (IDE 인식용)
if 'PYTHONPATH' in os.environ:
    if str(FASTREID_ROOT) not in os.environ['PYTHONPATH']:
        os.environ['PYTHONPATH'] = f"{FASTREID_ROOT}:{os.environ['PYTHONPATH']}"
else:
    os.environ['PYTHONPATH'] = str(FASTREID_ROOT)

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
        device: str = "cpu"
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
            raise ImportError(
                f"FastReID를 import할 수 없습니다.\n"
                f"FastReID 경로: {FASTREID_ROOT}\n"
                f"경로 존재 여부: {FASTREID_ROOT.exists()}\n"
                f"오류: {e}\n\n"
                f"해결 방법:\n"
                f"1. fast-reid 폴더가 {FASTREID_ROOT}에 있는지 확인\n"
                f"2. 또는 pip install fastreid 실행"
            )
        
        self.device = torch.device(device)
        
        # Config 로드
        cfg = get_cfg()
        cfg.merge_from_file(config_file)
        cfg.MODEL.WEIGHTS = weights_file
        cfg.MODEL.DEVICE = device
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
    
    # def embed_from_file(self, image_path: str) -> np.ndarray:
    #     """
    #     파일에서 직접 임베딩 추출 (편의 메서드)
        
    #     Args:
    #         image_path: 이미지 파일 경로
            
    #     Returns:
    #         (D,) 임베딩 벡터
    #     """
    #     with open(image_path, "rb") as f:
    #         return self.embed(f.read())
    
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
        inputs = {"images": tensor.to(self.device)}
        
        with torch.no_grad():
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

