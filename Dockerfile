FROM python:3.12-slim-bookworm

# Install system dependencies required for building Python packages and PostgreSQL
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update -qq && \
    apt-get install -y -qq --no-install-recommends \
    curl \
    ca-certificates \
    build-essential \
    libpq-dev \
    postgresql-client && \
    rm -rf /var/lib/apt/lists/*


# Download the latest uv installer
ADD https://astral.sh/uv/install.sh /uv-installer.sh

# Run the installer then remove it
RUN sh /uv-installer.sh && rm /uv-installer.sh

# Ensure the installed binary is on the PATH
ENV PATH="/root/.local/bin/:$PATH"

# Set the working directory
WORKDIR /app

# Copy the current directory contents into the container
COPY . /app

RUN uv sync

# Presuming there is a my_app command provided by the project
CMD ["uv", "run", "manage.py", "runserver", "0.0.0.0:8000"]
