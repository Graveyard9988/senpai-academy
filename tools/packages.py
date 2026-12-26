"""Anki packages use isolated collections, never a running Anki profile."""

import html
import json
import re
import tempfile
from contextlib import contextmanager
from pathlib import Path

import anki.lang
from anki.collection import (
    Collection,
    ExportAnkiPackageOptions,
    ImportAnkiPackageRequest,
)
from anki.utils import strip_html


@contextmanager
def collection(root):
    if anki.lang.current_i18n is None:
        anki.lang.set_lang("en_US")
    col = Collection(str((root / "collection.anki2").resolve()))
    try:
        yield col
    finally:
        col.close()


def load(col, path):
    req = ImportAnkiPackageRequest(package_path=str(path.resolve()))
    req.options.with_scheduling = True
    req.options.with_deck_configs = True
    col.import_anki_package(req)
    if not col.note_count():
        raise ValueError("بسته خالی است")


def write(col, path, dst, save):
    col.export_anki_package(
        out_path=str(path.resolve()),
        limit=None,
        options=ExportAnkiPackageOptions(
            with_media=True, with_scheduling=True, with_deck_configs=True
        ),
    )
    save(dst, path.read_bytes())


def transfer(src, dst, export, deck, save):
    if src.is_dir() and src.resolve() in dst.resolve().parents:
        raise ValueError("بسته را بیرون از پوشهٔ مبدأ ذخیره کنید")
    with tempfile.TemporaryDirectory(dir=dst.parent) as tmp:
        root = Path(tmp)
        if export and src.is_dir():
            file = src / "collection.anki2"
            if (
                not file.is_file()
                or file.is_symlink()
                or any(p.is_symlink() for p in src.rglob("*"))
            ):
                raise ValueError("پوشهٔ آنکی نامعتبر است")
            import shutil

            shutil.copytree(src, root / "copy")
            with collection(root / "copy") as col:
                write(col, root / "deck.apkg", dst, save)
            return
        if not export and dst.suffix == ".ankidir":
            if dst.exists() or dst.is_symlink():
                raise FileExistsError()
            folder = root / "anki"
            folder.mkdir(mode=0o700)
            with collection(folder) as col:
                load(col, src)
            folder.rename(dst)
            return
        with collection(root) as col:
            if export:
                for row in deck(src).values():
                    kind = row["format"]
                    model = {
                        "basic": "Basic",
                        "reverse": "Basic (and reversed card)",
                        "cloze": "Cloze",
                    }.get(kind)
                    if not model or (
                        kind == "cloze"
                        and not re.search(r"{{c[1-9]\d*::.+?}}", row["front"], re.S)
                    ):
                        raise ValueError("نوع کارت یا الگوی جای خالی نامعتبر است")
                    note = col.new_note(col.models.by_name(model))
                    note.fields = [
                        html.escape(row[k]).replace("\n", "<br>")
                        for k in ("front", "back")
                    ]
                    col.add_note(note, 1)
                write(col, root / "deck.apkg", dst, save)
            else:
                load(col, src)
                rows = []
                for nid in col.find_notes(""):
                    note = col.get_note(nid)
                    model = note.note_type()
                    if len(note.fields) != 2 or len(model["tmpls"]) > 2:
                        raise ValueError(
                            "برای حفظ همهٔ فیلدها از مقصد .ankidir استفاده کنید"
                        )
                    kind = (
                        "cloze"
                        if model["type"] == 1
                        else "reverse"
                        if len(model["tmpls"]) == 2
                        else "basic"
                    )
                    front, back = [
                        html.unescape(
                            strip_html(re.sub(r"<br\s*/?>", "\n", v, flags=re.I))
                        ).strip()
                        for v in note.fields
                    ]
                    if (
                        not front
                        or not back
                        or any(
                            x in str(note.fields).lower()
                            for x in ("<img", "[sound:", "<audio", "<video")
                        )
                    ):
                        raise ValueError(
                            "برای رسانه یا فیلد خالی از .ankidir استفاده کنید"
                        )
                    rows.append(
                        json.dumps(
                            dict(
                                id=note.guid,
                                skill="Anki",
                                format=kind,
                                front=front,
                                back=back,
                            ),
                            ensure_ascii=False,
                        )
                    )
                preview = root / "check.jsonl"
                preview.write_text("\n".join(rows) + "\n", encoding="utf8")
                deck(preview)
                save(dst, preview.read_bytes())
