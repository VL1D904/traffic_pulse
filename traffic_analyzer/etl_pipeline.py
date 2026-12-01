from extract.consumer import Consumer
from transform.transforms_manager import TransformsManager
from transform.create_track_transform import CreateTrackTransform
from transform.calculate_metrics_transform import CalculateMetricsTransform
from transform.save_track_state_transform import SaveTrackStateTransform
from transform.handler_track_health_transform import HandlerTrackHealthTransform
from load.database_sink import DatabaseSink
import asyncio


class ETLPipeline:
    def __init__(self):
        self.extract_consumer = Consumer()
        self.transform_managers = TransformsManager(
            [
                CreateTrackTransform(),
                CalculateMetricsTransform(),
                SaveTrackStateTransform()
            ],
            HandlerTrackHealthTransform()
        )
        self.database_sink = DatabaseSink()

    async def process(self):
        try:
            await self.extract_consumer.start()
            await self.database_sink.connect()
            async for raw_track_contract in self.extract_consumer.listening():
                expired_tracks = self.transform_managers.transform(raw_track_contract)
                await self.database_sink.load(expired_tracks)
        finally:
            await self.extract_consumer.stop()
            await self.database_sink.close()

async def main():
    pipeline = ETLPipeline()
    await pipeline.process()
        


if __name__ == "__main__":
    asyncio.run(main())