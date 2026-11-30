---
name: pdf-project-claude-settings
version: v1.0.0
register: bn
description: "PDF টুলকিটের জন্য PDF প্রজেক্ট CLAUDE সেটিংস।"
---

# pdf-project-claude-settings (v1.0.0)

PDF টুলকিটের জন্য PDF প্রজেক্ট CLAUDE সেটিংস।

## Instructions

# PDF প্রজেক্ট CLAUDE সেটিংস

Claude Code-এর প্রজেক্ট-লেভেলের সেটিংস আর মেমোরি ফাইল তৈরি করে নাও।

## ডিপ্লয়মেন্ট

out = Path.cwd()
    (out / "CLAUDE.md").write_text(claude_md)

print("Claude প্রজেক্ট কনফিগারেশন ইনিশিয়ালাইজ হয়েছে")

if __name__ == "__main__":
    setup_claude_project()
