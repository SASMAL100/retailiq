# RetailIQ: Agentic Decision-Intelligence Copilot

A LangGraph copilot for retail sales. One question box routes to four tools: **text-to-SQL** (DuckDB, schema-aware, self-correcting), **forecasting** (LightGBM vs seasonal-naive), **root-cause analysis** (driver decomposition and price-volume-mix) and **RAG** (metric definitions and business playbook). A synthesizer turns tool output into a business answer.

**Live demo:** _add Streamlit / Hugging Face link_  |  **Demo video:** _add link_

```
Question -> Router -+- SQL agent   (schema prompt -> generate -> execute -> self-correct x2)
                    +- Forecast    (28-day backtest: LightGBM lag features vs seasonal-naive)
                    +- RCA         (driver ranking vs trend + price/volume/mix)
                    +- RAG         (TF-IDF over docs/*.md)
                    -> Synthesizer (LLM summary, or template when no API key)
```

## Results (see `results.json`, reproduce with `python -m evals.run`)

| Metric | Value | How it is measured |
|---|---|---|
| SQL execution accuracy (X) | _fill from your LLM run_ | 100 questions with gold SQL (easy / join / aggregate / window); a hit means the result sets match |
| Root-cause recovery (Y) | _fill from results.json_ | 30 injected anomalies (store outage, price hike, regional promo failure, brand stockout); hit if the true cause is in the top 3 drivers |
| WAPE improvement (Z) | _fill from results.json_ | LightGBM vs seasonal-naive on a 28-day time-based holdout, 60 store x category series |

The data is synthetic (`retailiq/data.py`: 12 stores, 40 products, 2 years, promos, seasonality, price elasticity), so absolute numbers are not comparable to real retail data. Swap in Rossmann/Favorita/M5 by loading them into the same three tables.

## Run

```bash
pip install -r requirements.txt
python -m retailiq.data                 # builds data/retail.duckdb
export RIQ_API_KEY=...                 # any OpenAI-compatible key (see .env.example); optional
streamlit run app.py                    # UI
uvicorn retailiq.api:A --port 8000      # API: POST /ask {"q": "..."}
python -m evals.run                     # SQL / RCA / forecast evals -> results.json
docker build -t retailiq . && docker run -p 8000:8000 retailiq
```

Without an LLM key the SQL agent uses a small rule-based parser (no window functions) and the router uses keywords. The reported SQL accuracy is only meaningful with `sql_mode: llm` in `results.json`.

## Limitations
- Forecasting is a backtest on the last 28 days, not a live future forecast (it needs a future promo plan).
- RAG uses TF-IDF; swap in embeddings and FAISS/Chroma for larger corpora.
- RCA assumes one dominant cause per window; overlapping causes are harder.
- SQL self-correction retries twice and feeds the DuckDB error back to the model.

- Text-to-SQL accuracy depends on the model; `results.json` records it as `llm_model`. Free-tier models are weaker on window-function questions.
- Data is synthetic, so Y and Z show the method works, not real-world performance.
