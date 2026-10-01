from bson import ObjectId
from pymongo import InsertOne

from .BaseDataModel import BaseDataModel
from .db_schemes import DataChunk
from .enums.DatabaseEnum import DatabaseEnum


class ChunkModel(BaseDataModel):
    def __init__(self, db_client: object):
        super().__init__(db_client)
        self.collection = self.db_client[DatabaseEnum.COLLECTION_CHUNK_NAME.value]

    @classmethod
    async def create_instance(cls, db_client: object):
        instance = cls(db_client)
        await instance.create_indexes()
        return instance

    async def create_indexes(self):
        indexes = DataChunk.get_indexes()
        for index in indexes:
            await self.collection.create_index(
                index["fields"], unique=index["unique"], name=index["name"]
            )

    async def create_chunk(self, chunk: DataChunk) -> DataChunk:
        chunk_dict = chunk.model_dump(by_alias=True, exclude_none=True)
        result = await self.collection.insert_one(chunk_dict)
        chunk.id = result.inserted_id
        return chunk

    async def get_chunks_by_id(self, chunk_id: str) -> DataChunk | None:
        result = await self.collection.find_one({"id": ObjectId(chunk_id)})
        if result:
            return DataChunk.model_validate(result)
        return None

    async def create_bulk_chunks(
        self,
        chunks: list[DataChunk],
        batch_size: int = 100,
    ) -> int:
        for i in range(0, len(chunks), batch_size):
            batch = chunks[i : i + batch_size]
            operations = [
                InsertOne(chunk.model_dump(by_alias=True, exclude_none=True))
                for chunk in batch
            ]
            await self.collection.bulk_write(operations)

        return len(chunks)

    async def delete_chunks_by_project_id(self, project_id: ObjectId) -> int:
        result = await self.collection.delete_many({"chunk_project_id": project_id})
        return result.deleted_count

    async def get_chunks_by_project_id(
        self, project_id: ObjectId, page_no: int = 1, page_size: int = 100
    ) -> list[DataChunk]:
        cursor = (
            self.collection.find({"chunk_project_id": project_id})
            .skip((page_no - 1) * page_size)
            .limit(page_size)
        )
        chunks = []
        async for document in cursor:
            chunks.append(DataChunk.model_validate(document))
        return chunks
