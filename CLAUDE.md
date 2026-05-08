# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 프로젝트 개요

JSON 파일 기반 데이터 영속성 처리 PoC. Python으로 구현하며, CRUD 기능을 갖춘 간단한 저장소 레이어를 제공한다.

## 개발 명령어

```bash
# 의존성 설치
pip install -r requirements.txt

# 전체 테스트 실행
pytest

# 단일 테스트 파일 실행
pytest tests/test_repository.py

# 단일 테스트 함수 실행
pytest tests/test_repository.py::test_create_item

# 린트
flake8 src/ tests/

# 타입 체크
mypy src/
```

## 문서

| 문서 | 내용 |
|------|------|
| [docs/PRD.md](docs/PRD.md) | 기능/비기능 요구사항, 성공 기준 |
| [docs/Design.md](docs/Design.md) | 디렉토리 구조, 모듈 설계, 데이터 흐름, 저장 형식, 오류 처리 정책 |
| [docs/plan.md](docs/plan.md) | 구현 단계, 태스크 체크리스트, 모듈 간 의존성 |
