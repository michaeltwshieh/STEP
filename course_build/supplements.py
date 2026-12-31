"""Keep transcripts and learner guidance available for study outside V2 sources."""
import argparse
import json
import re

import pypdfium2 as pdfium

from .catalog import MODULES
from .convert import normal, compact
from .sources import ROOT, NAMES, inspect, require, target, write


def supplement(code):
    dest = target("Markdown", code+"-supplemental")
    info = inspect(code)
    files = {}
    for role in ("Transcript", "Learner Journey"):
        path=ROOT/"Materials"/NAMES[code]/info[role]["filename"]
        with pdfium.PdfDocument(str(path)) as doc:
            pages = [normal(page.get_textpage().get_text_bounded()).replace("\r","").replace("\ufffe","-")
                     for page in doc]
        if role == "Learner Journey":
            files["Learner Journey.md"]="# Learner Journey\n\n"+pages[0].strip()+"\n"
            continue
        # Both 2025 transcript tables list 50 sessions. CLI35 labels 2.1 as 2:1.
        toc = "\n".join(pages[2:4])
        ids = re.findall(r"Module (\d+)[.:](\d+)",toc)
        require(len(ids)==len(set(ids))==50, "Transcript contents changed")
        output = {str(n):[] for n in range(1,len(MODULES[code])+1)}
        for j,(mod,lesson) in enumerate(ids):
            n = 5+2*j
            text = pages[n-1]
            require(re.search(rf"Module {mod}[.:]{lesson}\b",text), (code,n,mod,lesson))
            output[mod].append(f"## Session {mod}.{lesson}")
            for i in range(n,min(n+2,len(pages)+1)):
                raw = pages[i-1].strip()
                if not i%2 and raw.startswith(str(i)+"\nSTEP Advanced Certificate"):
                    raw="\n".join(raw.splitlines()[2:]).strip()
                if raw:
                    output[mod].extend([f"### PDF page {i}",raw])
        files["Transcript.md"] = "# Transcript index\n\n"+"\n\n".join(pages[:4])+"\n"
        for mod,blocks in output.items():
            require(blocks,mod)
            name=f"Transcript-Module-{int(mod):02}.md"
            files[name]=f"# Transcript — Module {mod}\n\n"+"\n\n".join(blocks)+"\n"
            files["Transcript.md"]+=f"\n- [Module {mod}]({name})"
    files["sources.json"]=json.dumps({r: info[r] for r in ("Transcript","Learner Journey")},indent=2)
    dest.mkdir()
    for name,text in files.items():
        write(dest/name,text)
    print(code,"50 sessions,",len(output),"modules and learner journey outside bot")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("course",choices=NAMES)
    supplement(parser.parse_args().course)
