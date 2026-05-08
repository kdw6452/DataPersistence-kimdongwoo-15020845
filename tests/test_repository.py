import pytest
from src.repository import JsonRepository
from src.exceptions import RecordNotFoundError


@pytest.fixture
def repo(tmp_path):
    return JsonRepository("test_items", data_dir=str(tmp_path))


# ── Create ────────────────────────────────────────────────────────────────────

def test_create_returns_record_with_auto_fields(repo):
    record = repo.create({"name": "항목A", "description": "설명A"})
    assert record["id"]
    assert record["name"] == "항목A"
    assert record["description"] == "설명A"
    assert record["created_at"]
    assert record["updated_at"]


def test_create_description_optional(repo):
    record = repo.create({"name": "이름만"})
    assert record["description"] == ""


def test_create_persists_to_file(repo):
    repo.create({"name": "저장확인"})
    # 새 인스턴스로 읽어도 데이터가 남아있어야 한다
    repo2 = JsonRepository("test_items", data_dir=str(repo._path.parent))
    assert len(repo2.read_all()) == 1


# ── Read ──────────────────────────────────────────────────────────────────────

def test_read_returns_created_record(repo):
    created = repo.create({"name": "읽기 테스트", "description": "desc"})
    found = repo.read(created["id"])
    assert found == created


def test_read_not_found_raises(repo):
    with pytest.raises(RecordNotFoundError):
        repo.read("존재하지-않는-id")


def test_read_all_empty(repo):
    assert repo.read_all() == []


def test_read_all_returns_all(repo):
    repo.create({"name": "항목1"})
    repo.create({"name": "항목2"})
    assert len(repo.read_all()) == 2


# ── Update ────────────────────────────────────────────────────────────────────

def test_update_changes_field(repo):
    created = repo.create({"name": "원본", "description": "원래 설명"})
    updated = repo.update(created["id"], {"name": "수정됨"})
    assert updated["name"] == "수정됨"
    assert updated["description"] == "원래 설명"


def test_update_refreshes_updated_at(repo):
    created = repo.create({"name": "항목"})
    updated = repo.update(created["id"], {"name": "변경"})
    assert updated["updated_at"] >= created["updated_at"]


def test_update_cannot_overwrite_id(repo):
    created = repo.create({"name": "항목"})
    original_id = created["id"]
    updated = repo.update(created["id"], {"id": "가짜-id", "name": "변경"})
    assert updated["id"] == original_id


def test_update_cannot_overwrite_created_at(repo):
    created = repo.create({"name": "항목"})
    original_ts = created["created_at"]
    updated = repo.update(created["id"], {"created_at": "2000-01-01"})
    assert updated["created_at"] == original_ts


def test_update_not_found_raises(repo):
    with pytest.raises(RecordNotFoundError):
        repo.update("존재하지-않는-id", {"name": "변경"})


# ── Delete ────────────────────────────────────────────────────────────────────

def test_delete_removes_record(repo):
    created = repo.create({"name": "삭제 대상"})
    repo.delete(created["id"])
    with pytest.raises(RecordNotFoundError):
        repo.read(created["id"])


def test_delete_not_found_raises(repo):
    with pytest.raises(RecordNotFoundError):
        repo.delete("존재하지-않는-id")


def test_delete_does_not_affect_others(repo):
    a = repo.create({"name": "A"})
    b = repo.create({"name": "B"})
    repo.delete(a["id"])
    assert repo.read(b["id"])["name"] == "B"
