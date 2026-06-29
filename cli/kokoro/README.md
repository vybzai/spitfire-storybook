# Local Kokoro TTS server

A tiny, fully-local HTTP server around [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M).
The `narrate` CLI calls this to turn text into speech. **Everything runs on your machine —
no audio or text is ever uploaded.**

## Run it

```bash
./start.sh
# or manually:
python3 -m venv venv && ./venv/bin/pip install -r requirements.txt
./venv/bin/python server.py
```

First run downloads the model (~330 MB) from Hugging Face and caches it locally.
Check it's up:

```bash
curl http://localhost:8081/health
```

## Configure

- `KOKORO_PORT` — port (default `8081`)
- `KOKORO_LANG` — language code (default `a` = American English)

Point the CLI at a non-default location with `KOKORO_URL=http://host:port`.

## Voices

`af_heart` (default, "Heart"), `af_bella`, `af_nicole`, `af_sarah`, `af_sky`,
`am_adam`, `am_michael`, `bf_emma`, `bf_isabella`, `bm_george`, `bm_lewis`.
