from pydantic import BaseModel


class Prompt(BaseModel):
    tag: str
    description: str
    content: str
