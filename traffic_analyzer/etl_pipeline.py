from extract.consumer import Consumer
from transform.transforms_manager import TransformsManager
from transform.create_track_transform import CreateTrackTransform
from transform.calculate_metrics_transform import CalculateMetricsTransform
from transform.save_track_state_transform import SaveTrackStateTransform
from load.load_manager import LoadManager
from load.database_sink import DatabaseSink
from load.handler_track_load import HandlerTrackLoad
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
        )
        self.load_manager = LoadManager(
            DatabaseSink(),
            HandlerTrackLoad()
        )
        self.sleep_time = 60

    async def load_data(self) -> None:
        await self.load_manager.start()
        try:
            while True:
                await asyncio.sleep(self.sleep_time)
                await self.load_manager.load_data()
        finally:
            await self.load_manager.stop()                

    async def extract_and_transform_data(self) -> None:
        await self.extract_consumer.start()
        try:
            async for raw_track_contract in self.extract_consumer.listening():
                self.transform_managers.transform(raw_track_contract)
        finally:
            await self.extract_consumer.stop()

async def main() -> None:
    pipeline = ETLPipeline()
    await asyncio.gather(
        pipeline.extract_and_transform_data(),
        pipeline.load_data()
    )
        


if __name__ == "__main__":
    asyncio.run(main())