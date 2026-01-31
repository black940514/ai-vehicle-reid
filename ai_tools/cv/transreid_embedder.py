#!/usr/bin/env python3
"""
TransReID 임베딩 모듈 - BaseEmbedder 인터페이스 구현

train_transreid_coco.py로 학습한 모델을 사용하여 추론

사용법:
    embedder = TransReIDEmbedder(
        checkpoint_path="outputs/vit_base_all_20250101_120000/checkpoint_best.pth",
        config_file="outputs/vit_base_all_20250101_120000/config.yaml",  # 선택
        device="auto"
    )
    
    with open("car.jpg", "rb") as f:
        embedding = embedder.embed(f.read())
"""

# Python 3.10+ collections.abc 호환성 패치
import collections
import collections.abc
for type_name in ['Iterable', 'Mapping', 'MutableMapping', 'Sequence', 'MutableSequence']:
    if not hasattr(collections, type_name):
        setattr(collections, type_name, getattr(collections.abc, type_name))

import io
import os
import sys
from pathlib import Path
from typing import Optional, Dict, Any

import cv2
import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image

# TransReID 경로 설정
CURRENT_DIR = Path(__file__).resolve().parent
TRANSREID_DIR = CURRENT_DIR / "TransReID"

# TransReID 모듈을 위한 경로 추가 (순서 중요!)
if str(TRANSREID_DIR) not in sys.path:
    sys.path.insert(0, str(TRANSREID_DIR))
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))
if str(CURRENT_DIR.parent) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR.parent))

# TransReID import (경로 설정 후)
from TransReID.config import cfg
from TransReID.model import make_model

# 추상 인터페이스 import
try:
    from black_base_embedder import BaseEmbedder, resolve_device
except ImportError:
    # black_vector_db.py에서 import 시 경로 문제 대비
    from cv.black_base_embedder import BaseEmbedder, resolve_device


