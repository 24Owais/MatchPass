"""Builds the tables in ../traceability.md and checks that every requirement,
decision and infrastructure need in requirements.md maps to at least one
artefact. Exits 1 if any ID is missing or unknown.

Usage: python3 traceability.py   (rewrites the text between the markers in ../traceability.md)
"""
import os,re,sys
HERE=os.path.dirname(os.path.abspath(__file__))
req=open(os.path.join(HERE,'..','..','..','requirements','requirements.md')).read()
def short(i):
    m=re.search(r'^\| '+re.escape(i)+r' \| (.+?) \|',req,re.M)
    return m.group(1) if m else None
M={
# FR
'FR-01':"Level 1 P4a, F2; X-14; ADR-11; FAN",
'FR-02':"Level 1 P4a, F2; ADR-11",
'FR-03':"Level 1 P4b, F4; ADR-11; STAFF_ACCOUNT",
'FR-04':"Level 1 P5; club isolation check 2; X-21; ADR-20",
'FR-05':"ADR-11; STAFF_ACCOUNT",
'FR-06':"ADR-11; STAFF_ACCOUNT retention (RQ-08); journey missing (GQ-10)",
'FR-07':"Club isolation diagram; L2-3; ADR-02; data catalogue club key",
'FR-08':"FAN (no club key); ADR-02",
'FR-09':"Level 1 P5; data catalogue FAN row",
'FR-10':"Level 1 P1, F1, F6; FIXTURE",
'FR-11':"Buying a ticket sequence; Level 2 payment 5.1 to 5.5; ORDER, TICKET",
'FR-12':"Level 2 payment L2-2, L2-10; SEAT_HOLD",
'FR-13':"Level 2 payment 5.1; FIXTURE",
'FR-14':"Level 1 F6; ORDER",
'FR-15':"Level 1 F16 to F19; X-16, X-20; ADR-16; DOCUMENT, DOCUMENT_GRANT",
'FR-16':"Level 1 F16; ADR-16; DOCUMENT",
'FR-17':"FAN retention (AS-10); GQ-14; journey missing (GQ-10)",
'FR-18':"RESALE_LISTING; HLD back-end API",
'FR-19':"TICKET; ADR-22 reissue worker",
'FR-20':"TICKET; HLD back-end API",
'FR-21':"Runtime view edge; ADR-09; ADR-24 queue position",
'FR-22':"TICKET face value; HLD back-end API",
'FR-23':"Level 1 P2; ADR-07; ADR-14",
'FR-24':"Level 1 F7; FIXTURE, PRICE_BAND",
'FR-25':"REFUND_REQUEST flag; HLD admin portal",
'FR-26':"Level 1 F20; ADR-25 outbox",
'FR-27':"Level 1 F35; X-18; ADR-22",
'FR-28':"CLUB; HLD admin portal",
'FR-29':"Level 1 P3, F5, F8; ADR-03; PARTNER_CONTRACT",
'FR-30':"Level 1 P3; X-15",
'FR-31':"API_KEY; ADR-03",
'FR-32':"Offline validation list; HLD partner API",
'FR-33':"Level 2 AI 6.3, D7; ADR-26, ADR-27",
'FR-34':"Level 2 AI 6.7, C10, C11; ADR-26",
'FR-35':"Level 2 AI (refund drafted, submitted through F6); ADR-26; D-23",
'FR-36':"Level 2 AI 6.9, C18; chatbot refusal sequence",
'FR-37':"Level 1 D4, F21, F36; ADR-06; X-26",
'FR-38':"D4 with Athena; ADR-06",
'FR-39':"Data catalogue retention; HLD retention jobs; RQ-01, RQ-02",
'FR-40':"Level 1 F24, F34; Level 2 payment L2-14 to L2-16; ADR-14, ADR-21, ADR-22",
# DR
'DR-01':"Data catalogue (whole document)",
'DR-02':"Data catalogue club key column; ADR-02",
'DR-03':"Data catalogue retention column; GQ-06",
'DR-04':"ADR-25 outbox reporting; ORDER, RESALE_LISTING",
'DR-05':"Audit record row in data catalogue; GQ-14",
# NFR
'NFR-01':"TB3 on every DFD; club isolation diagram; ADR-02; ADR-25",
'NFR-02':"HLD runtime view (2 AZs); deployment profiles table",
'NFR-03':"HLD runtime view",
'NFR-04':"ADR-07 CloudFront; ADR-24",
'NFR-05':"Level 1 P3; ADR-03",
'NFR-06':"ADR-09; ADR-23; deployment profiles table (node groups)",
'NFR-07':"Level 2 payment L2-2, L2-6; ADR-22 idempotency",
'NFR-08':"Level 2 payment controls table; RESALE_LISTING",
'NFR-09':"Level 1 D4, F21, F36",
'NFR-10':"ADR-06; deployment profiles table (Object Lock retention)",
'NFR-11':"ADR-28; D-25; TB6; GQ-01, GQ-05",
'NFR-12':"Data catalogue retention; HLD retention jobs",
'NFR-13':"HLD section 7; deployment profiles table (backups); GQ-08",
'NFR-14':"HLD fan front end and admin portal (not a diagram concern)",
'NFR-15':"HLD fan front end; offline validation list",
'NFR-16':"FIXTURE (UTC kick-off)",
'NFR-17':"ADR-17; HLD monitoring",
'NFR-18':"ADR-19; ADR-21; deployment profiles table",
'NFR-19':"Level 0 E4 (test mode); fictional note on every document",
'NFR-20':"ADR-08, ADR-10; deployment profiles diagram",
'NFR-21':"Level 1 P5 role check; HLD back-end API",
'NFR-22':"Level 2 AI 6.8 grounding; ADR-26",
'NFR-23':"HLD fan front end and admin portal (not a diagram concern)",
'NFR-24':"ADR-25 outbox reporting",
'NFR-25':"ADR-19; deployment profiles table (tags)",
'NFR-26':"ADR-19; deployment profiles table (recorded walkthrough fallback)",
}
SR={'SR-01':"Club isolation check 1; X-21",'SR-02':"Club isolation deny path; cross-club sequence; D-16",'SR-03':"Club isolation check 3; X-22; ADR-02",
'SR-04':"Level 2 AI 6.7; X-04, X-21",'SR-05':"X-14; ADR-11",'SR-06':"X-14; ADR-11",'SR-07':"X-09; HLD admin portal",'SR-08':"ADR-11; ADR-17",
'SR-09':"Level 2 payment controls table",'SR-10':"RESALE_LISTING; HLD back-end API",'SR-11':"HLD back-end API",'SR-12':"TICKET; HLD back-end API",
'SR-13':"ADR-09; X-13",'SR-14':"Level 2 payment L2-5; X-17",'SR-15':"Level 1 F16 to F18; X-16, X-24; ADR-16",'SR-16':"X-15; ADR-03",
'SR-17':"X-15",'SR-18':"X-15; API_KEY",'SR-19':"Level 1 F9; X-01; ADR-26",'SR-20':"ADR-26; D-23",'SR-21':"ADR-12; ADR-18",
'SR-22':"Level 2 AI 6.10; X-08; chat transcript row",'SR-23':"X-22; ADR-13, ADR-15",'SR-24':"ADR-17; chatbot refusal sequence",'SR-25':"ADR-18",
'SR-26':"X-19; ADR-14",'SR-27':"ADR-11",'SR-28':"HLD back-end API",'SR-29':"Deployment profiles diagram and table; ADR-10",
'SR-30':"Level 2 AI 6.6, 6.7; X-04; ADR-26",'SR-31':"Level 2 AI 6.3; X-03, X-12; ADR-27",'SR-32':"Level 2 AI 6.2, 6.4, 6.8; X-05; ADR-12",
'SR-33':"Level 2 AI 6.8; X-06",'SR-34':"Level 2 AI 6.5; X-02",'SR-35':"Deployment profiles table (chat limits); ADR-19",
'SR-36':"X-02, X-09; ADR-12, ADR-28",'SR-37':"X-02, X-08; data catalogue AI rows",'SR-38':"Level 2 AI 6.8, 6.9",'SR-39':"ADR-18; threat-model handover"}
M.update(SR)
D={'D-01':"Club isolation diagram; ADR-02",'D-02':"Data catalogue; TB5; ADR-16",'D-03':"Level 2 AI; ADR-26",'D-04':"RESALE_LISTING; Level 2 payment controls",
'D-05':"ADR-25 outbox reporting",'D-06':"HLD component catalogue (roles); X-21",'D-07':"ADR-11",'D-08':"HLD back-end API (role check)",
'D-09':"ADR-06; X-26",'D-10':"Fictional note on every document; Level 0 E4",'D-11':"ADR-08 (narrowed by D-18)",'D-12':"README status (no code yet)",
'D-13':"FAN",'D-14':"Level 2 payment; X-17",'D-15':"Offline validation list; TICKET",'D-16':"Cross-club sequence; club isolation deny path",
'D-17':"ADR-11; X-14",'D-18':"Deployment profiles diagram; ADR-10, ADR-23",'D-19':"ADR-08, ADR-10",'D-20':"ADR-11; deployment profiles (local)",
'D-21':"ADR-06; deployment profiles table",'D-22':"GQ-15; ADR-18",'D-23':"Level 2 AI; ADR-26",'D-24':"TB7; X-07, X-26; ADR-06",'D-25':"TB6; ADR-28; GQ-01",'D-26':"ADR-28; HLD runtime view; GQ-05",'D-27':"Data catalogue retention column; RQ-01 to RQ-09; GQ-06",'D-28':"Level 2 AI 6.2, 6.4, 6.8 (fail closed); X-05; GQ-12",'D-29':"Data catalogue FAN and audit rows; GQ-14"}
M.update(D)
INF={'INF-01':"ADR-11",'INF-02':"ADR-03, ADR-07",'INF-03':"ADR-02",'INF-04':"Level 1 D2, D2q",'INF-05':"ADR-16",'INF-06':"ADR-09",'INF-07':"Level 2 payment",
'INF-08':"ADR-12, ADR-27, ADR-28",'INF-09':"ADR-06",'INF-10':"HLD retention jobs",'INF-11':"ADR-14",'INF-12':"ADR-25 (no stream needed)",'INF-13':"ADR-10, ADR-19",'INF-14':"ADR-18"}
M.update(INF)
ids=re.findall(r'^\| ((?:FR|DR|NFR|SR|D|INF)-\d+) \|',req,re.M)
# add D-24, D-25 even if not yet in reqs
for x in ['D-24','D-25']:
    if x not in ids: ids.append(x)
