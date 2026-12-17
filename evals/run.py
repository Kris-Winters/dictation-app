import json
from dictation_app.rewriter import rewrite
from dictation_app.settings import load_settings

correct = 0
count = 0
with open("evals/test_cases.json","r") as intests:
    tests = json.load(intests)
    for test in tests:
        out = rewrite(test["input"], load_settings()["api_key"])

        if out == test["expected"]:
            correct+=1
        else:
            print("input: "+test["input"])
            print("output was incorrect: "+out)
            print("expected:"+ test["expected"])
            
        count +=1


print("success: "+str((correct/count)*100)+"%")
