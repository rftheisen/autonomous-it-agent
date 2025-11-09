import torch
import json
import random
from transformers import (
    AutoTokenizer, 
    AutoModelForCausalLM,
    TrainingArguments,
    Trainer
)
from datasets import Dataset
import os

# Use a very small model that should be cached or available locally
MODEL_NAME = "microsoft/DialoGPT-small"  # Very small model

def create_simple_dataset():
    """Create a simple dataset from our intents"""
    with open('intents.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    examples = []
    for intent in data['intents']:
        tag = intent['tag']
        for pattern in intent['patterns']:
            response = random.choice(intent['responses'])
            text = f"User: {pattern}\nAssistant: {response}"
            examples.append({"text": text, "tag": tag})
    
    return Dataset.from_list(examples)

def tokenize_function(examples, tokenizer):
    """Tokenize the examples"""
    return tokenizer(
        examples["text"],
        truncation=True,
        padding="max_length",
        max_length=512
    )

def main():
    print("Starting offline fine-tuning...")
    
    # Check if we have the training data
    if not os.path.exists('helpdesk_train.jsonl'):
        print("Creating training data...")
        # Import and run the data preparation
        exec(open('prepare_data.py').read())
    
    # Create dataset
    print("Creating dataset...")
    dataset = create_simple_dataset()
    
    # Try to load a cached model first
    cache_dir = "./model_cache"
    
    try:
        print(f"Trying to load {MODEL_NAME}...")
        tokenizer = AutoTokenizer.from_pretrained(
            MODEL_NAME,
            cache_dir=cache_dir,
            local_files_only=True  # Only use cached files
        )
        
        # Add padding token if it doesn't exist
        if tokenizer.pad_token is None:
            tokenizer.pad_token = tokenizer.eos_token
        
        model = AutoModelForCausalLM.from_pretrained(
            MODEL_NAME,
            cache_dir=cache_dir,
            local_files_only=True,
            torch_dtype=torch.float16,
            device_map="auto"  # Auto device placement
        )
        
        print("Model loaded successfully!")
        
    except Exception as e:
        print(f"Model loading failed: {e}")
        print("Please download the model first or use a different approach.")
        return
    
    # Tokenize dataset
    print("Tokenizing dataset...")
    tokenized_dataset = dataset.map(
        lambda x: tokenize_function(x, tokenizer),
        batched=True,
        remove_columns=["text", "tag"]
    )
    
    # Training arguments - very minimal
    training_args = TrainingArguments(
        output_dir="./results",
        num_train_epochs=1,  # Just 1 epoch
        per_device_train_batch_size=1,  # Very small batch
        gradient_accumulation_steps=4,
        learning_rate=5e-5,
        warmup_steps=0,
        logging_steps=1,
        save_steps=50,
        save_total_limit=1,
        fp16=True,
        dataloader_pin_memory=False,
        dataloader_num_workers=0,
        report_to="none"  # Disable wandb/tensorboard
    )
    
    # Create trainer
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=tokenized_dataset,
    )
    
    # Train
    print("Starting training...")
    trainer.train()
    
    # Save model
    print("Saving model...")
    model.save_pretrained("./simple_helpdesk_model")
    tokenizer.save_pretrained("./simple_helpdesk_model")
    
    print("Training completed! Model saved to ./simple_helpdesk_model")

if __name__ == "__main__":
    main()