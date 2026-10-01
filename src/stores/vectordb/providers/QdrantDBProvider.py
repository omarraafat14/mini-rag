import logging
from typing import Annotated
from uuid import uuid4

from qdrant_client import QdrantClient, models

from models.db_schemes import RetrievedDocument

from ..VectorDBEnums import DistanceMethodEnums
from ..VectorDBInterface import VectorDBInterface

logger = logging.getLogger(__name__)


class QdrantDBProvider(VectorDBInterface):
    def __init__(self, db_path: str, distance_method: str):

        self.client = None
        self.db_path = db_path
        self.distance_method = None

        if distance_method == DistanceMethodEnums.COSINE.value:
            self.distance_method = models.Distance.COSINE
        elif distance_method == DistanceMethodEnums.DOT.value:
            self.distance_method = models.Distance.DOT

    def connect(self):
        self.client = QdrantClient(path=self.db_path)

    def disconnect(self):
        if self.client is not None:
            self.client.close()
        self.client = None

    def is_collection_existed(self, collection_name: str) -> bool:
        return self.client.collection_exists(collection_name=collection_name)

    def list_all_collections(self) -> list:
        return self.client.get_collections().collections

    def get_collection_info(self, collection_name: str) -> dict:
        collection_info = self.client.get_collection(collection_name=collection_name)
        return collection_info.model_dump()

    def delete_collection(self, collection_name: str):
        if self.is_collection_existed(collection_name):
            return self.client.delete_collection(collection_name=collection_name)

    def create_collection(
        self, collection_name: str, embedding_size: int, do_reset: bool = False
    ):
        if do_reset:
            self.delete_collection(collection_name)
        if not self.is_collection_existed(collection_name):
            self.client.create_collection(
                collection_name,
                vectors_config=models.VectorParams(
                    size=embedding_size, distance=self.distance_method
                ),
            )
            return True
        return False

    def insert_one(
        self,
        collection_name: str,
        text: str,
        vector: list,
        metadata: Annotated[dict, None],
        record_id: Annotated[str, None],
    ):
        if not self.is_collection_existed(collection_name):
            logger.error(
                f"Can not insert new record to non-existed collection: {collection_name}"
            )
            return False
        try:
            self.client.upload_points(
                collection_name=collection_name,
                points=[
                    models.PointStruct(
                        id=record_id or str(uuid4()),
                        vector=vector,
                        payload={"text": text, "metadata": metadata},
                    )
                ],
                wait=True,
            )
        except Exception as e:
            logger.error(f"Error while inserting batch: {e}")
            return False

        return True

    def insert_many(
        self,
        collection_name: str,
        texts: list,
        vectors: list,
        metadata: Annotated[list, None],
        record_ids: Annotated[list, None],
        batch_size: int = 50,
    ):

        if metadata is None:
            metadata = [None] * len(texts)

        if record_ids is None:
            record_ids = list(range(len(texts)))

        expected_length = len(texts)
        if not all(
            len(items) == expected_length for items in (vectors, metadata, record_ids)
        ):
            raise ValueError(
                "texts, vectors, metadata, and record_ids must have the same length"
            )

        if not self.is_collection_existed(collection_name):
            logger.error(
                f"Can not insert new records to non-existed collection: {collection_name}"
            )
            return False

        for i in range(0, len(texts), batch_size):
            batch_end = i + batch_size

            batch_texts = texts[i:batch_end]
            batch_vectors = vectors[i:batch_end]
            batch_metadata = metadata[i:batch_end]
            batch_record_ids = record_ids[i:batch_end]

            batch_points = [
                models.PointStruct(
                    id=batch_record_ids[x],
                    vector=batch_vectors[x],
                    payload={"text": batch_texts[x], "metadata": batch_metadata[x]},
                )
                for x in range(len(batch_texts))
            ]

            try:
                self.client.upload_points(
                    collection_name=collection_name,
                    points=batch_points,
                    wait=True,
                )
            except Exception as e:
                logger.error(f"Error while inserting batch: {e}")
                return False

        return True

    def search_by_vector(self, collection_name: str, vector: list, limit: int = 5):

        response = self.client.query_points(
            collection_name=collection_name,
            query=vector,
            limit=limit,
        )
        if not response or not response.points:
            logger.warning(
                f"No results found for collection: {collection_name} with the given vector."
            )
            return []
        return [
            RetrievedDocument(
                text=result.payload.get("text", ""),
                score=result.score,
            )
            for result in response.points
        ]
