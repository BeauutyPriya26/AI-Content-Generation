from typing import Dict, Any
from backend.storage import StorageManager

class TemplateManager:
    @staticmethod
    def get_defaults() -> Dict[str, Dict[str, str]]:
        return {
            "LinkedIn Post": {
                "prompt": """
                    Act as a professional social media manager.
                    Create a LinkedIn post about {topic}.
                    
                    Target Audience: {target_audience}
                    Tone: {tone}
                    Desired Length: {length}
                    Keywords to Include: {keywords}
                    
                    Requirements:
                    - Use appropriate emojis.
                    - Include 3-5 relevant hashtags at the end.
                    - Focus on engagement hooks.
                    - Length should be approximately {length}.
                    
                    Structure:
                    1. Hook: Catchy opening line.
                    2. Body: Valuable insights or story.
                    3. Call to Action: Encouraging engagement.
                    4. Hashtags.
                """
            },
            "Email": {
                "prompt": """
                    Act as a professional copywriter.
                    Write an email about {topic}.
                    
                    Target Audience: {target_audience}
                    Tone: {tone}
                    Desired Length: {length}
                    Keywords to Include: {keywords}
                    
                    Requirements:
                    - Subject line must be catchy.
                    - Professional formatting.
                    - Length should be approximately {length}.
                    
                    Structure:
                    1. Subject Line: Compelling and concise.
                    2. Salutation: Professional greeting.
                    3. Opening: Clear purpose.
                    4. Body: Key details and benefits.
                    5. Closing: Clear call to action.
                    6. Sign-off.
                """
            },
            "Ad Copy": {
                "prompt": """
                    Act as a marketing expert.
                    Create ad copy for {topic}.
                    
                    Target Audience: {target_audience}
                    Tone: {tone}
                    Desired Length: {length}
                    Keywords to Include: {keywords}
                    
                    Requirements:
                    - Focus on high conversion.
                    - Strong Call to Action (CTA).
                    - Persuasive language.
                    - Length should be approximately {length}.
                    
                    Structure:
                    1. Headline: Attention-grabbing.
                    2. Primary Text: Persuasive copy.
                    3. Headline Variation.
                    4. Call to Action Button text.
                """
            },
            "Blog Intro": {
                "prompt": """
                    Act as a SEO content writer.
                    Write a blog post introduction about {topic}.
                    
                    Target Audience: {target_audience}
                    Tone: {tone}
                    Desired Length: {length}
                    Keywords to Include: {keywords}
                    
                    Requirements:
                    - SEO optimized.
                    - Engagement hook.
                    - Length should be approximately {length}.
                    
                    Structure:
                    1. Hook: Question or surprising fact.
                    2. Context: Why this topic matters.
                    3. Thesis: What the reader will learn.
                """
            }
        }

    @staticmethod
    def get_templates() -> Dict[str, Dict[str, str]]:
        # Get defaults
        templates = TemplateManager.get_defaults()
        
        # Merge with DB templates
        try:
            db = StorageManager()
            custom_templates = db.get_custom_templates()
            for ct in custom_templates:
                templates[ct['name']] = {"prompt": ct['template_text'], "type": ct['content_type']}
        except Exception as e:
            print(f"Error loading custom templates: {e}")
            
        return templates

    @staticmethod
    def get_prompt(content_type: str, topic: str, target_audience: str, tone: str, length: str, keywords: str) -> str:
        templates = TemplateManager.get_templates()
        template_data = templates.get(content_type)
        
        if not template_data:
            # Fallback for unknown types
            return f"Create a {content_type} about {topic}. Target Audience: {target_audience}. Tone: {tone}. Length: {length}. Keywords: {keywords}."
            
        # Extract the prompt string from the dictionary
        prompt_template = template_data.get("prompt", "")
        
        # Handle potential missing keys gracefully or just let format fail if user made bad template
        # We'll use safe formatting (replace missing keys with placeholders or empty)
        # But standard .format raises KeyError. Let's use it as is for now but we should validate templates on save.
        
        return prompt_template.format(
            topic=topic,
            target_audience=target_audience,
            tone=tone,
            length=length,
            keywords=keywords if keywords else "None"
        )
