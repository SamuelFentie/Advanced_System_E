import time
from src.translator import DocCheckTranslator
from src.validator import extract_assertion, validate_c_star_assertion

def run_phase_2(function_code, claim):
    translator = DocCheckTranslator("data/few_shot_examples.json")
    max_retries = 3
    
    for attempt in range(max_retries):
        print(f"\n[Attempt {attempt + 1}] Processing with OpenRouter...")
        
        # Note: 'anthropic/claude-3-5-sonnet' is the identifier for OpenRouter
        raw_output = translator.translate(function_code, claim)
        
        if not raw_output:
            print("No output from API. Checking retries...")
            continue

        assertion = extract_assertion(raw_output)
        
        if validate_c_star_assertion(assertion):
            print("Translation validated successfully.")
            return assertion
        
        print(f"Validation failed for output: '{raw_output}'")
        time.sleep(1) # Brief pause before retry
        
    raise ValueError("Phase 2 failed: LLM unable to produce a syntactically correct C* assertion.")

if __name__ == "__main__":
    # Input data
    func_code = "int abs_val(int x) { if (x < 0) return -x; else return x; }"
    claim_text = "this function never returns a negative value"
    
    print("Starting DocCheck Phase 2: LLM Translation")
    print("=" * 40)
    
    try:
        final_assertion = run_phase_2(func_code, claim_text)
        print("\n" + "=" * 40)
        print(f"FUNCTION: {func_code}")
        print(f"CLAIM:    {claim_text}")
        print(f"RESULT:   {final_assertion}")
        print("=" * 40)
    except Exception as e:
        print(f"\nFATAL ERROR: {e}")
