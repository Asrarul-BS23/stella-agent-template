# Modified by: {{ cookiecutter.author_name }}
"""Dev entrypoint — `python run.py` is equivalent to `uvicorn app.main:app --reload`."""

import uvicorn
from dotenv import load_dotenv

if __name__ == "__main__":
    load_dotenv()  # exports .env into os.environ so third-party SDK credential chains see it
    uvicorn.run("app.main:app", reload=True)
