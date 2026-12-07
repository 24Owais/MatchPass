import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dio import Diagram, route, side
d = Diagram("Club isolation")
W=190;H=64
d.node("t","Club isolation: four independent checks and the system paths (v2.1)",20,0,700,28,kind="title")
d.node("req","Staff request\nGET /clubs/{id}/sales",20,60,W,H,kind="ext")
d.node("c1","1. API: verify JWT,\nclub ID from token",260,60,W,H)
d.node("c2","2. API: role allowed?\npath club = token club",500,60,W,H)
d.node("c3","3. Database: RLS\napp.club_id = token club",740,60,W,H)
d.node("c4","4. S3: IAM and signed\nURLs, own prefix only",980,60,W,H)
d.node("deny","Not found to the caller;\naudit record and alert (D-16)",500,200,W+40,H)
R=lambda *a,**k: route(d,*a,**k)
for a,b in (("req","c1"),("c1","c2"),("c2","c3"),("c3","c4")):
    R(f"e{a}",a,b,side(d,a,"r"),side(d,b,"l"),[])
d.node("sys","System path: outbox relay,\nwebhook, reports, retention",20,330,W,H,kind="ext")
d.node("s1","Own database role;\nno BYPASSRLS (D-33)",260,330,W,H)
d.node("s2","Audited SECURITY DEFINER\nfunction returns IDs only",500,330,W,H)
d.node("s3","Set that club's context\n(SET LOCAL), read under RLS",740,330,W,H)
d.node("s4","If no context is set:\nzero rows (SR-42, SR-44)",980,330,W,H)
for a,b in (("sys","s1"),("s1","s2"),("s2","s3")):
    R(f"e{a}",a,b,side(d,a,"r"),side(d,b,"l"),[])
R("es3","s3","s4",side(d,"s3","r"),side(d,"s4","l"),[],dashed=True)
R("ed","c2","deny",side(d,"c2","b"),(595,200),[],"mismatch",extra="strokeColor=#c92a2a;fontColor=#c92a2a;")
d.save(sys.argv[1]); print("\n".join(d.overlaps()) or "no shape overlaps")
