# STEP course build and verification report

The two standalone packages use separate course-specific RoutePlan 2.1 schemas. Open either folder as its own workspace for ordinary practice only. For controlled testing, follow the [local blind-answer workflow](BLIND-WORKFLOW.md). Each contains its own instructions, indexed sources, schema, validator, isolation harness, tests and source manifest.

- [Trustees’ Duties — Investment and Management of the Trust Fund](../KnowledgeBase/Trustees-Duties-Exam-Bot-Routing-v2-Test/README.md)
- [Principles of International Taxation, AML and Compliance (International)](../KnowledgeBase/International-Taxation-AML-and-Compliance-Exam-Bot-Routing-v2-Test/README.md)

**Use these packages for practice.** See the [Astra audit and scenario results](AUDIT.md). The earlier Company Law candidate received a NO-GO in blind testing. The subject packages no longer require that candidate’s company approvals or Trusts classifications. See the [independent change review](review/CHANGE-REVIEW.md). Neither of these courses has an independent blind exam result or activation decision. Assessment format and permission to use assistance remain unverified.

## Coverage

| Checked item | Trustees’ Duties (CLI34) | Taxation (CLI35) |
|---|---:|---:|
| PDF pages in five downloads | 663 | 600 |
| Manual, appendix volume, syllabus pages | 386, 155, 18 | 387, 94, 14 |
| Manual modules / whole syllabus files | 12 / 1 | 11 / 1 |
| Additional introductory chapter | Within the Module 1 file | None |
| Reference appendices in bot / total in corpus | 24 / 24 including 22A | 6 / 8 |
| Manual notes extracted / included in bot | 209 / 209 | 284 / 282 |
| Appendix notes included | 12 | 17 |
| Images in bot / reproducible from full split | 0 / 197 | 0 / 103 |
| Transcript sessions outside bot | 50 | 50 |
| Bot tests passed | 76 | 82 |
| Clean package check | PASS | PASS |

The 47 repository tests cover source preservation, numerical examples, layout, packaging and the controlled local workflow. Manifest checks detect changes to registered files. They cannot judge whether an answer is correct.

### Standalone layout

Each package has one syllabus, indexed modules, reference appendices and three test files. The introduction to Trustees’ Duties is a distinct chapter in its first module. Neither package includes the manual answer key or a page-image folder. The Taxation package also excludes Appendices 7 and 8.

The original split archives are no longer part of the checkout. The build checks the source PDF identities and conversion hashes, then creates the answer-only subset in memory. If a full split archive exists, its source documents must match. Image verification can render the expected reference pages in memory. Keep any independent marking materials outside the practice packages.

### Extraction

All ten inputs matched their publisher IDs and expected page counts. PDFium opened the originals directly. Both syllabuses and the Taxation manual, appendices and transcript reported copy restrictions in PDF metadata. No password, decryption utility or settings change was needed. The original PDFs retain their filenames and hashes. No material was uploaded.

Docling processed the 1,054 core pages offline with OCR disabled. Of these, 438 used Docling text directly, 529 used text-layer recovery with Markdown headings, 67 were headers or spacers, and 20 were front matter. The page metadata in each `Markdown/<full course name>/coverage.json` gives the exact method, file hashes, page counts and linked-layout selection. The text-layer path handles displaced paragraphs, mixed footnotes and numerical differences. Footnotes use the printed number column and glyph heights. Brackets separate references from dates and amounts. The bot copy normalises a PDF line-break hyphen that sometimes appears as Unicode U+FFFE in intermediate Markdown.

The source checks compare word and number counts during conversion, then compare normalised alphanumeric character multiplicities against a second PDFium page-reading API. The tests verify chapter starts, ordered page markers, note sequences, references, syllabus coverage, images, manifests and package independence. Character counts do not establish reading order, exact typography, arithmetic, or table alignment. Selected page layouts were inspected, including the return formula on CLI34 manual PDF p. 54 and the accounts on CLI35 appendix PDF p. 73. The standalone files add column views where a table flattened, plus targeted formula, chart and accounting transcriptions. These cannot reproduce every graphical relationship. Flag ambiguity during answering. A separate reviewer can check the matching PDF layout after the answer is locked.

