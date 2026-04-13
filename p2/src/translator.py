import os
import json
import requests

class DocCheckTranslator:
    def __init__(self, examples_path):
        # Checks for exported env var first
        self.api_key = os.getenv("OPENROUTER_API_KEY")
        
        # If you hardcode it, do it here:
        # self.api_key = "sk-or-v1-..."

        if not self.api_key:
            raise ValueError("OPENROUTER_API_KEY not found. Run 'export OPENROUTER_API_KEY=...'")

        with open(examples_path, 'r') as f:
            self.examples = json.load(f)

    def _build_prompt(self, function_code, claim):
        prompt = "You are a formal verification assistant. Translate the natural language claim into exactly one C* assert() statement. Use 'result' for return values.\n\n"
        # Inject few-shot library
        for ex in self.examples:
            prompt += f"Function: {ex['function']}\nClaim: {ex['claim']}\nOutput: {ex['assertion']}\n\n"
        
        # Inject the current task
        prompt += f"Function: {function_code}\nClaim: {claim}\nOutput:"
        return prompt

    def translate(self, function_code, claim, model="deepseek/deepseek-r1"):
        """
        Sends request to OpenRouter. 
        Note: Model ID uses dashes, not dots (claude-3-5 vs claude-3.5).
        """
        prompt = self._build_prompt(function_code, claim)
        
        try:
            response = requests.post(
                url="https://openrouter.ai/api/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                    "HTTP-Referer": "http://localhost:3000",
                    "X-Title": "DocCheck"
                },
                data=json.dumps({
                    "model": model,
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.0,
                    "max_tokens": 100  # Crucial to avoid '402 Payment Required' token holds
                }),
                timeout=15
            )
            
            res_json = response.json()

            if response.status_code != 200:
                print(f"--- API ERROR ({response.status_code}) ---")
                print(json.dumps(res_json, indent=2))
                return ""

            if "choices" not in res_json:
                print("--- UNEXPECTED API RESPONSE ---")
                print(json.dumps(res_json, indent=2))
                return ""
                
            return res_json['choices'][0]['message']['content'].strip()

        except Exception as e:
            print(f"--- CONNECTION FAILURE --- \n{str(e)}")
            return ""
