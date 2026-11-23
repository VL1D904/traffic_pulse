from extract.consumer import Consumer
from transform.transforms_manager import TransformsManager
import asyncio


class ETLPipeline:
    def __init__(self):
        self.extract_consumer = Consumer()
        self.transform_managers = TransformsManager()

    async def process(self):
        try:
            await self.extract_consumer.start()
            async for raw_track_contract in self.extract_consumer.listening():
                self.transform_managers.transform(raw_track_contract)
        finally:
            self.extract_consumer.stop()

async def main():
    pipeline = ETLPipeline()
    await pipeline.process()
        


if __name__ == "__main__":
    asyncio.run(main())