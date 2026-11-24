from dotenv import load_dotenv
from contracts.raw_track_contract import RawTrackContract
import os
import aiokafka
import json


load_dotenv()


class Consumer:
    def __init__(self):
        self.bootstrap_server = os.getenv("KAFKA_BOOTSTRAP_SERVER")
        self.topic = os.getenv("KAFKA_TOPIC")
        self.consumer = aiokafka.AIOKafkaConsumer(
            self.topic,
            bootstrap_servers=self.bootstrap_server
        )

    async def start(self):
        await self.consumer.start()

    async def stop(self):
        await self.consumer.stop()

    async def listening(self):
        try:
            async for message in self.consumer:
                try:
                    data = json.loads(message.value.decode('utf-8'))
                    track_data = data.get('payload')
                    raw_contract = RawTrackContract(**track_data)
                    yield raw_contract
                except Exception as ex:
                    print(f"Ошибка обработки сообщения {ex}")
        except (json.JSONDecodeError, UnicodeDecodeError) as ex:
            print(f"Ошибка десериализации: {ex}")
        finally:
            await self.stop()