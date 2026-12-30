"""Print the OpenAPI schema. `make gen` writes it to openapi.json."""

import json

from op_laughs import main

if __name__ == "__main__":
    print(json.dumps(main.create_app().openapi(), indent=2, ensure_ascii=False))
