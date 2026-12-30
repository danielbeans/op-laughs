"""Print the OpenAPI schema. `make gen` writes it to openapi.json."""

import json

from op_laughs.main import create_app

if __name__ == "__main__":
    print(json.dumps(create_app().openapi(), indent=2, ensure_ascii=False))
