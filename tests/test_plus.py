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
        self.assertIn("هدف", result.rsplit("\nپرسش:", 1)[0])

    def test_compact(self):
        source = "other " * 3000 + "\n\nهدف"
        short = plus.prompt("هدف", source, True)
        self.assertIn("هدف", short.rsplit("\nپرسش:", 1)[0])
        self.assertLess(len(short), len(plus.prompt("هدف", source, False)))

    def test_plain_question(self):
        self.assertIn("پرسش: ۲+۲ چند است؟", plus.prompt("۲+۲ چند است؟", "", True))
        self.assertEqual(plus.prompt("2+2?", "", True), "2+2?")
        with self.assertRaises(ValueError):
            plus.prompt("  ", "source", False)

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


class Extensions(unittest.TestCase):
    def test_reverse_and_cloze(self):
        rows = plus.practice_cards(
            {
                "r": dict(format="reverse", front="a", back="b"),
                "c": dict(
                    format="cloze", front="{{c1::one}} {{c2::two::hint}}", back="count"
                ),
            }
        )
        self.assertEqual(rows["reverse:r"]["front"], "b")
        self.assertEqual(rows["cloze:2:c"]["front"], "one […]")
        self.assertEqual(len(rows), 4)

    @unittest.skipUnless(find_spec("jdatetime"), "optional calendar")
    def test_history_dates(self):
        import os
        import shutil

        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "Courses/feedback"
            shutil.copytree(COURSE, root)
            session = root / "sessions/0001.md"
            self.assertIn("۱ جلسهٔ بدون تاریخ", plus.report(root, date.today()))
            with session.open("a", encoding="utf8") as f:
                f.write("\n<!-- academy-date: 2025-03-21 -->\n")
            os.utime(session, (1000, 1000))
            self.assertIn("<b>۱</b>", plus.report(root, date(2025, 3, 23)))

    @unittest.skipUnless(find_spec("anki"), "optional Anki")
    def test_package(self):
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch.object(sys, "path", [str(BASE.parent / "tools"), *sys.path]),
        ):
            import packages

            root = Path(tmp)
            src = root / "cards.jsonl"
            src.write_text(
                json.dumps(
                    dict(
                        id="a",
                        skill="test",
                        format="reverse",
                        front="سلام",
                        back="hello",
                    )
                )
                + "\n",
                encoding="utf8",
            )
            plus.convert(src, root / "one.apkg", True)
            plus.convert(root / "one.apkg", root / "text.jsonl", False)
            self.assertEqual(
                json.loads((root / "text.jsonl").read_bytes())["format"], "reverse"
            )
            folder = root / "copy.ankidir"
            plus.convert(root / "one.apkg", folder, False)
            with packages.collection(folder) as col:
                card = col.get_card(col.find_cards("")[0])
                card.reps = 7
                col.update_card(card)
                col.media.write_data("sample.png", b"example")
                note = card.note()
                note.fields[1] += '<img src="sample.png">'
                col.update_note(note)
            plus.convert(folder, root / "two.apkg", True)
            plus.convert(root / "two.apkg", root / "check.ankidir", False)
            with packages.collection(root / "check.ankidir") as col:
                self.assertEqual(
                    (Path(col.media.dir()) / "sample.png").read_bytes(), b"example"
                )
                self.assertIn(7, [col.get_card(cid).reps for cid in col.find_cards("")])
