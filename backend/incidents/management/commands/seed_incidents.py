from argparse import ArgumentParser

from django.core.management.base import BaseCommand
from django.db import transaction

from incidents.domain.choices import Priority, Status
from incidents.models import Incident

INCIDENTS = [
    ("I-001", "M01", "Заказы не передаются", Priority.S1, Status.OPEN),
    ("I-002", "M02", "Не грузится меню", Priority.S2, Status.IN_PROGRESS),
    ("I-003", "M01", "Опечатка в каталоге", Priority.S3, Status.RESOLVED),
]


class Command(BaseCommand):
    help = "Добавить недостающие тестовые инциденты."

    def add_arguments(self, parser: ArgumentParser) -> None:
        parser.add_argument(
            "--reset",
            action="store_true",
            help="Восстановить исходные статусы и поля.",
        )

    @transaction.atomic
    def handle(self, *args, **options) -> None:
        save = (
            Incident.objects.update_or_create
            if options["reset"]
            else Incident.objects.get_or_create
        )
        for pk, outlet_id, title, priority, status in INCIDENTS:
            save(
                pk=pk,
                defaults={
                    "outlet_id": outlet_id,
                    "title": title,
                    "priority": priority,
                    "status": status,
                },
            )
        self.stdout.write(self.style.SUCCESS("Тестовые инциденты готовы."))
