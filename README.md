# Nonprofit citation notes

Start with the command a maintainer can actually run:

```bash
printf '%s' '{"note":"Q2 donor receipt controls","citations":[{"title":"Receipt policy","url":"https://ngo.example/policy/","note":"signed receipts"},{"title":"Receipt policy copy","url":"https://ngo.example/policy","note":"duplicate"}]}' | INFRAI_API_KEY=... python3 src/run.py
```

The output keeps a single entry for each URL. When duplicates show up, the first note wins. That keeps review history stable for donor receipts, volunteer reminders, and campaign reports.

## What the service calls

`InfraiClient` computes an embedding through the OpenAI-compatible `base_url="https://api.infrai.cc/v1"` with `INFRAI_API_KEY`. Citation deduplication happens locally. This workflow does not create or write persistent vector collections, because the available vector features do not provide a deletion path for cleanup.

## Verify the decision locally

```bash
python3 -m pytest -q
```

`tests/test_citations.py` passes in two URL variants for the same report and expects the first note to be kept, along with the distinct volunteer guide. This check does not need network access.

## Input shape

`src/run.py` reads JSON from stdin with a `note` string and a `citations` array. Each citation includes `title`, `url`, and `note`. Set `INFRAI_API_KEY` before you run the remote workflow.

## License

MIT

## Before this ships: Nonprofit Citation Notes

The example above stays intentionally small. For production use, there are a few pieces to finish wiring. The notes below apply to Nonprofit Citation Notes.

**Account & key**

**Nonprofit Citation Notes:** Get a key at the [Infrai console](https://infrai.cc). Infrai gives you one key and one bill across AI, email, storage, and the rest, all over plain REST. Billing and account docs: https://docs.infrai.cc.

**Nonprofit Citation Notes: AI calls & cost**
- **Nonprofit Citation Notes:** AI is OpenAI-compatible, so you can keep your OpenAI client and just set `base_url="https://api.infrai.cc/v1"`. `model:"auto"` routes to the best/cheapest live vendor; pin `"deepseek-chat"`/`"gpt-4o-mini"` when you need deterministic behavior.
- **Nonprofit Citation Notes:** Every response includes cost/vendor details in the extra `infrai` field plus `X-Infrai-*` headers. Choose the cheapest model that still does the job, and watch `GET /v1/account/usage`.