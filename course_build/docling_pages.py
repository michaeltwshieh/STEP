"""Offline, page-addressable Docling intermediates for digital STEP PDFs."""
import argparse
import json
import os
from .sources import CORE, NAMES, ROOT, inspect, require, target, write


def main(code):
    records = inspect(code)
    dest = target("Markdown", code + "-docling")
    os.environ["HF_HUB_OFFLINE"] = "1"
    from docling.datamodel.base_models import InputFormat
    from docling.datamodel.pipeline_options import PdfPipelineOptions
    from docling.document_converter import DocumentConverter, PdfFormatOption
    opts = PdfPipelineOptions(do_ocr=False)
    converter = DocumentConverter(format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=opts)})
    dest.mkdir()
    write(dest / "inputs.json", json.dumps(records, indent=2))
    for role in CORE:
        info = records[role]
        path = ROOT / "Materials" / NAMES[code] / info["filename"]
        for start in range(1, info["pages"] + 1, 32):
            end = min(start + 31, info["pages"])
            result = converter.convert(path, page_range=(start, end))
            doc = result.document
            require(set(doc.pages) == set(range(start, end + 1)), (role, start, list(doc.pages)))
            pages = {str(i): doc.export_to_markdown(page_no=i) for i in doc.pages}
            write(dest / f"{role}-{start:03}.json", json.dumps(pages, ensure_ascii=False))
            print(code, role, start, end, result.status, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("course", choices=NAMES)
    main(parser.parse_args().course)