class TransReIDEmbedder(BaseEmbedder):
    """
    TransReID 임베딩 추출기
    
    BaseEmbedder 인터페이스 구현
    Vision Transformer 기반 Vehicle Re-Identification
    
    특징:
    - ViT-Base 또는 TransReID (SIE + JPM)
    - 입력 크기: 256x256
    - L2 정규화된 임베딩 출력
    
    사용법:
        embedder = TransReIDEmbedder(
            checkpoint_path="outputs/vit_base_all_xxx/checkpoint_best.pth",
            device="auto"
        )
        
        embedding = embedder.embed_from_file("car.jpg")
    """
    
    def __init__(
        self,
        checkpoint_path: str,
        config_file: Optional[str] = None,
        device: str = "auto",
        model_name: Optional[str] = None,
        input_size: tuple = (256, 256)
    ):
        """
        Args:
            checkpoint_path: .pth 체크포인트 파일 경로
            config_file: config.yaml 파일 (선택, None이면 checkpoint에서 추출)
            device: "cpu", "cuda", "cuda:0" 등 (default: "auto")
            model_name: 모델 이름 (None이면 checkpoint에서 추출)
            input_size: 입력 이미지 크기 (W, H), 기본 (256, 256)
        """
        # 디바이스 설정 및 CUDA 확인
        self._device = resolve_device(device)
        self._torch_device = torch.device(self._device)
        
        # CUDA 사용 여부 확인 및 강제
        self._verify_cuda_usage()
        
        # 입력 크기
        self.input_size = input_size  # (W, H)
        
        # 체크포인트 로드
        checkpoint_path = Path(checkpoint_path)
        if not checkpoint_path.exists():
            raise FileNotFoundError(f"체크포인트 파일을 찾을 수 없습니다: {checkpoint_path}")
        
        print(f"📦 체크포인트 로드 중: {checkpoint_path}")
        checkpoint = torch.load(checkpoint_path, map_location=self._torch_device)
        
        # Config 로드
        if config_file and Path(config_file).exists():
            print(f"⚙️  Config 로드: {config_file}")
            config = cfg.clone()
            config.merge_from_file(config_file)
            config.freeze()
        elif 'config' in checkpoint:
            print("⚙️  Config를 체크포인트에서 추출")
            config = checkpoint['config']
        else:
            print("⚠️  Config 없음, 기본 설정 사용")
            print(f"   → input_size={self.input_size} (W, H)")
            print(f"   → 학습 시 설정과 일치해야 합니다!")
            config = self._create_default_config(checkpoint)
        
        self.cfg = config
        
        # 모델 정보 추출
        num_classes = checkpoint.get('num_classes', config.MODEL.get('NUM_CLASSES', 1000))
        camera_num = checkpoint.get('camera_num', 2)  # 기본 2 (전면/후면)
        view_num = checkpoint.get('view_num', 1)
        
        print(f"📊 모델 정보:")
        print(f"   - 클래스 수: {num_classes}")
        print(f"   - 카메라 수: {camera_num}")
        print(f"   - View 수: {view_num}")
        
        # 모델 생성
        print("🏗️  모델 생성 중...")
        self.model = make_model(
            config,
            num_class=num_classes,
            camera_num=camera_num,
            view_num=view_num
        )
        
        # 가중치 로드
        if 'model' in checkpoint:
            state_dict = checkpoint['model']
        elif 'state_dict' in checkpoint:
            state_dict = checkpoint['state_dict']
        else:
            state_dict = checkpoint
        
        # 불필요한 키 제거 (classifier 등)
        state_dict = {k: v for k, v in state_dict.items() if not k.startswith('classifier')}
        
        missing_keys, unexpected_keys = self.model.load_state_dict(state_dict, strict=False)
        if missing_keys:
            print(f"⚠️  누락된 키: {len(missing_keys)}개")
        if unexpected_keys:
            print(f"⚠️  예상치 못한 키: {len(unexpected_keys)}개")
        
        # 평가 모드 & 디바이스 이동
        self.model.eval()
        self.model.to(self._torch_device)
        
        # 그래디언트 비활성화
        for param in self.model.parameters():
            param.requires_grad = False
        
        # AMP 설정
        self.use_amp = self._torch_device.type == "cuda"
        if self._torch_device.type == "cuda":
            torch.backends.cudnn.benchmark = True
            # CUDA 메모리 정리
            torch.cuda.empty_cache()
        
        # 모델 이름
        self._model_name = model_name or self._extract_model_name(checkpoint_path, config)
        
        # 임베딩 차원 자동 감지
        self._embedding_dim = self._detect_embedding_dim()
        
        # CUDA 사용 확인 출력
        self._print_device_info()
        
        print(f"✅ 모델 로드 완료: {self._model_name}")
        print(f"   - 임베딩 차원: {self._embedding_dim}")
        print(f"   - 디바이스: {self._device}")
    
    def embed(self, image_bytes: bytes) -> np.ndarray:
        """
        이미지 바이트에서 임베딩 추출
        
        Args:
            image_bytes: JPEG/PNG 등 이미지 바이트
            
        Returns:
            (D,) L2 정규화된 임베딩 벡터
        """
        # 1. bytes → RGB numpy
        img_rgb = self._bytes_to_rgb(image_bytes)
        
        # 2. 전처리 → 텐서
        tensor = self._preprocess(img_rgb)
        
        # 3. 추론
        embedding = self._forward(tensor)
        
        return embedding
    
    @property
    def embedding_dim(self) -> int:
        """임베딩 벡터 차원 수"""
        return self._embedding_dim
    
    @property
    def model_name(self) -> str:
        """모델 이름"""
        return self._model_name
    
    @property
    def device(self) -> str:
        """현재 사용 중인 디바이스"""
        return self._device
    
    def get_info(self) -> Dict[str, Any]:
        """모델 정보 반환"""
        info = super().get_info()
        info.update({
            "input_size": self.input_size,
            "use_amp": self.use_amp,
            "model_type": self.cfg.MODEL.NAME if hasattr(self.cfg, 'MODEL') else "unknown",
            "transformer_type": self.cfg.MODEL.TRANSFORMER_TYPE if hasattr(self.cfg.MODEL, 'TRANSFORMER_TYPE') else "N/A",
        })
        return info
    
    # ==================== 내부 메서드 ====================
    
    def _verify_cuda_usage(self):
        """CUDA 사용 가능 여부 확인 및 경고"""
        cuda_available = torch.cuda.is_available()
        
        if cuda_available:
            if self._torch_device.type != "cuda":
                print(f"⚠️  경고: CUDA가 사용 가능하지만 CPU를 사용 중입니다!")
                print(f"   - CUDA 사용 가능: {torch.cuda.device_count()}개 GPU")
                print(f"   - 현재 디바이스: {self._device}")
                print(f"   - 성능 향상을 위해 CUDA 사용을 권장합니다.")
            else:
                # CUDA 디바이스 정보 출력
                device_id = self._torch_device.index if self._torch_device.index is not None else 0
                gpu_name = torch.cuda.get_device_name(device_id)
                gpu_memory = torch.cuda.get_device_properties(device_id).total_memory / 1024**3
                print(f"🚀 CUDA 활성화: {gpu_name} ({gpu_memory:.1f}GB)")
        else:
            if self._torch_device.type == "cuda":
                raise RuntimeError("CUDA를 요청했지만 CUDA가 사용 불가능합니다. CPU로 변경하거나 CUDA를 설치하세요.")
            print(f"ℹ️  CUDA 사용 불가: CPU 모드로 실행됩니다.")
    
    def _print_device_info(self):
        """디바이스 정보 상세 출력"""
        if self._torch_device.type == "cuda":
            device_id = self._torch_device.index if self._torch_device.index is not None else 0
            print(f"📱 디바이스 정보:")
            print(f"   - 타입: CUDA")
            print(f"   - GPU ID: {device_id}")
            print(f"   - GPU 이름: {torch.cuda.get_device_name(device_id)}")
            print(f"   - CUDA 버전: {torch.version.cuda}")
            print(f"   - cuDNN 버전: {torch.backends.cudnn.version()}")
            
            # 메모리 정보
            memory_allocated = torch.cuda.memory_allocated(device_id) / 1024**3
            memory_reserved = torch.cuda.memory_reserved(device_id) / 1024**3
            memory_total = torch.cuda.get_device_properties(device_id).total_memory / 1024**3
            print(f"   - 메모리: {memory_allocated:.2f}GB 할당 / {memory_reserved:.2f}GB 예약 / {memory_total:.2f}GB 전체")
            print(f"   - AMP 활성화: {self.use_amp}")
        else:
            print(f"📱 디바이스 정보:")
            print(f"   - 타입: CPU")
            print(f"   - AMP 활성화: {self.use_amp}")
    
    def verify_cuda_runtime(self) -> bool:
        """
        실제로 CUDA가 사용 중인지 런타임에서 확인
        
        Returns:
            CUDA 사용 중이면 True, 아니면 False
        """
        if self._torch_device.type != "cuda":
            return False
        
        # 모델 파라미터가 CUDA에 있는지 확인
        try:
            first_param = next(self.model.parameters())
            is_on_cuda = first_param.device.type == "cuda"
            
            if is_on_cuda:
                device_id = first_param.device.index
                print(f"✅ CUDA 런타임 확인: 모델이 GPU {device_id}에 로드됨")
            else:
                print(f"⚠️  CUDA 런타임 확인: 모델이 CPU에 있음 (예상: CUDA)")
            
            return is_on_cuda
        except Exception as e:
            print(f"❌ CUDA 런타임 확인 실패: {e}")
            return False
    
    def _create_default_config(self, checkpoint):
        """체크포인트에서 기본 config 생성"""
        config = cfg.clone()
        
        # 기본 설정
        config.MODEL.NAME = 'transformer'
        config.MODEL.TRANSFORMER_TYPE = 'vit_base_patch16_224_TransReID'
        config.MODEL.DEVICE = 'cuda' if self._device.startswith('cuda') else 'cpu'
        
        # ✅ 입력 크기 설정 (학습 시와 동일하게)
        # SIZE_TRAIN은 모델 구조 생성 시 사용 (pos_embed 크기 결정)
        # SIZE_TEST는 추론 시 전처리에 사용
        config.INPUT.SIZE_TRAIN = [self.input_size[1], self.input_size[0]]  # (H, W)
        config.INPUT.SIZE_TEST = [self.input_size[1], self.input_size[0]]  # (H, W)
        
        # ✅ PRETRAIN_CHOICE를 None으로 설정 (사전 학습 불필요)
        config.MODEL.PRETRAIN_CHOICE = None
        
        config.freeze()
        return config
    
    def _extract_model_name(self, checkpoint_path: Path, config) -> str:
        """체크포인트 경로와 config에서 모델 이름 추출"""
        # 출력 디렉토리명에서 추출 (예: vit_base_all_20250101_120000)
        output_dir_name = checkpoint_path.parent.name
        
        if 'vit_transreid' in output_dir_name.lower():
            return "TransReID-ViT-Base-Full"
        elif 'vit_base' in output_dir_name.lower():
            return "TransReID-ViT-Base"
        elif 'resnet50' in output_dir_name.lower():
            return "TransReID-ResNet50"
        else:
            return f"TransReID-{output_dir_name}"
    
    def _detect_embedding_dim(self) -> int:
        """모델 출력 차원 자동 감지"""
        try:
            # 더미 입력으로 출력 크기 확인
            dummy_input = torch.randn(1, 3, self.input_size[1], self.input_size[0]).to(self._torch_device)
            
            # TransReID는 camera_id, view_id도 필요
            with torch.no_grad():
                # camera_id=0, view_id=0으로 테스트
                dummy_output = self.model(dummy_input, cam_label=0, view_label=0)
            
            # 출력이 튜플인 경우 (training mode 잔재)
            if isinstance(dummy_output, (tuple, list)):
                dummy_output = dummy_output[-1]  # 마지막 요소가 feature
            
            return dummy_output.shape[1] if len(dummy_output.shape) > 1 else dummy_output.shape[0]
        except Exception as e:
            print(f"⚠️  임베딩 차원 자동 감지 실패, 기본값 768 사용: {e}")
            return 768  # ViT-Base 기본값
    
    def _bytes_to_rgb(self, image_bytes: bytes) -> np.ndarray:
        """bytes → RGB numpy array"""
        img = Image.open(io.BytesIO(image_bytes))
        
        # RGB 변환
        if img.mode == 'L':  # Grayscale
            img = img.convert('RGB')
        elif img.mode == 'RGBA':
            # 투명도 제거
            background = Image.new('RGB', img.size, (255, 255, 255))
            background.paste(img, mask=img.split()[3])  # alpha channel
            img = background
        elif img.mode != 'RGB':
            img = img.convert('RGB')
        
        return np.array(img)
    
    def _preprocess(self, img_rgb: np.ndarray) -> torch.Tensor:
        """RGB → Resize, Normalize, Tensor"""
        # Resize
        img_resized = cv2.resize(img_rgb, self.input_size, interpolation=cv2.INTER_CUBIC)
        
        # Normalize (ImageNet mean/std)
        mean = np.array([0.485, 0.456, 0.406], dtype=np.float32)
        std = np.array([0.229, 0.224, 0.225], dtype=np.float32)
        
        img_normalized = (img_resized.astype(np.float32) / 255.0 - mean) / std
        
        # (H,W,C) → (1,C,H,W)
        tensor = torch.from_numpy(img_normalized.transpose(2, 0, 1)).unsqueeze(0)
        
        return tensor
    
    def _forward(self, tensor: torch.Tensor) -> np.ndarray:
        """모델 추론 + L2 정규화"""
        tensor = tensor.to(self._torch_device, non_blocking=True)
        
        # CUDA 사용 확인 (디버그 모드)
        if self._torch_device.type == "cuda":
            # 입력 텐서가 CUDA에 있는지 확인
            if tensor.device.type != "cuda":
                print(f"⚠️  경고: 입력 텐서가 CPU에 있습니다. CUDA로 이동합니다.")
                tensor = tensor.to(self._torch_device)
        
        # TransReID는 camera_id, view_id 필요 (추론 시 0 사용)
        cam_label = torch.zeros(tensor.size(0), dtype=torch.long).to(self._torch_device)
        view_label = torch.zeros(tensor.size(0), dtype=torch.long).to(self._torch_device)
        
        with torch.no_grad():
            if self.use_amp:
                try:
                    with torch.cuda.amp.autocast(dtype=torch.float16):
                        features = self.model(tensor, cam_label=cam_label, view_label=view_label)
                except Exception as e:
                    print(f"⚠️  AMP 실패, FP32로 폴백: {e}")
                    features = self.model(tensor, cam_label=cam_label, view_label=view_label)
            else:
                features = self.model(tensor, cam_label=cam_label, view_label=view_label)
        
        # 튜플인 경우 마지막 요소 추출
        if isinstance(features, (tuple, list)):
            features = features[-1]
        
        # L2 정규화
        features = F.normalize(features, dim=1)
        
        # numpy 변환 (CPU로 이동 후)
        return features.cpu().numpy().squeeze()


