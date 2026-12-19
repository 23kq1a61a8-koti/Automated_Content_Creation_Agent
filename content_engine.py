"""Lightweight content-generation engine for the academic demo.

The default mode uses editable local templates so the project runs without paid API keys.
An optional Gemini integration can be added later with an API key and the official SDK.
"""
import re

def make_hashtags(topic):
    words = re.findall(r"[A-Za-z0-9]+", topic)
    tags = ["#" + w[:24].capitalize() for w in words[:5]]
    tags += ["#Learning", "#DigitalGrowth", "#AI"]
    return " ".join(dict.fromkeys(tags))

def generate_content(topic, platform, tone, audience=""):
    audience_text = f" for {audience}" if audience else ""
    hooks = {
        "Friendly": "Let's explore something interesting!",
        "Professional": "A practical perspective on an important topic:",
        "Motivational": "Small steps today can create big results tomorrow!",
        "Educational": "Here are a few useful points to understand:"
    }
    platform_notes = {
        "Instagram": "Save this post and share it with a friend.",
        "Facebook": "What do you think? Share your thoughts in the comments.",
        "LinkedIn": "What has your experience been? Join the discussion.",
        "X (Twitter)": "What is your take? Reply with your thoughts."
    }
    caption = (
        f"{hooks.get(tone, hooks['Friendly'])}\n\n"
        f"Today's topic: {topic}{audience_text}.\n\n"
        f"Understanding {topic} can help us learn, make better decisions, "
        f"and turn ideas into action. Start with the basics, practise regularly, "
        f"and keep improving step by step.\n\n"
        f"{platform_notes.get(platform, '')}"
    )
    return {"caption": caption, "hashtags": make_hashtags(topic)}
