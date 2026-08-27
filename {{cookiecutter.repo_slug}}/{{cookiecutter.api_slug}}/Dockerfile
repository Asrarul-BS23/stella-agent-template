FROM python:{{ cookiecutter.python_version }}-slim

WORKDIR /app

{% if cookiecutter.include_db == "yes" -%}
# msodbcsql18 is needed for aioodbc to reach SQL Server from a Linux container.
RUN apt-get update && apt-get install -y --no-install-recommends curl gnupg unixodbc-dev \
    && curl -fsSL https://packages.microsoft.com/keys/microsoft.asc | gpg --dearmor -o /usr/share/keyrings/microsoft.gpg \
    && echo "deb [signed-by=/usr/share/keyrings/microsoft.gpg] https://packages.microsoft.com/debian/12/prod bookworm main" > /etc/apt/sources.list.d/mssql.list \
    && apt-get update && ACCEPT_EULA=Y apt-get install -y --no-install-recommends msodbcsql18 \
    && rm -rf /var/lib/apt/lists/*

{% endif -%}
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
{%- if cookiecutter.include_business_config == "yes" %}
COPY config ./config
{%- endif %}

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
