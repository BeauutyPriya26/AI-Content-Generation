from backend.templates import TemplateManager

try:
    prompt = TemplateManager.get_prompt("LinkedIn Post", "AI Agents", "Techies", "Professional")
    print("SUCCESS: Prompt generated.")
    print(prompt[:50] + "...")
except Exception as e:
    print(f"FAILED: {e}")
