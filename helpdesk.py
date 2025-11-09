import requests
import json
import sys

class OllamaHelpdeskBot:
    def __init__(self, model_name="it-helpdesk-mistral:latest"):  # Add :latest tag
        self.model_name = model_name
        self.base_url = "http://localhost:11434"
        self.conversation_history = []
        
    def send_message(self, message, stream=False):
        """Send a message to the Ollama model"""
        url = f"{self.base_url}/api/generate"
        
        # Add context about being an IT help desk bot
        system_context = """You are an expert IT help desk assistant. Provide clear, step-by-step solutions for technical issues. Be professional and helpful."""
        
        prompt = f"{system_context}\n\nUser: {message}\nAssistant:"
        
        payload = {
            "model": self.model_name,
            "prompt": prompt,
            "stream": stream,
            "options": {
                "temperature": 0.7,
                "top_p": 0.9,
                "top_k": 40,
                "num_predict": 512
            }
        }
        
        try:
            response = requests.post(url, json=payload)
            response.raise_for_status()
            
            if stream:
                # Handle streaming response
                full_response = ""
                for line in response.iter_lines():
                    if line:
                        chunk = json.loads(line.decode('utf-8'))
                        if 'response' in chunk:
                            print(chunk['response'], end='', flush=True)
                            full_response += chunk['response']
                        if chunk.get('done', False):
                            break
                print()  # New line after streaming
                return full_response
            else:
                result = response.json()
                return result.get('response', '')
                
        except requests.exceptions.RequestException as e:
            print(f"Error communicating with Ollama: {e}")
            print("Make sure Ollama is running with: ollama serve")
            return None
    
    def interactive_chat(self):
        """Start an interactive chat session"""
        print("IT Help Desk Bot (Mistral 7B) - Type 'quit' to exit")
        print("=" * 50)
        
        while True:
            user_input = input("\nYou: ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'bye']:
                print("Goodbye! Have a great day!")
                break
            
            if not user_input:
                continue
                
            print("Assistant: ", end='', flush=True)
            response = self.send_message(user_input, stream=True)
            
            if response is None:
                break

def test_model():
    """Test if the model is working"""
    bot = OllamaHelpdeskBot()
    
    test_questions = [
        "My computer is running very slowly",
        "I can't log into my account",
        "My printer won't print",
        "I have a virus on my computer",
        "I accidentally deleted an important file"
    ]
    
    print("Testing IT Help Desk Bot...")
    print("=" * 50)
    
    for question in test_questions:
        print(f"\nQuestion: {question}")
        print("Answer: ", end='')
        response = bot.send_message(question, stream=True)
        print("-" * 50)

def main():
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        test_model()
    else:
        bot = OllamaHelpdeskBot()
        bot.interactive_chat()

if __name__ == "__main__":
    main()