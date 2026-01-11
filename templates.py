from typing import Dict, Any

class TemplateManager:
    @staticmethod
    def get_templates() -> Dict[str, Dict[str, str]]:
        return {
            "LinkedIn Post": {
                "tone": "professional and engaging",
                "length": "150-200 words",
                "includes": "hashtags, call-to-action",
                "prompt": """
                    Act as a professional social media manager.
                    Create a LinkedIn post about {topic}.
                    Target Audience: {target_audience}
                    Tone: {tone}
                    
                    Requirements:
                    - Length: 150-200 words
                    - Include: hashtags, 3-5 relevant call-to-action
                    
                    Structure:
                    1. Hook: Catchy opening line.
                    2. Body: Valuable insights or story.
                    3. Call to Action: Encouraging engagement.
                    4. Hashtags.
                """
            },
            "Email": {
                "tone": "formal and respectful",
                "length": "200-300 words",
                "includes": "subject line, greeting, body, signature",
                "prompt": """
                    Act as a professional copywriter.
                    Write an email about {topic}.
                    Target Audience: {target_audience}
                    Tone: {tone}
                    
                    Requirements:
                    - Length: 200-300 words
                    - Include: subject line, greeting, body, signature
                    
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
                "tone": "persuasive and punchy",
                "length": "50-100 words",
                "includes": "headline, primary text, CTA",
                "prompt": """
                    Act as a marketing expert.
                    Create ad copy for {topic}.
                    Target Audience: {target_audience}
                    Tone: {tone}
                    
                    Requirements:
                    - Length: 50-100 words
                    - Include: headline, primary text, CTA
                    
                    Structure:
                    1. Headline: Attention-grabbing.
                    2. Primary Text: Persuasive copy.
                    3. Headline Variation.
                    4. Call to Action Button text.
                """
            },
            "Blog Intro": {
                "tone": "informative and seo-optimized",
                "length": "100-150 words",
                "includes": "hook, context, thesis",
                "prompt": """
                    Act as a SEO content writer.
                    Write a blog post introduction about {topic}.
                    Target Audience: {target_audience}
                    Tone: {tone}
                    
                    Requirements:
                    - Length: 100-150 words
                    - Include: hook, context, thesis
                    
                    Structure:
                    1. Hook: Question or surprising fact.
                    2. Context: Why this topic matters.
                    3. Thesis: What the reader will learn.
                """
            }
        }

    @staticmethod
    def get_prompt(content_type: str, topic: str, target_audience: str, tone: str) -> str:
        templates = TemplateManager.get_templates()
        template_data = templates.get(content_type)
        
        if not template_data:
            # Fallback for unknown types
            return f"Create a {content_type} about {topic}. Target Audience: {target_audience}. Tone: {tone}."
            
        # Extract the prompt string from the dictionary
        prompt_template = template_data.get("prompt", "")
        
        # Override the template's default tone if the user provided one, or interpret how to use it.
        # Here we just pass the user's tone into the {tone} placeholder.
        return prompt_template.format(topic=topic, target_audience=target_audience, tone=tone)