# ==================== 사용 예제 ====================

def example_usage():
    """사용 예제"""
    
    # 1. 모델 로드
    embedder = TransReIDEmbedder(
        checkpoint_path="outputs/vit_base_all_20250109_120000/checkpoint_best.pth",
        device="auto"
    )
    
    print(f"\n✅ 모델 로드 완료")
    print(f"📊 정보:\n{embedder.get_info()}")
    print()
    
    # 2. 단일 이미지 임베딩
    embedding = embedder.embed_from_file("test_car.jpg")
    print(f"✅ 임베딩 추출 완료")
    print(f"   Shape: {embedding.shape}")
    print(f"   Norm: {np.linalg.norm(embedding):.6f}")
    print()
    
    # 3. 여러 이미지 임베딩
    image_paths = ["car1.jpg", "car2.jpg", "car3.jpg"]
    embeddings = []
    
    for img_path in image_paths:
        emb = embedder.embed_from_file(img_path)
        embeddings.append(emb)
    
    # 4. 유사도 계산
    print("🔍 유사도 매트릭스:")
    for i, emb1 in enumerate(embeddings):
        sims = [np.dot(emb1, emb2) for emb2 in embeddings]
        print(f"   Image {i}: {' '.join([f'{s:.4f}' for s in sims])}")


