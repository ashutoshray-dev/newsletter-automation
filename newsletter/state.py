"""Pipeline state and pydantic schemas for structured extraction.

``appState`` is the LangGraph state dict passed between nodes. The
``BaseModel`` schemas are bound to the Ollama extractor models via
``with_structured_output`` so the scraper can return typed video /
product metadata instead of raw text.
"""

from typing import TypedDict, Annotated, List

from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages
from pydantic import BaseModel, Field
import operator


class appState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    video_transcripts: Annotated[list[str], operator.add]
    video_id: Annotated[list[str], operator.add]
    video_url: list[str]
    video_title: list[str]
    video_thumbnail: list[str]
    post_url: list[str]
    fin_content: str
    product_name: list[str]
    product_tagline: list[str]
    product_url: list[str]


class transcript_url(BaseModel):
    script: str = Field(description="The full description of the video.")


class video_id(BaseModel):
    video_id: list[str] = Field(description="The video id of the mentioned video.")
    url: list[str] = Field(description="The direct url to the video.")
    title: list[str] = Field(description="The title of the video.")
    thumbnail: list[str] = Field(description="The url to the thumbnail of the video.")


class product_info(BaseModel):
    name: list[str] = Field(description="The name of the product.")
    tagline: list[str] = Field(description="The tagline of the product.")
    url: list[str] = Field(description="The url of the product.")