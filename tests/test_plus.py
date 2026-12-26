"""Synthetic courses only. Optional dependencies stay outside the base suite."""

import io
import json
import sys
import tempfile
import unittest
from datetime import date
from importlib.util import find_spec
from pathlib import Path
from unittest.mock import patch

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE.parent / "tools"))
import plus

sys.path.pop(0)
COURSE = BASE / "fixtures/vault/Courses/feedback"


class Plus(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.tsv = self.root / "cards.tsv"
        self.tsv.write_text('سؤال\t"یک\nدو"\n', encoding="utf8")
        self.deck = self.root / "cards.jsonl"
        plus.convert(self.tsv, self.deck, False)

    def test_anki(self):
        out = self.root / "out.tsv"
        plus.convert(self.deck, out, True)
        again = self.root / "again"
        plus.convert(out, again, False)
        self.assertEqual(self.deck.read_bytes(), again.read_bytes())
        with self.assertRaises(FileExistsError):
            plus.convert(self.deck, out, True)

    @unittest.skipUnless(find_spec("fsrs"), "optional FSRS")
    def test_due(self):
        state = self.root / "deck.fsrs.json"
        with (
            patch("builtins.input", side_effect=["", "۴"]) as answer,
            patch("builtins.print"),
        ):
            plus.review(self.deck, state)
            plus.review(self.deck, state)
            self.assertEqual(answer.call_count, 2)
        self.assertEqual(len(json.loads(state.read_bytes())["cards"]), 1)

    @unittest.skipUnless(find_spec("jdatetime"), "optional calendar")
    def test_report(self):
        page = plus.report(COURSE, date(2025, 3, 21))
        self.assertIn("۱۴۰۴-۰۱-۰۱", page)
        self.assertIn("<meter", page)
        self.assertIn("data:font", page)
        with self.assertRaises(ValueError):
            plus.report(BASE / "fixtures/course", date.today())

    @unittest.skipUnless(find_spec("cryptography"), "optional backup")
    def test_restore(self):
        from cryptography.fernet import InvalidToken

        path = self.root / "private"
        dst = self.root / "restored"
        plus.archive(COURSE, path, "test password")
        with self.assertRaises(InvalidToken):
            plus.archive(path, dst, "wrong", True)
        self.assertFalse(dst.exists())
        plus.archive(path, dst, "test password", True)
        for p in COURSE.rglob("*"):
            if p.is_file():
                copy = dst / p.relative_to(COURSE)
                self.assertEqual(p.read_bytes(), copy.read_bytes())
                self.assertEqual(p.stat().st_mtime_ns, copy.stat().st_mtime_ns)

    def test_citation(self):
        text = "[lesson.pdf | صفحه 5]\n" + "data " * 700 + " هدف"
        result = plus.prompt("هدف", text, True)
        self.assertIn("صفحه 5", result)
        self.assertIn("هدف", json.loads(result.split("\n", 1)[1])["source"])

    def test_compact(self):
        source = "other " * 3000 + "\n\nهدف"
        short = plus.prompt("هدف", source, True)
        self.assertIn("هدف", json.loads(short.split("\n", 1)[1])["source"])
        self.assertLess(len(short), len(plus.prompt("هدف", source, False)))

    def test_ollama(self):
        with patch("http.client.HTTPConnection") as cls:
            conn = cls.return_value
            conn.getresponse.side_effect = [
                response(b"{}"),
                response(b'{"response":"ok"}'),
            ]
            self.assertEqual(plus.ask("local", "hi", True), "ok")
            self.assertEqual(cls.call_args.args, ("127.0.0.1", 11434))
            self.assertEqual(
                json.loads(conn.request.call_args.args[2])["options"]["num_predict"],
                256,
            )
            conn.getresponse.side_effect = [response(b'{"remote_host":"example"}')]
            with self.assertRaises(ValueError):
                plus.ask("local", "private", False)
            self.assertEqual(conn.request.call_count, 3)

    @unittest.skipUnless(find_spec("pptx"), "optional slides")
    def test_slides(self):
        from pptx import Presentation

        p = Presentation()
        slide = p.slides.add_slide(p.slide_layouts[0])
        slide.shapes.title.text = "آزمایش"
        path = self.root / "slides.pptx"
        p.save(path)
        self.assertIn("اسلاید 1]\nآزمایش", plus.extract(path))


def response(data):
    r = io.BytesIO(data)
    r.status = 200
    return r
