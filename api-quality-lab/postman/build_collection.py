"""Write the Collection v2.1 file. This generator is a local authoring aid."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent

STORY_SCHEMA = """
const storySchema = {
  type: "object",
  additionalProperties: false,
  required: ["id", "expiresAtMillis"],
  properties: {
    id: {type: "string", minLength: 1},
    expiresAtMillis: {type: ["integer", "null"]}
  }
};
""".strip()

ERROR_SCHEMA = """
const errorSchema = {
  type: "object",
  additionalProperties: false,
  required: ["error"],
  properties: {
    error: {
      type: "object",
      additionalProperties: false,
      required: ["code", "message"],
      properties: {
        code: {type: "string", minLength: 1},
        message: {type: "string", minLength: 1}
      }
    }
  }
};
""".strip()


def script(*lines: str) -> dict:
    text = "\n".join(lines) + "\n"
    return {
        "listen": "test",
        "script": {"type": "text/javascript", "exec": text.splitlines()},
    }


def request(name: str, method: str, path: str, tests: list[str], auth: str | None = "editor", body: str | None = None, description: str = "") -> dict:
    headers = []
    if auth == "editor":
        headers.append({"key": "Authorization", "value": "Bearer {{editor_token}}"})
    elif auth == "reader":
        headers.append({"key": "Authorization", "value": "Bearer {{reader_token}}"})
    elif auth == "invalid":
        headers.append({"key": "Authorization", "value": "Bearer training-not-a-token"})
    raw = {
        "method": method,
        "header": headers,
        "url": "{{base_url}}" + path,
        "description": description,
    }
    if body is not None:
        headers.append({"key": "Content-Type", "value": "application/json"})
        raw["body"] = {"mode": "raw", "raw": body, "options": {"raw": {"language": "json"}}}
    return {"name": name, "request": raw, "event": [script(*tests)]}


def json_status(status: int) -> list[str]:
    return [
        f'pm.test("status is {status}", function () {{',
        f"  pm.response.to.have.status({status});",
        "});",
        'pm.test("JSON content type", function () {',
        '  pm.expect(pm.response.headers.get("Content-Type")).to.include("application/json");',
        "});",
    ]


def error_tests(status: int, code: str, message: str) -> list[str]:
    return json_status(status) + [
        ERROR_SCHEMA,
        'pm.test("error schema is valid", function () {',
        "  pm.response.to.have.jsonSchema(errorSchema);",
        "});",
        'pm.test("error code and message match the contract", function () {',
        "  const body = pm.response.json();",
        '  pm.expect(body, "response has an error object").to.be.an("object").and.to.have.property("error");',
        "  pm.expect(body.error).to.be.an(\"object\");",
        f'  pm.expect(body.error.code).to.eql("{code}");',
        f'  pm.expect(body.error.message).to.eql("{message}");',
        "});",
    ]


def story_tests(status: int, story_id: str, expires: str) -> list[str]:
    return json_status(status) + [
        STORY_SCHEMA,
        'pm.test("story schema is valid", function () {',
        "  pm.response.to.have.jsonSchema(storySchema);",
        "});",
        'pm.test("story fields match the specified values", function () {',
        "  const body = pm.response.json();",
        f'  pm.expect(body.id).to.eql("{story_id}");',
        f"  pm.expect(body.expiresAtMillis).to.eql({expires});",
        "});",
    ]


items = [
    {
        "name": "01 Health and catalog reads",
        "description": "Independent reads against the seed catalog. No earlier request in this folder writes data.",
        "item": [
            request(
                "API-001 Health",
                "GET",
                "/health",
                json_status(200)
                + [
                    'pm.test("health schema and status", function () {',
                    "  const body = pm.response.json();",
                    "  pm.response.to.have.jsonSchema({",
                    '    type: "object",',
                    "    additionalProperties: false,",
                    '    required: ["status"],',
                    '    properties: {status: {type: "string"}}',
                    "  });",
                    '  pm.expect(body).to.eql({status: "ok"});',
                    "});",
                ],
                auth=None,
                description="Public health check. No Authorization header.",
            ),
            request(
                "API-002 Exact initial catalog",
                "GET",
                "/v1/stories",
                json_status(200)
                + [
                    'pm.test("catalog schema is valid", function () {',
                    "  pm.response.to.have.jsonSchema({",
                    '    type: "object",',
                    "    additionalProperties: false,",
                    '    required: ["stories"],',
                    "    properties: {",
                    '      stories: {type: "array", minItems: 2, maxItems: 2, items: {type: "object"}}',
                    "    }",
                    "  });",
                    "});",
                    'pm.test("catalog matches the seed exactly", function () {',
                    "  pm.expect(pm.response.json()).to.eql({",
                    "    stories: [",
                    '      {id: "story-001", expiresAtMillis: 5000},',
                    '      {id: "story-002", expiresAtMillis: null}',
                    "    ]",
                    "  });",
                    "});",
                ],
                description="Depends on a fresh process. Must run before any successful write.",
            ),
            request(
                "API-003 Existing story",
                "GET",
                "/v1/stories/story-001",
                story_tests(200, "story-001", "5000"),
                description="Independent of API-002. Uses the seed id.",
            ),
            request(
                "API-004 Missing story",
                "GET",
                "/v1/stories/missing-story",
                error_tests(404, "not_found", "Story not found."),
                description="Independent negative read.",
            ),
        ],
    },
    {
        "name": "02 Authentication and authorization",
        "description": "These requests do not change the seed. API-018 expects the exact seed, so this folder runs before any successful write.",
        "item": [
            request(
                "API-015 Missing authentication",
                "GET",
                "/v1/stories",
                error_tests(401, "unauthorized", "Authentication is required."),
                auth=None,
            ),
            request(
                "API-016 Invalid synthetic token",
                "GET",
                "/v1/stories/story-001",
                error_tests(401, "unauthorized", "The bearer token is not recognized."),
                auth="invalid",
            ),
            request(
                "API-017 Reader token attempts mutation",
                "POST",
                "/v1/stories",
                error_tests(403, "forbidden", "This token cannot change stories."),
                auth="reader",
                body='{"id":"story-reader-must-not-create","expiresAtMillis":10}',
            ),
            request(
                "API-018 Reader token retrieves data",
                "GET",
                "/v1/stories",
                json_status(200)
                + [
                    'pm.test("reader sees the unchanged seed", function () {',
                    "  pm.expect(pm.response.json()).to.eql({",
                    "    stories: [",
                    '      {id: "story-001", expiresAtMillis: 5000},',
                    '      {id: "story-002", expiresAtMillis: null}',
                    "    ]",
                    "  });",
                    "});",
                ],
                auth="reader",
                description="Depends on API-017 not creating a story, and on no earlier successful write.",
            ),
        ],
    },
    {
        "name": "03 Payload and contract validation",
        "description": "Rejected writes must leave story-001 unchanged. The explicit null create is the only successful write in this folder, and it runs after the unchanged-seed check.",
        "item": [
            request(
                "API-012 Missing required field",
                "POST",
                "/v1/stories",
                error_tests(400, "validation_error", "expiresAtMillis is required."),
                body='{"id":"story-missing-expiry"}',
            ),
            request(
                "API-013 Incorrect field type",
                "POST",
                "/v1/stories",
                error_tests(400, "validation_error", "expiresAtMillis must be an integer or null."),
                body='{"id":"story-boolean","expiresAtMillis":true}',
            ),
            request(
                "API-014 Malformed JSON",
                "POST",
                "/v1/stories",
                error_tests(400, "malformed_json", "The request body is not valid JSON."),
                body="{",
            ),
            request(
                "API-021 Numeric string rejected",
                "POST",
                "/v1/stories",
                error_tests(400, "validation_error", "expiresAtMillis must be an integer or null."),
                body='{"id":"story-numeric-string","expiresAtMillis":"5000"}',
            ),
            request(
                "API-020 Unsafe integer rejected",
                "POST",
                "/v1/stories",
                error_tests(400, "validation_error", "expiresAtMillis is outside the safe integer range."),
                body='{"id":"story-unsafe","expiresAtMillis":9007199254740992}',
            ),
            request(
                "API-022 Unknown field rejected",
                "POST",
                "/v1/stories",
                error_tests(400, "validation_error", "Unknown field 'title'."),
                body='{"id":"story-extra","expiresAtMillis":10,"title":"nope"}',
            ),
            request(
                "API-022 Unknown field did not create a story",
                "GET",
                "/v1/stories/story-extra",
                error_tests(404, "not_found", "Story not found."),
                description="Depends on API-022 POST. Confirms the rejected body was not stored.",
            ),
            request(
                "API-023 Invalid PATCH leaves expiration unchanged",
                "PATCH",
                "/v1/stories/story-001",
                error_tests(400, "validation_error", "expiresAtMillis must be an integer or null."),
                body='{"expiresAtMillis":"5001"}',
            ),
            request(
                "API-023 Stored seed story is unchanged",
                "GET",
                "/v1/stories/story-001",
                story_tests(200, "story-001", "5000"),
                description="Depends on API-023 PATCH. The expected expiration is the seed value 5000, not a value copied from the PATCH response.",
            ),
            request(
                "API-019 Create story with explicit null expiration",
                "POST",
                "/v1/stories",
                story_tests(201, "story-null", "null"),
                body='{"id":"story-null","expiresAtMillis":null}',
                description="Successful write. Runs after the seed-unchanged checks.",
            ),
            request(
                "API-019 Read explicit null expiration",
                "GET",
                "/v1/stories/story-null",
                story_tests(200, "story-null", "null"),
                description="Depends on API-019 POST. The expected value null is specified here, not copied from the POST response.",
            ),
        ],
    },
    {
        "name": "04 CRUD lifecycle",
        "description": "Sequential. API-005 creates story-created. Later requests in this folder depend on that id. Do not skip a later request when an earlier one fails.",
        "item": [
            request(
                "API-005 Create valid story",
                "POST",
                "/v1/stories",
                story_tests(201, "story-created", "9000"),
                body='{"id":"story-created","expiresAtMillis":9000}',
            ),
            request(
                "API-006 Verify created story using GET",
                "GET",
                "/v1/stories/story-created",
                story_tests(200, "story-created", "9000"),
                description="Depends on API-005. Expected expiration 9000 is written in this test.",
            ),
            request(
                "API-007 Duplicate story ID",
                "POST",
                "/v1/stories",
                error_tests(409, "conflict", "A story with this id already exists."),
                body='{"id":"story-created","expiresAtMillis":1}',
                description="Depends on API-005. The duplicate body uses expiration 1 so a replacement would be visible.",
            ),
            request(
                "API-007 Stored story unchanged after duplicate",
                "GET",
                "/v1/stories/story-created",
                story_tests(200, "story-created", "9000"),
                description="Depends on API-005 and API-007. Expected expiration remains 9000.",
            ),
            request(
                "API-008 Update expiration using PATCH",
                "PATCH",
                "/v1/stories/story-created",
                story_tests(200, "story-created", "12000"),
                body='{"expiresAtMillis":12000}',
                description="Depends on API-005. Expected expiration 12000 is the value sent by this request.",
            ),
            request(
                "API-009 Verify persisted expiration",
                "GET",
                "/v1/stories/story-created",
                story_tests(200, "story-created", "12000"),
                description="Depends on API-008. Expected expiration 12000 is specified again here.",
            ),
            request(
                "API-010 Delete story",
                "DELETE",
                "/v1/stories/story-created",
                [
                    'pm.test("status is 204", function () {',
                    "  pm.response.to.have.status(204);",
                    "});",
                    'pm.test("response body is empty", function () {',
                    '  pm.expect(pm.response.text()).to.eql("");',
                    "});",
                    'pm.test("no JSON content type", function () {',
                    '  const contentType = pm.response.headers.get("Content-Type");',
                    '  pm.expect(contentType == null || contentType === "").to.eql(true);',
                    "});",
                ],
                description="Depends on API-005.",
            ),
            request(
                "API-011 Verify story no longer exists",
                "GET",
                "/v1/stories/story-created",
                error_tests(404, "not_found", "Story not found."),
                description="Depends on API-010.",
            ),
        ],
    },
]

collection = {
    "info": {
        "_postman_id": "story-catalog-training-api",
        "name": "Story Catalog Training API",
        "description": "Loopback training collection for the local story catalog. It does not call a production API. Tokens are fictional fixtures supplied by the local environment.",
        "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
    },
    "item": items,
}

environment = {
    "id": "story-catalog-local-loopback",
    "name": "Story Catalog Local Loopback",
    "values": [
        {"key": "base_url", "value": "http://127.0.0.1:8765", "type": "default", "enabled": True},
        {"key": "editor_token", "value": "training-editor-token", "type": "default", "enabled": True},
        {"key": "reader_token", "value": "training-reader-token", "type": "default", "enabled": True},
    ],
    "_postman_variable_scope": "environment",
}

(ROOT / "story-catalog.postman_collection.json").write_text(
    json.dumps(collection, indent=2) + "\n",
    encoding="utf-8",
    newline="\n",
)
(ROOT / "local-loopback.postman_environment.json").write_text(
    json.dumps(environment, indent=2) + "\n",
    encoding="utf-8",
    newline="\n",
)
print("wrote collection and environment")
