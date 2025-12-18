# Whisper Service (Custom Build)

A robust, Dockerized speech-to-text service using OpenAI's Whisper model.
**This version includes automatic audio conversion to handle low-bitrate files (like iPhone Voice Memos).**

## Features

-   **Automatic Audio Normalization**: Uses server-side `ffmpeg` to convert any input format to 16kHz WAV before processing. No manual conversion needed!
-   **Model Caching**: Downloads models once and persists them.
-   **REST API**: Simple endpoint for file uploads.

## Prerequisites

-   Docker
-   Docker Compose

## Quick Start

1.  **Build and Start the service:**
    ```bash
    docker compose up -d --build
    ```

2.  **Wait for initialization:**
    On the first run, the service will download the Whisper model. Check logs:
    ```bash
    docker compose logs -f
    ```

3.  **Transcribe Audio:**
    Send *any* audio file (m4a, mp3, wav, etc.).

    ```bash
    curl -X POST -F "audio_file=@samples/test.m4a" "http://localhost:9000/asr?task=transcribe&output=json"
    ```

## API Endpoint

-   **URL:** `http://localhost:9000/asr`
-   **Method:** `POST`
-   **Query Parameters:**
    -   `task`: `transcribe` (default) or `translate`
    -   `output`: `json` (default), `txt`, `vtt`, `srt` (Not fully implemented in custom wrapper, currently JSON only)
    -   `language`: (Optional) Language code (e.g., `ru`, `en`) to force detection.
-   **Body:** `multipart/form-data` with `audio_file` field.

## Configuration

The service is built from the local `Dockerfile`.
Change the model size in `docker-compose.yml`:
```yaml
environment:
  - ASR_MODEL=medium # tiny, base, small, medium, large
```
