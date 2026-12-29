from kombu import Exchange

events_exchange = Exchange("events", type="topic", durable = True)