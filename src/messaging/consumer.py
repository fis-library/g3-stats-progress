import logging

from django.db import IntegrityError, close_old_connections
from django_mongodb_backend import transaction
from kombu import Queue, binding
from kombu.message import Message
from kombu.mixins import ConsumerMixin

from src.messaging.broker import events_exchange
from src.messaging.envelope import Envelop
from src.messaging.models import ProcessedMessage
from src.progress.handlers import HANDLERS as PROGRESS_HANDLERS

log = logging.getLogger(__name__)

dlq = Queue("stats-progress.events.dlq", durable=True, queue_arguments= {"x-queue-type": "quorum"} )

queue = Queue(
    "stats-progress.events",
    durable=True,
    bindings=[
        binding(events_exchange, routing_key=type)
        for type in sorted({t for t in PROGRESS_HANDLERS})
    ],
    queue_arguments={
        "x-queue-type": "quorum",
        "x-delivery-limit": 3,
        "x-delayed-retry-type": "failed",
        "x-delayed-retry-min":10000,
        "x-dead-letter-exchange": "",
        "x-dead-letter-routing-key": dlq.name,
    },
)

def distribute(msg:Envelop) -> None:
    processed = ProcessedMessage.objects.filter(message_id=msg.id).exists()
    print("Distributing")

    if processed: return


    try:
        with transaction.atomic():
            handler = PROGRESS_HANDLERS.get(msg.type)
            print(handler)
            if handler:
                handler(msg)
            ProcessedMessage.objects.create(message_id=msg.id)
    except IntegrityError:
        if not processed:
            raise

class EventsBroker(ConsumerMixin):
    def __init__(self, connection):
        self.connection = connection

    def get_consumers(self, Consumer, channel):
        dlq(channel).declare()
        return [Consumer(
            [queue],
            callbacks=[self.process],
            accept=["json"],
            prefetch_count=10,
        )]

    def process(self, body, msg: Message) -> None:
        close_old_connections()
        print("AAAAAAAAAAA")
        try:
            distribute(Envelop.from_dict(body))
        except Exception as e:
            log.exception(body)
            msg.reject()
        else:
            msg.ack()
