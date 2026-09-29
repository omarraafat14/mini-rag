import logging
import os

from langchain_community.document_loaders import PyMuPDFLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from models.enums.ProcessingEnum import ProcessingEnum

from .BaseController import BaseController
from .ProjectController import ProjectController

logger = logging.getLogger(__name__)


class ProcessController(BaseController):
    def __init__(self, project_id: str):
        super().__init__()
        self.project_id = project_id
        self.project_path = ProjectController().get_project_path(project_id)

    def get_file_extension(self, file_id: str) -> str:
        """Return the file extension of the given filename."""
        return os.path.splitext(file_id)[-1] if "." in file_id else ""

    def get_file_loader(self, file_id: str):
        """Return the appropriate file loader based on the file extension."""
        file_extension = self.get_file_extension(file_id)
        file_path = os.path.join(self.project_path, file_id)

        if not os.path.exists(file_path):
            return None

        if file_extension == ProcessingEnum.PDF:
            return PyMuPDFLoader(file_path)
        elif file_extension == ProcessingEnum.TEXT:
            print("processing text file")
            return TextLoader(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_extension}")

    def get_file_content(self, file_id: str) -> list | None:
        """Return the content of the file as a list of documents."""
        loader = self.get_file_loader(file_id)
        return loader.load() if loader else None

    def process_file_content(
        self, file_id: str, chunk_size: int = 100, overlap_size: int = 20
    ) -> list:
        """Process the file content by splitting it into chunks."""
        documents = self.get_file_content(file_id)
        if not documents:
            logger.error(f"Error while processing file {file_id}")
        file_content_texts = [doc.page_content for doc in documents]
        file_content_meta = [doc.metadata for doc in documents]

        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=overlap_size,
            length_function=len,
        )
        chunks = text_splitter.create_documents(
            texts=file_content_texts,
            metadatas=file_content_meta,
        )
        return chunks
        return text_splitter.split_documents(documents)
