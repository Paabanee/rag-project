import json
import csv

with open("data/docs.json") as f:
    docs = json.load(f)
    print("Length of docs:" , len(docs), "First doc title is ",docs[0]["title"],"Last doc title:",docs[-1]["title"])

count=0
for doc in docs:
    if len(doc['body']) >300:
        count+=1
print("Docs with body greater than 300 is: ", count)

longest = None
for doc in docs:
    if longest is None or len(doc['body'])> len(longest['body']):
        longest = doc
print("Longest body:", len(longest["body"]), "characters")
print("id:", longest["id"], "| title:", longest["title"])

body=docs[0]['body']
words=body.lower().split()

count ={}
for word in words:
    count[word] = count.get(word,0) +1

top3 = sorted(count.items(), key=lambda pair: pair[1], reverse=True)[:3]
print(top3)

ids =[]
for d in docs:
    if "backup" in d['title'].lower():
     ids.append(d['id'])

print("Ids with 'backup' in the title:", ids)
print("Count:", len(ids))

def length_stats(doc):
     lengths= [len(d["body"]) for d in docs]
     shortest=min(lengths)
     longest=max(lengths)
     average=sum(lengths)/len(lengths)
     return shortest,longest,average
shortest, longest, average = length_stats(docs)
print("shortest:", shortest)
print("longest:", longest)
print("average:", round(average, 1))


def clean_words(text):
    text=text.lower()
    cleaned=""
    for ch in text:
        if ch.isalnum() or ch == " ":
            cleaned += ch
    
    return cleaned.split()
print(clean_words("Backups run nightly; keep 30 days."))

with open("data/tittles.csv", "w", newline="") as f:
    writer=csv.writer(f)
    writer.writerow(["id","title"])
    for doc in docs:
        writer.writerow([doc["id"],doc["title"]])

with open("data/tittles.csv", newline="") as f:
    reader = csv.reader(f)
    rows = list(reader)

print("Rows including header:", len(rows))
print("Data rows:", len(rows) - 1)
print("First data row:", rows[1])

def load_docs(path):
    try:
        with open(path) as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"File not found: {path}")
        return []
    except json.JSONDecodeError as e:
         print(f"{path} is not valid JSON: {e}")
         return []

docs = load_docs("data/docs.json")
print(len(docs))  
print(load_docs("data/nope.json"))
print(load_docs("data/bad.json")) 
