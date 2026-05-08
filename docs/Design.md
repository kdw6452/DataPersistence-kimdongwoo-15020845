# Design: 데이터 영속성 처리 PoC 기술 설계

**버전:** 1.0  
**작성일:** 2026-05-08  
**참조:** [PRD.md](PRD.md) · [plan.md](plan.md)

---

## 1. 디렉토리 구조

```
DataPersistence_PoC/
├── src/
│   ├── repository.py      # BaseRepository ABC + JsonRepository 구현체
│   ├── models.py          # Item dataclass
│   └── exceptions.py      # RecordNotFoundError
├── tests/
│   └── test_repository.py
├── data/                  # 런타임 JSON 파일 저장 (gitignore 대상)
├── docs/
│   ├── PRD.md
│   ├── plan.md
│   └── Design.md
└── main.py                # 사용 예시 진입점
```

---

## 2. 모듈 설계

### 2.1 `src/exceptions.py`

```python
class RecordNotFoundError(Exception):
    """요청한 ID의 레코드가 존재하지 않을 때 발생."""
    pass
```

### 2.2 `src/models.py`

```python
from dataclasses import dataclass, field
from datetime import datetime
import uuid

@dataclass
class Item:
    name: str
    description: str
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())
```

- `id`, `created_at`, `updated_at`은 생성 시 자동 부여되며 호출자가 직접 지정하지 않는다.
- `dict()` 직렬화는 `dataclasses.asdict(item)`으로 처리한다.

### 2.3 `src/repository.py`

#### BaseRepository (ABC)

```python
from abc import ABC, abstractmethod

class BaseRepository(ABC):
    @abstractmethod
    def create(self, data: dict) -> dict: ...

    @abstractmethod
    def read(self, record_id: str) -> dict: ...

    @abstractmethod
    def read_all(self) -> list[dict]: ...

    @abstractmethod
    def update(self, record_id: str, data: dict) -> dict: ...

    @abstractmethod
    def delete(self, record_id: str) -> None: ...
```

#### JsonRepository

| 메서드 | 동작 |
|--------|------|
| `create(data)` | UUID / 타임스탬프 부여 → `_save()` |
| `read(id)` | `_load()` → ID 조회 → 없으면 `RecordNotFoundError` |
| `read_all()` | `_load()` → 전체 값 목록 반환 |
| `update(id, data)` | `_load()` → 필드 부분 병합 → `updated_at` 갱신 → `_save()` |
| `delete(id)` | `_load()` → ID 제거 → `_save()` |
| `_load()` *(private)* | JSON 파일 읽기 → `dict` 반환 (파일 없으면 `{}`) |
| `_save(records)` *(private)* | 임시 파일 쓰기 → `os.replace()` (원자적 교체) |

---

## 3. 데이터 흐름

```
호출자
  │
  ▼
JsonRepository.create / read / update / delete
  │
  ├─▶ _load()  ──▶ JSON 파일 읽기 ──▶ dict 반환
  │
  ├─▶ 비즈니스 로직 (UUID 부여, 타임스탬프 갱신, 필드 병합, 레코드 제거)
  │
  └─▶ _save()  ──▶ 임시 파일(.tmp) 쓰기 ──▶ os.replace() ──▶ 원본 파일 교체
```

---

## 4. 저장 형식

파일 경로: `data/{collection}.json`

```json
{
  "550e8400-e29b-41d4-a716-446655440000": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "샘플 항목",
    "description": "설명 텍스트",
    "created_at": "2026-05-08T10:00:00.000000",
    "updated_at": "2026-05-08T10:00:00.000000"
  }
}
```

- 최상위 키: `id` 값 (빠른 조회를 위한 dict 구조)
- `indent=2` 적용으로 사람이 읽을 수 있게 유지 (PRD NF-03)

---

## 5. 원자적 쓰기 전략

쓰기 도중 프로세스가 종료되어도 기존 파일이 손상되지 않도록 임시 파일을 사용한다.

```
1. data/items.json.tmp 에 새 내용 쓰기
2. os.replace("data/items.json.tmp", "data/items.json")
   → OS 수준 원자적 rename, 중간 상태 없음
```

---

## 6. 오류 처리 정책

| 상황 | 처리 |
|------|------|
| 존재하지 않는 ID로 read / update / delete | `RecordNotFoundError` 발생 |
| JSON 파일 미존재 (첫 실행) | `_load()`가 빈 dict 반환, 오류 없음 |
| JSON 파싱 실패 (파일 손상) | `json.JSONDecodeError` 그대로 전파 (PoC 범위 외) |

---

## 7. 확장 고려사항

이 PoC 범위 밖이지만, 인터페이스(`BaseRepository`)를 유지하면 아래 교체가 코드 변경 없이 가능하다.

- `SqliteRepository` — SQLite 파일 기반
- `PostgresRepository` — PostgreSQL 연결
- `InMemoryRepository` — 테스트용 메모리 저장소
