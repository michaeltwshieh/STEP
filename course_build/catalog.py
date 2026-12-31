"""Page numbers are 1-based PDF positions, checked against the two printed contents pages."""
from .sources import NAMES

BOTS = {"CLI34": "Trustees-Duties-Exam-Bot-Routing-v2-Test", "CLI35": "International-Taxation-AML-and-Compliance-Exam-Bot-Routing-v2-Test"}
# (manual start, syllabus start, manual title, topic cues, appendix labels)
MODULES = {
    "CLI34": [
        (19,3,"Trustee investment and management of the trust fund – law and practice","express and statutory powers, prudence, care, diversification, delegation, selection and review of managers, supervision","10 22 22A"),
        (51,5,"Asset allocation","historic total return, risk, correlation, diversification, liquidity, time horizon, genogram, risk appetite, investment policy statement (IPS), strategic allocation","1 22 22A 23"),
        (73,6,"Investing in cash and on the money markets","bank accounts, cash reserves, deposits, credit risk, Treasury bills, commercial paper, certificates of deposit, money market funds","2"),
        (91,7,"Bonds","debt, credit ratings, yields, coupon, maturity, bond pricing, interest rate risk, duration, securitisation, managing a bond portfolio","3 4"),
        (129,9,"Stocks and shares","equity, primary and secondary markets, IPO, exchanges, trading, technical analysis, sectors, portfolio selection, benchmarks, performance attribution and oversight","5 6 7 8 9 10 11 22 22A"),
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
        (37,4,"Anti-Money Laundering II: Counter terrorist financing, tax evasion and civil liability","CTF, proliferation financing, source of funds, tax evasion, dual criminality, knowing receipt, dishonest assistance","2"),
        (65,6,"Anti-Money Laundering III: Unexplained Wealth Orders, civil forfeiture of the proceeds of crime and sanctions","UWO, asset recovery, restraint, civil forfeiture, sanctions, Russia, freezing and reporting","6"),
        (83,7,"Principles of International Tax Law I: Introduction","tax base, types of taxation, nexus, residence, domicile, source, double taxation, treaties and tax havens",""),
        (119,8,"Principles of International Tax Law II: International tax law issues affecting companies, partnerships, trusts and foundations","entity classification, management and control, permanent establishment, partnerships, settlors, trustees, beneficiaries and foundations",""),
        (155,9,"Principles of International Tax Law III: Compulsory disclosure of tax-related information","exchange on request, automatic exchange, FATCA, CRS, financial institutions, NFE, controlling persons, reportable accounts, due diligence and reporting","1 7 8"),
        (193,10,"Principles of Risk Management","risk identification, impact, likelihood, assessment, risk appetite, controls, mitigation, risk register, monitoring and business continuity",""),
        (217,11,"Compliance I: The regulation of financial services providers","STEP Code of Professional Conduct, conflicts, supervision, enforcement, professional standards, regulatory models",""),
        (253,12,"Compliance II: The regulation of trust and company management services providers","GIFCS, TCSP, fiduciary business, licensing, fitness, transparency, investigative powers","3"),
        (271,13,"Compliance III: Confidentiality and compulsory disclosure of information","trust accounts, beneficiary requests, disclosure, letters of wishes, confidentiality, privilege, court orders, data protection, GDPR and compulsion","1 4 5"),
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
TAX_EXTERNAL_REFERENCE = '- A reference to Appendix 30 of the separate Trusts course (manual PDF p. 295) is external. Do not import it. Check the jurisdiction in Appendix 2 and the date and scope of Appendix 6 before relying on either.'
WARNINGS = {
    "CLI34": """The introduction covers decision-making, settlor directions and administration. Read it for reserved powers or the role of a wealth manager.
- Manual PDF p. 60 points to 21 for the risk questionnaire. Use **23**. Page 157 points to 21 for policy examples. Use **22 and 22A**. Compare the two before choosing a form.
- Manual PDF p. 322 points to 20 for transfer documents. **20** is administration, **21** is a deed of gift. Do not invent a bill of sale. Check money-market ratings in **2** and bond ratings in **3**.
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
