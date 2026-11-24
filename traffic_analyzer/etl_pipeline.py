from extract.consumer import Consumer
from transform.transforms_manager import TransformsManager
from transform.create_track_transform import CreateTrackTransform
from transform.calculate_metrics_transform import CalculateMetricsTransform
from transform.save_track_state_transform import SaveTrackStateTransform
import asyncio


class ETLPipeline:
    def __init__(self):
        self.extract_consumer = Consumer()
        self.transform_managers = TransformsManager(
            [
                CreateTrackTransform(),
                CalculateMetricsTransform(),
                SaveTrackStateTransform()
            ]
        )

    async def process(self):
        try:
            await self.extract_consumer.start()
            async for raw_track_contract in self.extract_consumer.listening():
                self.transform_managers.transform(raw_track_contract)
        finally:
            await self.extract_consumer.stop()

async def main():
    pipeline = ETLPipeline()
    await pipeline.process()
        


if __name__ == "__main__":
    asyncio.run(main())