# Caseflow: agentic case review demo

A small portfolio demo of a human-reviewed investigation assistant built with Python, Streamlit, and Google's Gemini API. Gemini can call read-only tools to inspect fictional case records, transaction summaries, policy notes, case timelines, and documented evidence gaps. The synthetic scenarios cover delivery, billing, refunds, and account access. It returns an evidence-linked draft and follow-up questions for a person to review.

**This is a demo, not a decision system.** It uses synthetic data only. It does not determine outcomes, modify records, or contact anyone. Never add employer, customer, or personal data.

## Try the live demo

[Open Caseflow in Streamlit](https://caseflow-agent.streamlit.app/) to try it without installing anything. The online demo uses Gemini and may be subject to availability and rate limits. Use synthetic data only; do not enter sensitive, confidential, employer, customer, or personal information.

## Run locally

1. Use Python 3.10 or later and create/activate a virtual environment.
2. Install dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

3. Copy `.env.example` to `.env` and add a Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey):

   ```dotenv
   GEMINI_API_KEY=your-key-here
   ```

   Keep `.env` private; it is excluded from Git. Google AI Studio's free tier has rate and quota limits that can change. Google may use free-tier prompts and responses to improve its products, including human review. Never send sensitive, confidential, employer, customer, or personal data; this demo uses synthetic data only. Check the current terms and limits in AI Studio.

4. Start the app:

   ```bash
   streamlit run app.py
   ```

## Tests

The focused tests use a mocked Gemini boundary and do not need an API key:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest
```

## How it works

- The app sends a selected synthetic case and the user's investigation question to Gemini.
- Gemini may request only read-only local tools: case details, transaction summaries, policy notes, case timelines, and documented missing-evidence records.
- The app runs each request, shows the tool call and result, and asks Gemini for a JSON draft with evidence IDs and follow-up questions.
- The app checks that every cited ID came from the tool results. A human must review the draft and supporting evidence.
- Gemini requests have a 30-second timeout, are not automatically retried, and show provider error details (with API-key patterns redacted) to make failures easier to diagnose.

The Gemini model is configured in `caseflow.py`. The API key is read from `GEMINI_API_KEY`; the key is never displayed or written by the app.
