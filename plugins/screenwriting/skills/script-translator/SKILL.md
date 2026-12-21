---
name: script-translator
description: Translate screenplays between Final Draft (.fdx), Fountain (.fountain), PDF, and Word (.docx). Use whenever a writer shares a .fdx, .fountain, or .pdf script, before any agent reads or edits it, and whenever they want pages back as a file to open in Final Draft, Highland, WriterSolo, Fade In, Word, or to email. Splits scripts into scene files for the room to work on, and compiles them back with industry formatting (Courier 12pt, standard margins, MORE and CONT'D).
---

# Script translator

The room works on plain-text Fountain, one file per scene, in `scenes/`. Writers work in Final Draft, Fountain apps, PDF, and Word. This skill moves scripts between the two without losing formatting.

The script is `scripts/script_translator.py` in this skill's folder. It uses only the Python standard library. Reading PDFs needs `pdftotext` (poppler) or the `pypdf` package; if neither is installed, run `pip install pypdf` first.

## Ingest: the writer shares a script

1. Save the writer's file into the project's `scripts/` folder if it isn't there already. Never modify the original.
2. Run:
   ```bash
   python3 <skill folder>/scripts/script_translator.py ingest scripts/<file> --out scenes
   ```
3. Read `scenes/index.md` and tell the writer in one or two plain sentences what you found: number of scenes, estimated page count, and anything that looked wrong.
4. For PDFs, spot-check two or three scene files. PDF reading infers elements from indentation, so check that character names, dialogue, and transitions landed in the right place, and fix any mistakes in the scene files.

Notes:
- `.fountain` and `.fdx` translate exactly. PDFs lose forced page breaks and title-page casing, and scanned PDFs with no text layer can't be read without OCR; say so if that happens.
- Re-ingesting replaces the numbered scene files in `scenes/`. If revisions exist in `revisions/`, warn the writer before re-ingesting.

## Compile: the writer wants pages back

Run:
```bash
python3 <skill folder>/scripts/script_translator.py compile scenes --to <fdx|fountain|pdf|docx> --out exports/<title>-<draft or color>.<ext>
```

- `fdx` opens in Final Draft, and imports into most screenwriting apps.
- `fountain` opens in Highland, Slugline, Fade In, WriterSolo, Beat, and any text editor.
- `pdf` is print- and email-ready: Courier 12pt, 1.5-inch left margin, page numbers, (MORE) and (CONT'D) on split speeches.
- `docx` opens in Word or Google Docs with screenplay indents in Courier New 12pt.

Default to the format the writer gave you. Offer the others in one line.

## Convert a single file

```bash
python3 <skill folder>/scripts/script_translator.py convert <input> <output>
```

## Limits to tell the writer about when they matter

- Bold, italic, and underline markup is not carried into .fdx, .pdf, or .docx.
- Dual dialogue is kept in .fdx and .fountain. In .pdf and .docx the two speeches are stacked rather than side by side.
- Revision marks, scene locking, and Final Draft tagging are not carried over. Compile a clean draft, then lock or color pages in Final Draft if the production needs it.
