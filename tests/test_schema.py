import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from openrun import schema


class SchemaTests(unittest.TestCase):
    def test_run_example_passes_its_schema(self):
        run_schema = schema.load(os.path.join(ROOT, "schema", "run.json"))
        with open(os.path.join(ROOT, "examples", "run.json"), encoding="utf-8") as handle:
            run = json.load(handle)
        self.assertEqual(schema.validate(run, run_schema), [])

    def test_type_errors(self):
        self.assertTrue(schema.validate("x", {"type": "object"}))
        self.assertTrue(schema.validate(1, {"type": "string"}))

    def test_booleans_are_not_integers(self):
        self.assertTrue(schema.validate(True, {"type": "integer"}))
        self.assertEqual(schema.validate(7, {"type": "integer"}), [])

    def test_required_and_extra_fields(self):
        spec = {"type": "object", "required": ["a"], "properties": {"a": {"type": "string"}},
                "additionalProperties": False}
        self.assertTrue(any("missing required" in problem for problem in schema.validate({}, spec)))
        self.assertTrue(any("unexpected field" in problem for problem in schema.validate({"a": "x", "b": 1}, spec)))

    def test_enum_and_minimum(self):
        spec = {"type": "string", "enum": ["easy", "long"]}
        self.assertTrue(schema.validate("hard", spec))
        self.assertEqual(schema.validate("long", spec), [])
        self.assertTrue(schema.validate(0, {"type": "number", "exclusiveMinimum": 0}))

    def test_date_format(self):
        self.assertTrue(schema.validate("17-01-2027", {"type": "string", "format": "date"}))
        self.assertEqual(schema.validate("2027-01-17", {"type": "string", "format": "date"}), [])


if __name__ == "__main__":
    unittest.main()
