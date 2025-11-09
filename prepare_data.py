import json
import random
import pandas as pd

# Load the JSON file
with open('intents.json', 'r', encoding='utf-8') as f:  # Added encoding='utf-8'
    data = json.load(f)

# Prepare list of examples
examples = []
for intent in data['intents']:
    tag = intent['tag']
    for pattern in intent['patterns']:
        response = random.choice(intent['responses'])  # Pick a random response for variety
        # Format as instruction-response (Alpaca style for SFT)
        text = f"### Instruction:\n{pattern}\n### Response:\n{response}"
        examples.append({"text": text, "tag": tag})  # Optional: Keep tag for reference

# Convert to DataFrame and save as JSONL
df = pd.DataFrame(examples)
df.to_json('helpdesk_train.jsonl', orient='records', lines=True)
print(f"Created {len(examples)} training examples in helpdesk_train.jsonl")