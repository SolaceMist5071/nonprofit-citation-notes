from src.citation_service import Citation, dedupe_citations


def test_duplicate_url_keeps_first_note():
    items = [
        Citation("Annual report", "https://ngo.example/report/", "audited figures"),
        Citation("Same report", "https://ngo.example/report", "later copy"),
        Citation("Volunteer guide", "https://ngo.example/volunteers", "reminder policy"),
    ]
    result = dedupe_citations(items)
    assert [c.title for c in result] == ["Annual report", "Volunteer guide"]
    assert result[0].note == "audited figures"



def test_collect_does_not_create_persistent_resources():
    from src.citation_service import InfraiClient

    class EmbeddingOnlyClient(InfraiClient):
        def embed(self, text):
            assert text == "Receipt controls"
            return [1.0, 0.0]

        def _post(self, path, payload):
            raise AssertionError(f"Unexpected persistent vector operation: {path}")

    items = [Citation("Policy", "https://ngo.example/policy/", "first"),
             Citation("Copy", "https://ngo.example/policy", "second")]
    assert EmbeddingOnlyClient(api_key="test").collect("Receipt controls", items) == items[:1]
