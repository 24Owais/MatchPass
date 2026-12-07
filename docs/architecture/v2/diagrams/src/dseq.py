import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dio import sequence
out=sys.argv[1]
s8 = sequence("Cross-club request refused", [("u_staff","Brennock Rovers\nmanager"),("fe","Admin portal"),("api","Back-end API"),("db","RDS (RLS)"),("aud","Audit log"),("al","CloudWatch alarm")], [
 ("msg","u_staff","fe","Open Ashdane sales"),
 ("msg","fe","api","GET /clubs/{ashdane}/sales"),
 ("self","api",None,"Verify JWT: club = Brennock"),
 ("self","api",None,"Path club differs"),
 ("msg","api","aud","Denied cross-club attempt"),
 ("msg","api","al","Alert raised"),
 ("reply","api","fe","404 Not found (D-16)"),
 ("reply","fe","u_staff","Page not found"),
 ("note","api","db","Check 3: RLS returns no Ashdane rows even without check 2"),
], col_w=210, title="Key flow: a cross-club request is refused and audited (v2.0)")
s8.save(out+"/08-seq-cross-club-refused.drawio")
s9 = sequence("Chatbot refuses an injection", [("u_fan","Fan"),("ui","Chat UI"),("api","Back-end API"),("chat","Chat service"),("grd","Guardrails"),("aud","Audit log")], [
 ("msg","u_fan","ui","Ask for Ashdane orders"),
 ("msg","ui","api","Message, fan JWT"),
 ("self","api",None,"Mint scoped read-only token"),
 ("msg","api","chat","Message, scoped token"),
 ("msg","chat","grd","Check prompt"),
 ("reply","grd","chat","Prompt attack found"),
 ("msg","chat","aud","Refusal event, no token"),
 ("refuse","chat","ui","Fixed refusal, offer a person"),
 ("note","api","chat","Second line: no tool takes a club ID; the token reaches own orders only (SR-30)"),
], col_w=210, title="Key flow: the chatbot refuses a prompt injection (v2.0)")
s9.save(out+"/09-seq-chatbot-refusal.drawio")
s10 = sequence("Buy a ticket", [("u_fan","Fan"),("wr","Waiting room"),("fe","Fan front end"),("api","Back-end API"),("db","RDS"),("pay","Payment provider"),("q","SQS and email\nsender"),("aud","Audit log")], [
 ("msg","u_fan","wr","Join sale queue"),
 ("reply","wr","u_fan","Signed queue token"),
 ("msg","u_fan","fe","Choose seats"),
 ("msg","fe","api","POST /orders"),
 ("self","api",None,"Limit and bot checks"),
 ("msg","api","db","Hold seats, DB price"),
 ("msg","api","pay","Create hosted checkout"),
 ("reply","api","fe","Redirect to checkout"),
 ("msg","u_fan","pay","Pay (card data stays with provider)"),
 ("msg","pay","api","Signed webhook"),
 ("self","api",None,"Verify signature, amount"),
 ("msg","api","db","Issue tickets, outbox event"),
 ("msg","api","aud","Order completed"),
 ("msg","db","q","Relay: email job, IDs only"),
 ("reply","q","u_fan","Order email"),
], col_w=190, title="Key flow: buying a ticket end to end (v2.0)")
s10.save(out+"/10-seq-buy-ticket.drawio")
print("ok")
