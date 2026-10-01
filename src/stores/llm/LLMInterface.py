from abc import ABC, abstractmethod
from typing import Annotated


class LLMInterface(ABC):
    """
    1- embedding model
    2- Generation model
    """

    @abstractmethod
    def set_generation_model(self, model_id: str):
        pass

    @abstractmethod
    def set_embedding_model(self, model_id: str, embedding_size: int):
        pass

    @abstractmethod
    def generate_text(
        self,
        prompt: str,
        chat_history: Annotated[list, []],
        max_output_tokens: Annotated[int, None],
        temperature: Annotated[float, None],
    ):
        pass

    @abstractmethod
    def embed_text(self, text: str, document_type: Annotated[str, None]):
        pass

    @abstractmethod
    def construct_prompt(self, prompt: str, role: str):
        pass