missing=[i for i in ids if i not in M]
extra=[i for i in M if i not in ids]
if missing or extra:
    print("MISSING",missing,"EXTRA",extra); sys.exit(1)
# ADR coverage: every ADR referenced
allm=" ".join(M.values())
adrs=[f"ADR-{n:02d}" for n in range(1,29)]
unref=[a for a in adrs if a not in allm]
print("ADRs not referenced:",unref,file=sys.stderr)
groups=[("Decisions","D"),("Functional requirements","FR"),("Data requirements","DR"),("Non-functional requirements","NFR"),("Security requirements","SR"),("Infrastructure needs","INF")]
out=[]
for title,p in groups:
    out.append(f"## {title}\n\n| ID | Requirement (short) | Artefacts |\n| --- | --- | --- |")
    for i in ids:
        if i.split('-')[0]==p:
            s=short(i) or {'D-24':'Audit log and CloudTrail in a separate log-archive account','D-25':'Claude through the EU inference profile only; data in eu-west-2'}[i]
            s=re.sub(r'\*\*','',s); s=re.sub(r'\[([^\]]+)\]\([^)]+\)',r'\1',s)
            if len(s)>90: s=s[:s.rfind(' ',0,87)]+' ...'
            out.append(f"| {i} | {s} | {M[i]} |")
    out.append("")
doc=os.path.join(HERE,'..','traceability.md')
t=open(doc).read()
a,b='<!-- tables:start -->','<!-- tables:end -->'
t=t[:t.index(a)+len(a)]+"\n\n"+"\n".join(out)+"\n"+t[t.index(b):]
open(doc,'w').write(t)
print(len(ids),"ids covered")
