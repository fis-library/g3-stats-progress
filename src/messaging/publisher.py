import logging

from django.conf import settings
from kombu import Connection
from kombu.pools import producers

from src.messaging.broker import events_exchange
from src.messaging.envelope import Envelope

log = logging.getLogger(__name__)

connection = Connection(settings.RABBITMQ_URL,transport_options={"confirm_publish": True})

def publish(msg: Envelope) -> None:
    try:
        with producers[connection].acquire(block=True, timeout=5) as producer:
            producer.publish(
                msg.to_dict(),
                exchange=events_exchange,
                routing_key=msg.type,
                declare=[events_exchange],
                serializer="json",
                delivery_mode=2,
                message_id=msg.id,
                retry=True,
                retry_policy={"max_retries": 3},
            )
    except Exception:
        log.exception("Failed to publish: %s", msg.to_dict())