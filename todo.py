#!/usr/bin/env python3
"""قائمة مهام بسيطة تحفظ بياناتها محليًا في ملف JSON."""
from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path

DATA_FILE = Path(__file__).with_name("tasks.json")


def load_tasks() -> list[dict]:
    if not DATA_FILE.exists():
        return []
    try:
        data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        if not isinstance(data, list):
            raise ValueError("صيغة البيانات غير صحيحة")
        return data
    except (json.JSONDecodeError, ValueError) as exc:
        raise SystemExit(f"تعذّر قراءة ملف المهام: {exc}")


def save_tasks(tasks: list[dict]) -> None:
    DATA_FILE.write_text(json.dumps(tasks, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def add_task(title: str) -> None:
    title = title.strip()
    if not title:
        raise SystemExit("اكتب وصفًا للمهمة.")
    tasks = load_tasks()
    task_id = max((task["id"] for task in tasks), default=0) + 1
    tasks.append({"id": task_id, "title": title, "done": False,
                  "created_at": datetime.now().isoformat(timespec="seconds")})
    save_tasks(tasks)
    print(f"تمت إضافة المهمة رقم {task_id}: {title}")


def list_tasks() -> None:
    tasks = load_tasks()
    if not tasks:
        print("لا توجد مهام بعد. أضف مهمة باستخدام: python3 todo.py add \"وصف المهمة\"")
        return
    print("قائمة المهام:")
    for task in tasks:
        marker = "✓" if task["done"] else " "
        print(f"{task['id']:>3}. [{marker}] {task['title']}")


def update_task(task_id: int, *, done: bool | None = None, delete: bool = False) -> None:
    tasks = load_tasks()
    for index, task in enumerate(tasks):
        if task["id"] == task_id:
            if delete:
                removed = tasks.pop(index)
                save_tasks(tasks)
                print(f"تم حذف المهمة: {removed['title']}")
            else:
                task["done"] = bool(done)
                save_tasks(tasks)
                state = "مكتملة" if done else "غير مكتملة"
                print(f"تم تحديث المهمة {task_id}: {state}")
            return
    raise SystemExit(f"لم أجد مهمة بالرقم {task_id}.")


def main() -> None:
    parser = argparse.ArgumentParser(description="قائمة مهام عربية بسيطة تحفظ بياناتك محليًا.")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list", help="عرض كل المهام")
    add = commands.add_parser("add", help="إضافة مهمة")
    add.add_argument("title", help="وصف المهمة")
    done = commands.add_parser("done", help="تحديد مهمة كمكتملة")
    done.add_argument("id", type=int, help="رقم المهمة")
    undo = commands.add_parser("undo", help="إعادة فتح مهمة مكتملة")
    undo.add_argument("id", type=int, help="رقم المهمة")
    delete = commands.add_parser("delete", help="حذف مهمة")
    delete.add_argument("id", type=int, help="رقم المهمة")
    args = parser.parse_args()
    if args.command == "list":
        list_tasks()
    elif args.command == "add":
        add_task(args.title)
    elif args.command == "done":
        update_task(args.id, done=True)
    elif args.command == "undo":
        update_task(args.id, done=False)
    elif args.command == "delete":
        update_task(args.id, delete=True)


if __name__ == "__main__":
    main()
