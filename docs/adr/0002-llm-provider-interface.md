# 0002 Put future sentiment tagging behind a provider interface

When we add sentiment tagging, we'll use a small provider interface so the
tagging code can ask for sentiment without depending on a specific model
server.

Locally, the default will be a model run through Ollama, which can be used
without paying for API calls.

The live app will use a free hosted LLM (Groq or Gemini's free tier) through
the same OpenAI-compatible interface, because Ollama will not run on typical
free hosting. Environment variables will set the URL, model, and API key.

Different models can tag the same headline differently, so we'll record which
model produced a tag before comparing backtest results. This decision is
recorded now; the tagging code is not in this pull request.
