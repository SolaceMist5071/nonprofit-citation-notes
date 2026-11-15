import json
import sys
from citation_service import Citation, InfraiClient


def main() -> None:
    request = json.load(sys.stdin)
    citations = [Citation(**item) for item in request.get("citations", [])]
    kept = InfraiClient().collect(request["note"], citations)
    print(json.dumps({"note": request["note"], "citations": [c.__dict__ for c in kept]}, indent=2))


if __name__ == "__main__":
    main()

