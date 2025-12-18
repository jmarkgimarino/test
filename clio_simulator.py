"""Simple simulator for Clio-like case management focused on adding items.

This script provides a lightweight CLI for adding contacts, matters, and tasks.
All data is stored in a JSON file (default: ``simulator_data.json``) so the
simulator can be run repeatedly without losing progress.
"""
from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path
from typing import Dict, List, Optional


DEFAULT_DATA_FILE = Path("simulator_data.json")


@dataclass
class Contact:
    id: int
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None


@dataclass
class Matter:
    id: int
    title: str
    description: Optional[str] = None
    contact_id: Optional[int] = None


@dataclass
class Task:
    id: int
    title: str
    due_date: Optional[str] = None
    matter_id: Optional[int] = None
    status: str = "open"


class Simulator:
    def __init__(self, data_file: Path = DEFAULT_DATA_FILE):
        self.data_file = data_file
        self.data: Dict[str, List[Dict]] = {
            "contacts": [],
            "matters": [],
            "tasks": [],
        }
        self._load()

    def _load(self) -> None:
        if self.data_file.exists():
            raw = json.loads(self.data_file.read_text())
            for key in ("contacts", "matters", "tasks"):
                self.data[key] = raw.get(key, [])
        else:
            self._save()

    def _save(self) -> None:
        self.data_file.write_text(json.dumps(self.data, indent=2))

    def _next_id(self, key: str) -> int:
        existing = self.data.get(key, [])
        return max((item["id"] for item in existing), default=0) + 1

    def add_contact(self, name: str, email: Optional[str], phone: Optional[str]) -> Contact:
        contact = Contact(
            id=self._next_id("contacts"),
            name=name,
            email=email,
            phone=phone,
        )
        self.data["contacts"].append(asdict(contact))
        self._save()
        return contact

    def add_matter(
        self, title: str, description: Optional[str], contact_id: Optional[int]
    ) -> Matter:
        if contact_id is not None and not any(
            contact["id"] == contact_id for contact in self.data["contacts"]
        ):
            raise ValueError(f"Contact {contact_id} does not exist")
        matter = Matter(
            id=self._next_id("matters"),
            title=title,
            description=description,
            contact_id=contact_id,
        )
        self.data["matters"].append(asdict(matter))
        self._save()
        return matter

    def add_task(
        self, title: str, due_date: Optional[str], matter_id: Optional[int]
    ) -> Task:
        if due_date:
            _validate_due_date(due_date)
        if matter_id is not None and not any(
            matter["id"] == matter_id for matter in self.data["matters"]
        ):
            raise ValueError(f"Matter {matter_id} does not exist")
        task = Task(
            id=self._next_id("tasks"),
            title=title,
            due_date=due_date,
            matter_id=matter_id,
        )
        self.data["tasks"].append(asdict(task))
        self._save()
        return task

    def list_entities(self, entity: str) -> List[Dict]:
        return list(self.data.get(entity, []))


def _validate_due_date(raw: str) -> None:
    try:
        date.fromisoformat(raw)
    except ValueError as exc:
        raise ValueError(
            "Due date must be in ISO format (YYYY-MM-DD)"
        ) from exc


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Simulator for adding Clio-like matters, contacts, and tasks",
    )
    parser.add_argument(
        "--data-file",
        type=Path,
        default=DEFAULT_DATA_FILE,
        help="Path to the JSON data store (default: simulator_data.json)",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    contact_parser = subparsers.add_parser("add-contact", help="Add a contact")
    contact_parser.add_argument("--name", required=True)
    contact_parser.add_argument("--email")
    contact_parser.add_argument("--phone")

    matter_parser = subparsers.add_parser("add-matter", help="Add a matter")
    matter_parser.add_argument("--title", required=True)
    matter_parser.add_argument("--description")
    matter_parser.add_argument("--contact-id", type=int, dest="contact_id")

    task_parser = subparsers.add_parser("add-task", help="Add a task")
    task_parser.add_argument("--title", required=True)
    task_parser.add_argument("--due-date", dest="due_date")
    task_parser.add_argument("--matter-id", type=int, dest="matter_id")

    list_parser = subparsers.add_parser("list", help="List stored entities")
    list_parser.add_argument(
        "entity",
        choices=("contacts", "matters", "tasks"),
        help="Which type of records to display",
    )

    return parser.parse_args()


def main() -> None:
    args = parse_args()
    simulator = Simulator(data_file=args.data_file)

    if args.command == "add-contact":
        contact = simulator.add_contact(args.name, args.email, args.phone)
        print(f"Added contact #{contact.id}: {contact.name}")
    elif args.command == "add-matter":
        matter = simulator.add_matter(args.title, args.description, args.contact_id)
        print(f"Added matter #{matter.id}: {matter.title}")
    elif args.command == "add-task":
        task = simulator.add_task(args.title, args.due_date, args.matter_id)
        print(f"Added task #{task.id}: {task.title}")
    elif args.command == "list":
        records = simulator.list_entities(args.entity)
        if not records:
            print(f"No {args.entity} found")
            return
        for record in records:
            print(json.dumps(record, indent=2))
    else:
        raise ValueError(f"Unknown command: {args.command}")


if __name__ == "__main__":
    main()
