import json

data = {
    "S1":  {"elements": ["a", "b", "c"], "weight": 2.0},
    "S2":  {"elements": ["c", "d", "e"], "weight": 1.5},
    "S3":  {"elements": ["e", "f"], "weight": 1.0},
    "S4":  {"elements": ["g", "h", "a"], "weight": 3.0},
    "S5":  {"elements": ["i", "j", "d"], "weight": 2.5},
    "S6":  {"elements": ["k", "l"], "weight": 1.8},
    "S7":  {"elements": ["m", "n", "b"], "weight": 2.2},
    "S8":  {"elements": ["o", "p", "c"], "weight": 1.7},
    "S9":  {"elements": ["f", "g", "h"], "weight": 2.3},
    "S10": {"elements": ["i", "j", "k"], "weight": 1.9}
}

with open("input.json", "w") as f:

    for set_id, value in data.items():
        line = f"{json.dumps(set_id)}\t{json.dumps(value)}\n"
        f.write(line)
