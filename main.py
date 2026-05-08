import sys
sys.stdout.reconfigure(encoding="utf-8")  # Windows 콘솔 UTF-8 출력

from src.repository import JsonRepository
from src.exceptions import RecordNotFoundError


def main() -> None:
    repo = JsonRepository("items")

    print("=" * 40)
    print("[Create]")
    item = repo.create({"name": "첫 번째 항목", "description": "PoC 테스트 데이터"})
    print(f"  생성됨  id  : {item['id']}")
    print(f"           name: {item['name']}")
    print(f"           created_at: {item['created_at']}")

    print("\n[Read]")
    found = repo.read(item["id"])
    print(f"  조회됨: {found['name']}")

    print("\n[Read All]")
    repo.create({"name": "두 번째 항목", "description": "추가 데이터"})
    all_items = repo.read_all()
    for i, it in enumerate(all_items, 1):
        print(f"  [{i}] {it['name']}")

    print("\n[Update]")
    updated = repo.update(item["id"], {"name": "수정된 항목", "description": "업데이트됨"})
    print(f"  수정됨: {updated['name']}")
    print(f"           updated_at: {updated['updated_at']}")

    print("\n[Delete]")
    repo.delete(item["id"])
    print(f"  삭제됨: {item['id']}")
    try:
        repo.read(item["id"])
    except RecordNotFoundError:
        print("  확인: 삭제 후 조회 시 RecordNotFoundError 발생")

    print("=" * 40)
    print("완료. data/items.json 파일을 확인하세요.")


if __name__ == "__main__":
    main()
