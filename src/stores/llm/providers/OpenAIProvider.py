import logging
from typing import Annotated

from openai import OpenAI

from ..LLMEnums import OPenAIEnums
from ..LLMInterface import LLMInterface

logger = logging.getLogger(__name__)


class OpenAIProvider(LLMInterface):
    def __int__(
        self,
        api_key: str,
        api_url: Annotated[str, None],
        default_input_max_characters: int = 1000,
        default_output_max_output_token: int = 1000,
        default_generation_temperature: float = 0.1,
    ):
        self.api_key = api_key
        self.api_url = api_url
        self.default_input_max_characters = default_input_max_characters
        self.default_output_max_output_token = default_output_max_output_token
        self.default_generation_temperature = default_generation_temperature

        self.generation_model_id = None

        self.embedding_model_id = None
        self.embedding_size = None

        self.client = OpenAI(
            api_key=self.api_key,
            api_url=self.api_url,
        )

    def set_generation_model(self, model_id: str = "text-embedding-3-small"):
        self.generation_model_id = model_id

    def set_embedding_model(self, model_id: str, embedding_size: int):
        self.embedding_model_id = model_id
        self.embedding_size = embedding_size

    def generate_text(
        self,
        prompt: str,
        chat_history: Annotated[list, []],
        max_output_token: Annotated[int, None],
        temperature: Annotated[float, None],
    ):
        if not self.client:
            logger.error("OpenAI Client model was not set.")
            return
        if not self.generation_model_id:
            logger.error("Generation model was not set.")
            return

        max_output_token = max_output_token or self.default_output_max_output_token
        temperature = temperature or self.default_generation_temperature

        chat_history.append(self.construct_prompt(prompt, OPenAIEnums.USER))

        response = self.client.chat.completions.create(
            model=self.generation_model_id,
            messages=chat_history,
            max_tokens=max_output_token,
            temperature=temperature,
        )
        if (
            not response
            or not response.choices
            or len(response.choices) == 0
            or not response.choices[0].content
        ):
            logger.error("Error While generating text with OpenAI")
            return

        return response.choices[0].message["content"]

    def embed_text(self, text: str, document_type: Annotated[str, None]):
        if not self.client:
            logger.error("OpenAI Client model was not set.")
            return
        if not self.embedding_model_id:
            logger.error("Embedding model was not set.")
            return

        response = self.client.embeddings.create(
            model=self.generation_model_id,
            input=text,
            encoding_format="float",
        )
        if (
            not response
            or not response.data
            or len(response.data) == 0
            or not response.data[0].embedding
        ):
            logger.error("Error While embedding text with OPenAI")
            return

        return response.data[0].embedding

    def construct_prompt(self, prompt: str, role: str):
        return {
            "role": role,
            "content": prompt,
        }
