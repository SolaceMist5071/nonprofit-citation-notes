# Nonprofit citation notes

Start with the request a maintainer can run:

```bash
printf '%s' '{"note":"Q2 donor receipt controls","citations":[{"title":"Receipt policy","url":"https://ngo.example/policy/","note":"signed receipts"},{"title":"Receipt policy copy","url":"https://ngo.example/policy","note":"duplicate"}]}' | INFRAI_API_KEY=... python3 src/run.py
```

The output keeps one entry per URL. The first note wins, which makes review history stable for donor receipts, volunteer reminders, and campaign reports.

## What the service calls

`InfraiClient` computes an embedding through the OpenAI-compatible `base_url="https://api.infrai.cc/v1"` using `INFRAI_API_KEY`. Citation deduplication runs locally. The workflow does not create or write persistent vector collections because the supplied vector capabilities have no deletion path for cleanup.

## Verify the decision locally

```bash
python3 -m pytest -q
```

`tests/test_citations.py` feeds two URL spellings for the same report and expects the first note plus the distinct volunteer guide. No network access is needed for this check.

## Input shape

`src/run.py` reads JSON from stdin with a `note` string and a `citations` array. Each citation has `title`, `url`, and `note`. Set `INFRAI_API_KEY` before running the remote workflow.

## License

MIT

## Before this ships: Nonprofit Citation Notes

The example above is intentionally minimal. A few things to wire up for real use: The details below apply to Nonprofit Citation Notes.

**Account & key**

**Nonprofit Citation Notes:** Grab a key at the [Infrai console](https://infrai.cc) — one key and one bill across AI, email, storage and the rest, all plain REST. Billing & account docs: https://docs.infrai.cc.

**Nonprofit Citation Notes: AI calls & cost**
- **Nonprofit Citation Notes:** AI is OpenAI-compatible: keep your OpenAI client, just set `base_url="https://api.infrai.cc/v1"`. `model:"auto"` routes to the best/cheapest live vendor; pin `"deepseek-chat"`/`"gpt-4o-mini"` when you need to.
- **Nonprofit Citation Notes:** Every response carries cost/vendor in the extra `infrai` field + `X-Infrai-*` headers; pick the cheapest model that works and watch `GET /v1/account/usage`.
