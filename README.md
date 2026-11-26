# LangChain Chatbot

Run a local chatbot with Llama or generate an English abstract and translate it into German with Qwen. Both workflows use local Ollama models. The standalone chatbot talks directly to Ollama through LangChain. The essay and translation interface calls two LangServe routes on a FastAPI server.

## Setup

Install Python 3.12, `uv`, and Ollama. Run the setup and launch commands from the repository root. [uv installation](https://docs.astral.sh/uv/getting-started/installation/) · [Ollama download](https://ollama.com/download)

```sh
uv venv --python 3.12
source .venv/bin/activate
uv pip install -r requirements.txt
```

Make sure Ollama is running at `http://localhost:11434`. If it is stopped, open the Ollama app or run `ollama serve` in a separate terminal. Download the default models once. The standalone chatbot only needs Llama. [Ollama CLI reference](https://docs.ollama.com/cli)

```sh
ollama pull llama3.1:8b
ollama pull qwen2.5:7b
ollama list
```

## Run the apps

### Standalone chatbot

```sh
python -m streamlit run chatbot/localollama.py
```

Open the URL printed by Streamlit and enter a question.

### English abstract and German translation

Start the API in one terminal.

```sh
source .venv/bin/activate
python api/app.py
```

Leave the API running and start the Streamlit client in another terminal.

```sh
source .venv/bin/activate
python -m streamlit run api/client.py
```

Open the URL printed by Streamlit, enter a topic, and click **Generate essay and translation**. Llama writes an English abstract of about 100 words. Qwen translates that exact text into German. If the standalone chatbot is already running on port `8501`, you can explicitly launch this client with `--server.port 8502`.

## API

FastAPI listens on `http://localhost:8000`. Once it is running, open the [interactive API docs](http://localhost:8000/docs), the [essay playground](http://localhost:8000/essay/playground/), or the [translation playground](http://localhost:8000/language_translator/playground/).

| Endpoint | Input field | Purpose |
| --- | --- | --- |
| `POST /essay/invoke` | `topic` | Generate an English abstract about a topic. |
| `POST /language_translator/invoke` | `prompt1` | Translate the supplied English text into German. |

Both endpoints expect a JSON `input` object. The generated text is in `output.content` in the response. The Streamlit client reads that field and displays the text.

```sh
curl --fail-with-body http://localhost:8000/essay/invoke \
  -H 'Content-Type: application/json' \
  -d '{"input":{"topic":"How bees make honey"}}'

curl --fail-with-body http://localhost:8000/language_translator/invoke \
  -H 'Content-Type: application/json' \
  -d '{"input":{"prompt1":"Honeybees collect nectar from flowers."}}'
```

## Configuration

The model defaults work without a `.env` file. To use a different model, set the corresponding variable in a root `.env` file and download that model with `ollama pull`.

| Variable | Default | Used by |
| --- | --- | --- |
| `OLLAMA_MODEL` | `llama3.1:8b` | Standalone chatbot |
| `OLLAMA_MODEL1` | `llama3.1:8b` | English abstract endpoint |
| `OLLAMA_MODEL2` | `qwen2.5:7b` | German translation endpoint |

### Optional LangSmith tracing

Connect an agent in your LangSmith workspace and create a LangSmith API key for that workspace. Add the following settings to `.env`, substituting your own key and registered agent ID. Keep the real key out of Git. [LangSmith API keys](https://docs.langchain.com/langsmith/create-account-api-key) · [Agent routing](https://docs.langchain.com/langsmith/log-traces-to-agent)

```dotenv
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your_langsmith_api_key
LANGSMITH_AGENT_ID=your-agent-id
LANGSMITH_AGENT_ENVIRONMENT=local
```

Remove the legacy `LANGSMITH_PROJECT` setting when switching to agent routing. If your workspace uses a regional endpoint, set `LANGSMITH_ENDPOINT` to its API URL. Restart the API or the standalone chatbot, submit a new prompt, and open the agent’s **Tracing → Local** view. For a custom dashboard, select that same environment as the chart’s data source. Ollama still runs locally when tracing is enabled, and prompts and responses are sent to LangSmith. [LangSmith tracing setup](https://docs.langchain.com/langsmith/trace-with-langchain) · [Dashboard data sources](https://docs.langchain.com/langsmith/dashboards#choose-a-data-source)

## Repository layout

| Path | Role |
| --- | --- |
| [`chatbot/localollama.py`](chatbot/localollama.py) | Standalone Streamlit chatbot |
| [`api/app.py`](api/app.py) | FastAPI app with LangServe model routes |
| [`api/client.py`](api/client.py) | Streamlit interface for the English abstract and German translation |
| [`requirements.txt`](requirements.txt) | Python dependencies |

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| The essay UI reports a connection error | Start `python api/app.py` and verify that `http://localhost:8000/docs` opens. |
| Ollama is unreachable | Run `curl http://localhost:11434/api/tags` to check the local Ollama server. |
| Ollama reports that a model is missing | Check the exact model tag with `ollama list` and download the missing tag with `ollama pull`. |
| Port `8000` is already in use | Stop the existing API server with **Ctrl+C** in the terminal where it was started. |
| The translation endpoint returns HTTP `422` | Send the English text in `input.prompt1`. |