### Source discrepancies and assessment boundaries

- Trustees’ Duties manual PDF pp. 60, 157 and 322 contain conflicting appendix numbers. The actual questionnaire is 23, policy statements are 22 and 22A, and Appendix 21 contains the deed of gift and a short bill of sale. Appendix 20 is the administration agreement. Module 6 repeats section number 2.
- Taxation Appendix 8 names Module 4. The CRS case-study reference is in Module 6, PDF p. 189. The reference to another course’s Appendix 30 is external. The blind answer harness excludes the worked solutions in Appendices 7 and 8.
- The manual answer keys start at PDF pp. 331 and 343 respectively. The package build omits those pages, including Taxation notes 283–284. The packaged modules keep the questions. The supplemental transcripts and learner journeys remain outside the runtime sources.
- Historical checks during the original build included the Trustees’ Duties Module 2 total-return exercise and Taxation Module 6 reporting routes. The investment example gives 14% from a 100,000 capital gain and 40,000 dividend over 1,000,000. Its extracted answer line has an inconsistent intermediate number. The Taxation comparison distinguishes the two reporting destinations in the material. These were source checks, not scored model answers.

## Files and dependencies

The source folders under `Materials/` and `Markdown/` use the names in [sources.py](sources.py). The two practice package paths are in [catalog.py](catalog.py). Publisher IDs determine the role of each input. The original downloads need no renaming. The page boundaries and module ownership tables are in [catalog.py](catalog.py). Files under `routes/` and `runtime/` supply subject routing and the standalone workflows. The bots do not read these build files.

The build used the existing Python 3.14.6 virtual environment, Docling 2.104.0, cached layout and table models, pypdfium2 5.10.1 and Pillow with WebP support. The standalone checkers use Python’s standard library. The optional live isolation harness uses macOS sandbox-exec and Command Line Tools Python. Live tests exercise both validators with complete and incomplete synthetic records under the sandbox. They check the staged plans, reports and independent rubric hand-off. Synthetic CLI35 tests cover denial of a file outside the selected sources, staging, hash locking and evaluator preparation. The harness tests do not run an AI answerer.

Run these checks from the repository root. The two check-only commands stage fresh builds in disposable directories without changing either installed package.

```sh
.venv/bin/python -B -m course_build.package CLI34 --check-only
.venv/bin/python -B -m course_build.package CLI35 --check-only
.venv/bin/python -B -m unittest discover -s course_build/tests -v
for bot in KnowledgeBase/Trustees-Duties-Exam-Bot-Routing-v2-Test KnowledgeBase/International-Taxation-AML-and-Compliance-Exam-Bot-Routing-v2-Test
do
  .venv/bin/python -B "$bot/routing-v2/scripts/check_package.py"
  .venv/bin/python -B -m unittest discover -s "$bot/routing-v2/tests" -v
done
```

## Reproduction in a fresh build workspace

Use a clean workspace with the original downloads, Python dependencies, build files and empty output locations. Each stage refuses existing destinations. The splitter has no default course and no deletion step. Legacy instructions about wiping the output are obsolete. Use these commands only for a fresh build.

```sh
for code in CLI34 CLI35
do
  .venv/bin/python -B convert_pdfs.py "$code" || exit 1
  .venv/bin/python -B -m course_build.supplements "$code" || exit 1
  .venv/bin/python -B -m course_build.package "$code" || exit 1
done
```

An optional full archive can be built separately with `.venv/bin/python -B split_corpus.py "$code"` for a specified course in a fresh build workspace. It contains evaluation material. Keep it outside answer sessions.

Docling batches and verified input hashes are stored in `Markdown/<code>-docling/`. The supplemental study material is in `Markdown/<code>-supplemental/`. To reconcile an already completed batch in a fresh workspace with no corresponding Markdown course output, use `.venv/bin/python -B -m course_build.convert CLI34` or the equivalent for CLI35. A different edition needs new page boundaries, topic and appendix review, and independent footnote verification.
