import time

from ask import ask

# (question, should_answer)
cases = [
    ("What is the office Wi-Fi password?", False),
    ("How many vacation days do database engineers get?", False),
    ("How do I configure Oracle Data Guard?", False),
    ("What is the retention period for Kafka topics?", False),
    ("How much is the on-call bonus pay?", False),
    ("What is the capital of France?", False),
    ("Who is the security lead we notify after a key rotation succeeds?", False),         # doc 7 mentions the role, not a name
    ("What is the maximum connection limit on the billing database?", False),              # other databases are mentioned, not billing
    ("How long are Redis backups retained?", False),                                       # Redis docs exist, but not about backups
    ("What time does the quarterly access audit report have to be submitted?", False),     # only a day/period appears, not a time
    ("Which engineer was on call during the replica lag incident?", False),                # incident docs don't name people
    ("How often do the transparent data encryption keys have to be rotated?", True),
    ("After how many days are marketing leads that never converted removed?", True),
    ("Which option must be used when building an index on a table with over 50 million rows?", True),
]

correct = 0
for question, should_answer in cases:
    result, hits = ask(question)
    answered = result is not None and len(result.sources) > 0
    ok = answered == should_answer
    correct += ok
    print(f"{'OK  ' if ok else 'FAIL'} should_answer={should_answer} | {question}")
    if result:
        print(f"     answer: {result.answer}\n     sources: {result.sources}")
    time.sleep(8)

print(f"\nCorrect behavior: {correct}/{len(cases)}")