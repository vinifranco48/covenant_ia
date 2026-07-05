from framework.schemas.prompt import Prompt


def create_prompt(
    tag: str,
    description: str,
    content: str
) -> Prompt:

    return Prompt(
        tag=tag,
        description=description,
        content=content
    )
