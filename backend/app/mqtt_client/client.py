import json
import asyncio
from typing import Callable, Optional

import paho.mqtt.client as mqtt

from app.core.config import settings


class MQTTClient:
    def __init__(self):
        self.client = mqtt.Client()
        self.client.on_connect = self._on_connect
        self.client.on_message = self._on_message
        self._connected = False
        self._message_handler: Optional[Callable] = None

    def _on_connect(self, client, userdata, flags, rc):
        if rc == 0:
            self._connected = True
            print(f"MQTT connected to {settings.mqtt_broker}:{settings.mqtt_port}")
            self.client.subscribe("agv/+/status")
        else:
            print(f"MQTT connection failed: {rc}")

    def _on_message(self, client, userdata, msg):
        if self._message_handler:
            self._message_handler(msg.topic, msg.payload)

    def connect(self):
        self.client.connect(settings.mqtt_broker, settings.mqtt_port, 60)
        self.client.loop_start()

    def disconnect(self):
        self.client.loop_stop()
        self.client.disconnect()

    def publish_command(self, agv_id: int, command: str, payload: dict = None):
        topic = f"agv/{agv_id}/command"
        data = {"command": command}
        if payload:
            data.update(payload)
        self.client.publish(topic, json.dumps(data))

    def set_message_handler(self, handler: Callable):
        self._message_handler = handler

    @property
    def connected(self):
        return self._connected


mqtt_client = MQTTClient()
