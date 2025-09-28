This project is a Playwright automation script written in Python for managing and cleaning up your activity on X (Twitter).

It supports deleting posts, undoing reposts (retweets), and unliking tweets automatically.

✨ Features

Login automation – Uses Playwright to log into your X account (or reuse an existing browser session).

Modes of operation:

likes → Unlike tweets you previously liked 💔

retweets → Undo your reposts (retweets) ✅

posts → Delete your own posts 🗑

Safe browsing session – Runs in a persistent user data directory (my_twitter_profile) so you don’t need to log in every run.

Human-like behavior – Includes random delays and scrolling to mimic normal user actions.

Batch processing – Collects tweets on the page, processes them, and continues scrolling until the target amount is reached.

Requirements
Python 3.8+
Playwright
 with sync support

pip install playwright
playwright install chromium

Other Python packages: typing



Configure credentials inside main.py:

username = "your_username"

display_name = "Your Display Name"

email = "your_email@example.com"

password = "your_password"

MODE = "likes"   # choose: "likes", "retweets", or "posts"
