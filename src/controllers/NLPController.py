import logging

from models.db_schemes import DataChunk
from stores.llm.LLMEnums import DocumentTypeEnum

from .BaseController import BaseController

logger = logging.getLogger(__name__)


class NLPController(BaseController):
    def __init__(
        self, generation_client: str, embedding_client: str, vector_db_client: str
    ):
        super().__init__()
        self.vector_db_client = vector_db_client
        self.generation_client = generation_client
        self.embedding_client = embedding_client

    def create_collection_name(self, project_id: str):
        return f"collection_{project_id}".strip()

    def reset_collection(self, project_id: str):
        collection_name = self.create_collection_name(project_id)
        self.vector_db_client.delete_collection(collection_name)
        logger.info(f"Collection {collection_name} has been reset.")

    def get_collection_info(self, project_id: str):
        collection_name = self.create_collection_name(project_id)
        return self.vector_db_client.get_collection_info(collection_name)

    def add_documents_to_collection(
        self,
        project_id: str,
        chunks: list[DataChunk],
        records_ids: list[int],
        do_reset: bool = False,
    ):
        collection_name = self.create_collection_name(project_id)
        # manage items
        texts = [chunk.chunk_text for chunk in chunks]
        metadata = [chunk.chunk_metadata for chunk in chunks]
        vectors = [
            self.embedding_client.embed_text(
                text, document_type=DocumentTypeEnum.DOCUMENT.value
            )
            for text in texts
        ]

        # create collection if it doesn't exist
        if not self.vector_db_client.is_collection_existed(collection_name):
            self.vector_db_client.create_collection(
                collection_name=collection_name,
                embedding_size=self.embedding_client.embedding_size,
                do_reset=do_reset,
            )

        # insert into vector database
        self.vector_db_client.insert_many(
            collection_name=collection_name,
            texts=texts,
            metadata=metadata,
            vectors=vectors,
            record_ids=records_ids,
        )
        return True

    def search_vector_db_collection(
        self, project_id: str, query: str, top_k: int = 5
    ) -> list:
        # create collection name based on project_id
        collection_name = self.create_collection_name(project_id)
        # Embed the query
        query_vector = self.embedding_client.embed_text(
            query, document_type=DocumentTypeEnum.QUERY.value
        )
        # Search in the vector database
        search_results = self.vector_db_client.search_by_vector(
            collection_name=collection_name, vector=query_vector, limit=top_k
        )
        # Return the search results
        return [
            result.model_dump(mode="json", exclude_none=True) for result in search_results
        ]

    def answer_rag_question(
        self, project_id: str, query: str, top_k: int = 5
    ) -> str | None:
        # Search for relevant documents in the vector database
        search_results = self.search_vector_db_collection(
            project_id=project_id, query=query, top_k=top_k
        )
        if not search_results:
            logger.warning(
                f"No relevant documents found for project_id: {project_id} and query: {query}"
            )
            return None
        # Extract the text from the search results
        context = " ".join(
            [
                result["payload"]["text"]
                for result in search_results
                if "payload" in result and "text" in result["payload"]
            ]
        )
        # Generate an answer using the generation client
        answer = self.generation_client.generate_answer(question=query, context=context)
        return answer
