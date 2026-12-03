from load.database_sink import DatabaseSink
from load.handler_track_load import HandlerTrackLoad


class LoadManager:
    def __init__(self,
                 database_sink: DatabaseSink,
                 handler_load: HandlerTrackLoad):
        self.database_sink: DatabaseSink = database_sink
        self.handler_load: HandlerTrackLoad = handler_load

    async def start(self) -> None:
        await self.database_sink.connect()

    async def stop(self) -> None:
        await self.database_sink.close()

    async def load_data(self) -> None:
        tracks = self.handler_load.load_tracks()
        await self.database_sink.load(tracks)