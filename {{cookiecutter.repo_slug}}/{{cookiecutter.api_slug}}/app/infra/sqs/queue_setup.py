# Modified by: {{ cookiecutter.author_name }}
"""Idempotent local queue bootstrap — creates the main queue and its DLQ redrive policy."""


async def bootstrap_queues() -> None:
    """Create the main queue and DLQ if absent and wire the redrive policy between them."""
    raise NotImplementedError
