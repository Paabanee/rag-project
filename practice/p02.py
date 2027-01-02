from db import connect
import json

conn=connect()
#11. Turn each row into a dict like {"id": 1, "title": "...", "body": "..."}
with conn.cursor() as cur:
    cur.execute("select id,title,body from docs")
    rows=cur.fetchall()
    print(len(rows))
    columns = [d[0].lower() for d in cur.description]
    print(columns)
    docs = []
    for row in rows:
        doc =dict(zip(columns,row))
        docs.append(doc)
    #docs = [dict(zip(columns,row)) for row in rows]
    print(docs[0])
    print(len(docs))
conn.close()

#12. Count how many docs share each title. Print the 5 most common titles with their counts. 
with open("data/docs.json") as f:
    docs = json.load(f)
titles=[doc['title'] for doc in docs]
counts= {}
for t in titles:
    counts[t]=counts.get(t,0)+1

def get_count(pair):
    return pair[1]

ranked = sorted(counts.items(), key=get_count, reverse=True)

for title, count in ranked[:5]:
    print(f"{title}: {count}")

#13. Find duplicate bodies

with open("data/docs.json") as f:
    docs = json.load(f)

groups = {}
for doc in docs:
    key = doc["body"].lower().strip()
    groups.setdefault(key, []).append(doc["id"])

print("unique bodies:", len(groups))

duplicate_groups = 0
for key, ids in groups.items():
    if len(ids) > 1:
        duplicate_groups += 1
        print("duplicate ids:", ids)

print("duplicate groups:", duplicate_groups)

#14: find near-duplicate clusters by the first word of the title.For every title used by more than one doc, print title: [ids]. This is the same pattern that caused your one retrieval miss.
with open("data/docs.json") as f:
    docs = json.load(f)

    groups={}
    for doc in docs:
        key = doc["title"].lower().split()[0]
        groups.setdefault(key, []).append(doc["id"])

    print("groups:", len(groups))
    for key,ids in groups.items():
        if len(ids)>1:
            print(f"{key}: {ids}")

#15: Join eval_set.json to docs.json on doc_id. For each question, print the question and the title of its expected doc. Build an id -> doc dict first instead of looping inside a loop. If an id is missing, print MISSING and keep going.

with open("data/docs.json") as f:
    docs = json.load(f)

with open("data/eval_set.json") as f:
    eval_set = json.load(f)

    by_id = {doc["id"]: doc for doc in docs}
    for item in eval_set:
        doc=by_id.get(item["doc_id"])
        if doc is None:
            print("MISSING", item["question"])
        else:
            print(f"{item['question']}: {doc['title']}")