"""Page numbers are 1-based PDF positions, checked against the two printed contents pages."""
from .sources import NAMES

BOTS = {"CLI34": "Trustees-Duties-Exam-Bot-Routing-v2-Test", "CLI35": "International-Taxation-AML-and-Compliance-Exam-Bot-Routing-v2-Test"}
# (manual start, syllabus start, manual title, topic cues, appendix labels)
MODULES = {
    "CLI34": [
        (19,3,"Trustee investment and management of the trust fund – law and practice","express and statutory powers, prudence, care, diversification, delegation, selection and review of managers, supervision","10 22 22A"),
        (51,5,"Asset allocation","historic total return, expected return, risk, standard deviation, diversification, liquidity, time horizon, genogram, risk appetite, investment policy statement (IPS), allocation models","1 22 22A 23"),
        (73,6,"Investing in cash and on the money markets","bank accounts, cash reserves, deposits, credit risk, Treasury bills, commercial paper, certificates of deposit, money market funds","2"),
        (91,7,"Bonds","debt, credit ratings, yields, coupon, maturity, bond pricing, interest rate risk, yield curve, securitisation, managing a bond portfolio","3 4"),
        (129,9,"Stocks and shares","equity, primary and secondary markets, IPO, exchanges, trading, technical analysis, sectors, portfolio selection, correlation, benchmarks, performance attribution and oversight","5 6 7 8 9 10 11 22 22A"),
        (167,10,"Derivatives, options","calls, puts, premium, strike, exercise, payoff, profit, hedging and pricing",""),
        (189,11,"Investment funds","collective investment schemes, open and closed funds, NAV, index trackers, ETFs, hedge funds, fees, offering memorandum and due diligence","12 13"),
        (223,12,"Structured investment products","structured notes, guarantees, capital protection, counterparty, participation, barriers, liquidity and term sheets","14"),
        (249,13,"Private equity","venture capital, buyouts, limited partner, general partner, commitments, carried interest, exits, private equity funds","12 15 16"),
        (277,14,"The settlor’s private operating company","concentrated holding, family business, control, Bartlett, anti-Bartlett, monitoring, company accounts, ratios, sale, indemnity, trust administration","17 18 19 20"),
        (305,16,"Real estate","property portfolio, agents, land, acquisition, financing, leasing, management and disposal",""),
        (319,18,"Moveable chattels","gifts, transfer of title, bill of sale, art, valuation, authenticity, provenance, inventory, safekeeping and insurance","21"),
    ],
    "CLI35": [
        (5,3,"Anti-Money Laundering I: Proceeds of crime","placement, layering, integration, predicate offences, knowledge, suspicion, CDD, beneficial owner, SAR, disclosure, consent, tipping off","2"),
        (37,4,"Anti-Money Laundering II: Counter terrorist financing, tax evasion and civil liability","CTF, proliferation financing, source of funds, tax evasion, dual criminality, dishonest assistance, constructive trusteeship","2"),
        (65,6,"Anti-Money Laundering III: Unexplained Wealth Orders, civil forfeiture of the proceeds of crime and sanctions","UWO, asset recovery, restraint, civil forfeiture, sanctions, Russia, freezing and reporting","6"),
        (83,7,"Principles of International Tax Law I: Introduction","tax base, types of taxation, nexus, residence, domicile, source, double taxation, treaties and tax havens",""),
        (119,8,"Principles of International Tax Law II: International tax law issues affecting companies, partnerships, trusts and foundations","entity classification, management and control, permanent establishment, partnerships, settlors, trustees, beneficiaries and foundations",""),
        (155,9,"Principles of International Tax Law III: Compulsory disclosure of tax-related information","exchange on request, automatic exchange, FATCA, CRS, financial institutions, NFE, controlling persons, reportable accounts, due diligence and reporting","1 7 8"),
        (193,10,"Principles of Risk Management","risk identification, impact, likelihood, assessment, risk appetite, controls, mitigation, risk register, monitoring and business continuity",""),
        (217,11,"Compliance I: The regulation of financial services providers","STEP Code of Professional Conduct, conflicts, supervision, enforcement, professional standards, regulatory models",""),
        (253,12,"Compliance II: The regulation of trust and company management services providers","GIFCS, TCSP, fiduciary business, licensing, fitness, transparency, investigative powers","3"),
        (271,13,"Compliance III: Confidentiality and compulsory disclosure of information","trust accounts, beneficiary requests, disclosure, letters of wishes, confidentiality, privilege, court orders, data protection, GDPR and compulsion","4 5"),
        (307,14,"Compliance IV: International transparency initiatives – FATF, EU and OECD","beneficial ownership registers, EU directives, UK PSC, trust registration, offshore registers, economic substance, BEPS, MDR and DOTAS",""),
    ],
}
INTRO = "Overview of a trustee’s duties when investing and managing the trust fund"
ANSWERS = {"CLI34": 331, "CLI35": 343}
APPENDICES = {
    "CLI34": [
        (5,"1","Genograms"),(7,"2","Credit ratings, money market securities"),(9,"3","Credit ratings, bonds"),
        (11,"4","The causes and effects of the global credit crisis, 2008/09"),(15,"5","The top 10 stock exchanges, 2020"),
        (19,"6","Financial data, Wall Street Journal, Financial Times"),(21,"7","Technical analysis, ‘chartism’"),
        (25,"8","Share dealing systems"),(31,"9","Industries and sectors, S&P Dow indexes"),
        (35,"10","Specimen investment management agreement"),(45,"11","Stock market indexes"),
        (49,"12","Specimen offering memorandum for sophisticated-investor fund"),(87,"13","Hedge funds: a historical introduction"),
        (91,"14","Structured products"),(111,"15","Largest private equity firms, by capital raised, 2020"),
        (113,"16","Limited partnership agreement"),(129,"17","Introduction to ratio analysis"),
        (135,"18","An introduction to the contents and layout of a company’s financial statements"),
        (139,"19","Deed of release and indemnity"),(141,"20","Trust administration agreement"),(143,"21","Deed of gift"),
        (145,"22","Investment policy statement"),(149,"22A","Investment policy statement"),(153,"23","Risk profile questionnaire"),
    ],
    "CLI35": [
        (5,"1","A brief history of the modern tax related disclosure and exchange of information initiatives"),
        (9,"2","AML and CTF legislation"),
        (25,"3","Group of International Finance Centre Supervisors – Standard on the Regulation of Trust and Corporate Service Providers"),
        (47,"4","Preparation of corporate accounts and accounting terminology"),(75,"5","Trust accounts"),
        (87,"6","United Kingdom (UK), European Union (EU), Crown Dependencies (CDs) and British Overseas Territories (BOTs) sanctions regimes against Russia, Russian citizens and entities"),
        (91,"7","Solutions to FATCA Case Studies 1–4 in Module 6"),(93,"8","Solutions to CRS Case Studies 5–8 in Module 4"),
    ],
}
NOTES = {"CLI34": {"Course Manual": 209, "Appendices": 12}, "CLI35": {"Course Manual": 284, "Appendices": 17}}
TAX_EXTERNAL_REFERENCE = """- Module 10 refers to another course’s Appendix 1 (manual PDF pp. 280 n. 214, 291 and 295) and Appendix 30 (p. 295 n. 239). Notes 216, 230 and 231 also cite external modules. The references are not local authorities. This course’s Appendix 1 is for tax exchange in Module 6. Do not substitute it for a trust instrument.
- Module 10 §2.4 (p. 290) excludes preparing trust and underlying-company accounts from the examinable syllabus. Distinguish the duty to account and disclosure. Use Appendices 4 and 5 for relevant background or an explicit practice request.
- Check jurisdiction in Appendix 2 and date and scope in Appendix 6. Appendix 6 is about sanctions, even where an accounting cross-reference suggests otherwise."""
WARNINGS = {
    "CLI34": """The introduction covers decision-making, settlor directions and administration. Read it for reserved powers or the role of a wealth manager.
- References to a separate certificate on manual pp. 7–8, 11, 25–27, 292–293 and 327 are external. In particular, the specimen instrument in Task 1A is not supplied here. Use only the question's exhibits and the actual local passage. Never substitute an identically numbered module or assume the contents of an absent clause.
- Manual PDF p. 60 points to 21 for the risk questionnaire. Use **23**. Page 157 points to 21 for policy examples. Choose **22** or **22A** by the facts. Compare both if the choice is unclear or a comparison is requested.
- Manual PDF p. 322 points to 20 for transfer documents. **20** covers administration. **21** contains the deed of gift (appendix PDF p. 143) and a bill of sale outline incorporating deed terms (p. 144). Check the schedule and flag any missing terms.
- For commercial paper (manual PDF p. 84), check money-market ratings in **2** (p. 7) despite the reference to **3**. Use **3** for bond ratings. Appendix 15 has separate 2020 and 2025 tables (pp. 111 and 112).
- Module 6 repeats section number 2. Cite heading and PDF page as well as the number.""",
    "CLI35": """Appendix 8 says Module 4 in its heading. The CRS exercises and reference to Appendix 8 occur in **Module 6** (PDF p. 189). Use the heading as printed and route by subject.
- Appendices 7 and 8 are worked solutions. Attempt exercises independently before comparing them. Exclude them from blind case-study tests.
""" + TAX_EXTERNAL_REFERENCE,
}


def sections(code, role):
    if role == "Appendices":
        return APPENDICES[code]
    rows = [(r[0 if role == "Course Manual" else 1], str(i), r[2])
            for i, r in enumerate(MODULES[code], 1)]
    if role == "Course Manual":
        if code == "CLI34":
            rows.insert(0, (5, "Introduction", INTRO))
        rows.append((ANSWERS[code], "Answers", "Answers to self-assessment questions"))
    return rows
