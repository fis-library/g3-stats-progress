from django.conf import settings
from django.core.management.base import BaseCommand
from kombu import Connection

from src.messaging.consumer import EventsBroker


class Command(BaseCommand):
    help = "Consume los eventos de RabbitMQ"

    def handle(self, *args, **options):
        with Connection(settings.RABBITMQ_URL) as conn:
            print("Start events processor")
            EventsBroker(conn).run()