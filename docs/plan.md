# Plan: 데이터 영속성 처리 PoC 구현 계획

**버전:** 1.0  
**작성일:** 2026-05-08  
**참조:** [PRD.md](PRD.md) · [Design.md](Design.md)

---

## 구현 단계

### Phase 1 — 프로젝트 초기화

- [ ] 디렉토리 구조 생성 (`src/`, `tests/`, `data/`)
- [ ] `requirements.txt` 작성 (`pytest`, `mypy`, `flake8`)
- [ ] `.gitignore` 작성 (`data/`, `__pycache__/`, `.mypy_cache/`)
- [ ] `main.py` 진입점 파일 생성 (빈 스켈레톤)

### Phase 2 — 핵심 모듈 구현

**의존성 없음 — 병렬 작업 가능**

- [ ] `src/exceptions.py` — `RecordNotFoundError` 정의
- [ ] `src/models.py` — `Item` dataclass 정의 (id, name, description, created_at, updated_at)

**위 두 모듈 완료 후**

- [ ] `src/repository.py` — `BaseRepository` ABC 정의
- [ ] `src/repository.py` — `JsonRepository` 구현 (create / read / read_all / update / delete)
- [ ] 원자적 쓰기 적용 (`_save` 내 임시 파일 → `os.replace`)

### Phase 3 — 테스트 작성

- [ ] `tests/test_repository.py` — `create` 테스트
- [ ] `tests/test_repository.py` — `read` / `read_all` 테스트
- [ ] `tests/test_repository.py` — `update` 테스트
- [ ] `tests/test_repository.py` — `delete` 테스트
- [ ] `tests/test_repository.py` — 존재하지 않는 ID 접근 시 `RecordNotFoundError` 테스트
- [ ] `tests/test_repository.py` — `created_at` / `updated_at` 자동 부여 검증

### Phase 4 — 통합 및 검증

- [ ] `main.py` 완성 — Create → Read → Update → Delete 전체 흐름 출력
- [ ] `pytest` 전체 통과 확인
- [ ] `flake8` / `mypy` 오류 없음 확인
- [ ] `data/` 디렉토리의 JSON 파일 육안 확인 (PRD 성공 기준 검증)

---

## 우선순위 및 의존성 요약

```
exceptions.py ──┐
                ├──▶ repository.py ──▶ test_repository.py ──▶ main.py
models.py ──────┘
```

---

## 완료 기준

PRD §7 성공 기준을 모두 충족하면 이 PoC는 완료로 간주한다.
