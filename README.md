# AI Vehicle Re-Identification System

ITS(지능형교통시스템)에서 활용하는 차량 재식별(Re-ID) 및 유사 차량 검색 시스템

## Overview

교통 인프라에서 촬영된 차량 이미지를 분석하여:
- 차량 번호 인식 오류 보정
- 동일 차량 재식별 (Vehicle Re-ID)
- 유사 차량 검색

## Features

- **Vehicle Re-ID**: FastReID 기반 차량 재식별
- **Object Detection**: OpenVINO 기반 차량 검출
- **Vector Search**: FAISS 기반 유사 차량 검색
- **Image Similarity**: CLIP 모델 기반 이미지 유사도 분석
- **OCR Correction**: 한글 번호판 혼동 문자 자동 보정 (0↔O, 서↔셔 등)
- **MCP Integration**: AI 에이전트와 연동을 위한 MCP 서버

## Architecture

```
Image Input → Vehicle Detection → Feature Extraction → Vector Search
                    ↓                    ↓                   ↓
              OpenVINO            FastReID/CLIP           FAISS
```

### Core Components

| Module | Description |
|--------|-------------|
| `cv/` | Computer Vision 모듈 (Re-ID, Detection, Vector DB) |
| `agent_service.py` | AI 에이전트 서비스 (Ollama/Claude) |
| `tool*_service.py` | MCP 도구 서비스 레이어 |
| `database_service.py` | 데이터베이스 연동 |

## Tech Stack

- **ML/DL**: PyTorch, FastReID, CLIP, OpenVINO
- **Vector DB**: FAISS
- **API**: FastAPI, FastMCP
- **AI Agent**: Ollama (Korean LLM), Claude API
- **Database**: MariaDB/MySQL, SQLAlchemy

## Key Capabilities

### 1. Vehicle Re-Identification
FastReID를 활용한 차량 특징 추출 및 매칭

### 2. Nearby Vehicle Search
연속 촬영 이미지에서 동일 차량 식별

### 3. Similar Vehicle Search
Vector DB 기반 유사 차량 검색 (Top-K)

### 4. OCR Error Correction
번호판 인식 오류 자동 보정
- 숫자/문자 혼동 매핑
- 유사 한글 자동 변환

## Structure

```
ai-vehicle-reid/
├── ai_tools/
│   ├── cv/                 # Computer Vision 모듈
│   │   ├── reid_embedder.py
│   │   ├── simple_vector_db.py
│   │   └── vector_db_manager.py
│   ├── agent_service.py    # AI 에이전트
│   ├── tool1_service.py    # 차량 번호 조회
│   ├── tool2_service.py    # 주변 차량 검색
│   ├── tool3_service.py    # 유사 차량 검색
│   └── database_service.py # DB 연동
└── db/
    └── ai_vhno_create.sql  # 스키마 예시
```

## Requirements

- Python 3.10+
- PyTorch
- OpenVINO (optional, for accelerated inference)
- CUDA (optional, for GPU acceleration)

---

*ITS 프로젝트의 일환으로 개발된 차량 영상 분석 시스템입니다.*