if __name__ == "__main__":
    import argparse
    import time
    
    parser = argparse.ArgumentParser(description="TransReID 임베딩 추출 테스트")
    parser.add_argument("--checkpoint", type=str, required=True,
                       help="체크포인트 파일 경로 (.pth)")
    parser.add_argument("--image", type=str, required=True,
                       help="테스트 이미지 경로")
    parser.add_argument("--device", type=str, default="auto",
                       help="디바이스 (auto/cpu/cuda/cuda:0)")
    parser.add_argument("--verify-cuda", action="store_true",
                       help="CUDA 사용 여부 런타임 확인")
    parser.add_argument("--benchmark", action="store_true",
                       help="성능 벤치마크 실행")
    
    args = parser.parse_args()
    
    print("=" * 70)
    print("🚀 TransReID 임베딩 추출 테스트")
    print("=" * 70)
    print()
    
    # CUDA 사용 가능 여부 확인
    print("🔍 시스템 정보:")
    print(f"   - PyTorch 버전: {torch.__version__}")
    print(f"   - CUDA 사용 가능: {torch.cuda.is_available()}")
    if torch.cuda.is_available():
        print(f"   - CUDA 버전: {torch.version.cuda}")
        print(f"   - GPU 개수: {torch.cuda.device_count()}")
        for i in range(torch.cuda.device_count()):
            print(f"   - GPU {i}: {torch.cuda.get_device_name(i)}")
    print()
    
    # 모델 로드
    print("📦 모델 로드 중...")
    load_start = time.time()
    embedder = TransReIDEmbedder(
        checkpoint_path=args.checkpoint,
        device=args.device
    )
    load_time = time.time() - load_start
    print(f"   로드 시간: {load_time:.2f}초")
    print()
    
    # CUDA 런타임 확인
    if args.verify_cuda:
        print("🔍 CUDA 런타임 확인:")
        is_cuda = embedder.verify_cuda_runtime()
        print(f"   결과: {'✅ CUDA 사용 중' if is_cuda else '❌ CPU 사용 중'}")
    print()
    
    print(f"📊 모델 정보:")
    for k, v in embedder.get_info().items():
        print(f"   {k}: {v}")
    print()
    
    # 이미지 임베딩
    print(f"📷 이미지: {args.image}")
    inference_start = time.time()
    embedding = embedder.embed_from_file(args.image)
    inference_time = time.time() - inference_start
    
    print(f"✅ 임베딩 추출 완료")
    print(f"   Shape: {embedding.shape}")
    print(f"   Dtype: {embedding.dtype}")
    print(f"   Norm: {np.linalg.norm(embedding):.6f}")
    print(f"   Range: [{embedding.min():.3f}, {embedding.max():.3f}]")
    print(f"   추론 시간: {inference_time*1000:.2f}ms")
    print(f"   First 10: {embedding[:10]}")
    print()
    
    # 벤치마크
    if args.benchmark:
        print("⏱️  성능 벤치마크 실행 중...")
        num_iterations = 10
        warmup = 3
        
        # 워밍업
        for _ in range(warmup):
            _ = embedder.embed_from_file(args.image)
        
        # 실제 벤치마크
        times = []
        for i in range(num_iterations):
            start = time.time()
            _ = embedder.embed_from_file(args.image)
            elapsed = (time.time() - start) * 1000
            times.append(elapsed)
            print(f"   반복 {i+1}/{num_iterations}: {elapsed:.2f}ms")
        
        avg_time = np.mean(times)
        std_time = np.std(times)
        min_time = np.min(times)
        max_time = np.max(times)
        
        print()
        print(f"📊 벤치마크 결과 ({num_iterations}회):")
        print(f"   평균: {avg_time:.2f}ms")
        print(f"   표준편차: {std_time:.2f}ms")
        print(f"   최소: {min_time:.2f}ms")
        print(f"   최대: {max_time:.2f}ms")
        print(f"   FPS: {1000/avg_time:.2f}")
        print()
    
    # CUDA 메모리 정보 (CUDA 사용 시)
    if embedder._torch_device.type == "cuda":
        device_id = embedder._torch_device.index if embedder._torch_device.index is not None else 0
        memory_allocated = torch.cuda.memory_allocated(device_id) / 1024**3
        memory_reserved = torch.cuda.memory_reserved(device_id) / 1024**3
        print(f"💾 CUDA 메모리 사용량:")
        print(f"   할당: {memory_allocated:.2f}GB")
        print(f"   예약: {memory_reserved:.2f}GB")
    print()
    
    print("=" * 70)
    print("✅ 테스트 완료")
    print("=" * 70)

