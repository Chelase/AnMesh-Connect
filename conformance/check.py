"""Check the published JSON examples and their rejection cases offline."""

import json
import unittest
from datetime import datetime
from pathlib import Path

from jsonschema import Draft202012Validator, ValidationError

if __package__:
    from .service_cases import ServiceCases
else:
    from service_cases import ServiceCases


ROOT = Path(__file__).resolve().parents[1]


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def validator(name):
    schema = load(f"contracts/v0.1/{name}.schema.json")
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)


DEVICE = validator("device")
CARD = validator("status-card")


def check(validator, body):
    validator.validate(body)
    # JSON Schema format may be annotation-only. Also check calendar validity.
    if validator is CARD:
        datetime.strptime(body["expires_at"], "%Y-%m-%dT%H:%M:%SZ")
    for field in ("services", "actions"):
        ids = [item["id"] for item in body.get(field, [])]
        if len(set(ids)) != len(ids):
            raise ValueError(f"Duplicate id in {field}")


class Conformance(unittest.TestCase):
    def setUp(self):
        self.device = load("examples/device.json")
        self.provider = load("examples/provider.json")
        self.card = load("examples/status-card.json")

    def test_public_examples(self):
        check(DEVICE, self.device)
        check(DEVICE, self.provider)
        check(CARD, self.card)
        self.assertEqual(self.card["source"], self.provider["device_id"])
        self.assertNotIn("services", self.device)
        self.assertIn("projection_display", self.device["capabilities"])
        self.assertLessEqual(len(self.card.get("actions", [])), self.device["max_actions"])
        for block in self.card["blocks"]:
            self.assertIn(block["type"], self.device["display_blocks"])

    def test_optional_interaction_format(self):
        check(CARD, dict(self.card, actions=[{"id": "status", "label": "查看进度"}]))

    def test_block_boundaries(self):
        for value in (0, 100):
            check(CARD, dict(self.card, blocks=[{"type": "progress", "value": value}]))

    def test_invalid_cards(self):
        for change in (
            {"protocol_version": "99"},
            {"expires_at": "2030-02-30T12:05:00Z"},
            {"expires_at": "2030-01-01T12:05:00"},
            {"priority": "override"},
            {"script": "example"},
            {"blocks": []},
            {"blocks": [{"type": "text", "value": "   "}]},
            {"blocks": [{"type": "script", "value": "example"}]},
            {"blocks": [{"type": "progress", "value": -1}]},
            {"blocks": [{"type": "progress", "value": 101}]},
            {"actions": [{"id": "open", "label": "详情", "url": "https://example.invalid/"}]},
            {"actions": [{"id": "x", "label": "查看"}, {"id": "x", "label": "取消"}]},
        ):
            with self.subTest(change=change), self.assertRaises((ValidationError, ValueError)):
                check(CARD, dict(self.card, **change))

    def test_invalid_devices(self):
        for change in (
            {"capabilities": []},
            {"capabilities": ["projection_display", "projection_display"]},
            {"exec_supported": True},
            {"max_actions": 5},
            {"services": [{"id": "a", "effect": "unknown"}]},
            {"services": [{"id": "a", "effect": "read"}, {"id": "a", "effect": "write"}]},
        ):
            with self.subTest(change=change), self.assertRaises((ValidationError, ValueError)):
                check(DEVICE, dict(self.device, **change))


if __name__ == "__main__":
    unittest.main(verbosity=2)
