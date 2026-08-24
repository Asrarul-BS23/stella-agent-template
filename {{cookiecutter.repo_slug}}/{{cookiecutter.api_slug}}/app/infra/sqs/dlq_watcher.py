# Modified by: {{ cookiecutter.author_name }}
"""Dead-letter watcher — surfaces poison messages instead of letting them rot silently."""


async def watch_dlq() -> None:
    """Log the depth of the dead-letter queue on a slow loop."""
    raise NotImplementedError
