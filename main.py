from playwright.sync_api import sync_playwright
import random
from playwright.async_api import Locator
from playwright.sync_api import Page
from typing import Literal

BASE = "https://x.com"
Mode = Literal["retweets", "posts", "likes"]
username = ''
display_name = ''
email = ''
password = ''
# MODE = "posts"
MODE = "likes"
def goto_section(page: Page, mode: Mode):
    if mode == "retweets":
        url = f"{BASE}/{username}"
    elif mode == "posts":
        url = f"{BASE}/{username}/with_replies"
    elif mode == "likes":
        url = f"{BASE}/{username}/likes"
    else:
        raise ValueError("Invalid mode")
    page.goto(url, wait_until="domcontentloaded")
    # small human-like delay
    page.wait_for_timeout(random.uniform(600, 1400))

def unlike_post(tweet: Locator, page: Page, i: int):
    unlike_button = tweet.locator('button[data-testid="unlike"]')
    if unlike_button.count() > 0:
        page.wait_for_timeout(random.uniform(400, 1500))
        unlike_button.click()
        page.wait_for_timeout(random.uniform(400, 1500))
        print(f"Unlike confirmed on tweet {i + 1} 💔")
        return 0
    else:
        print(f"Tweet {i + 1} is not liked or unlike button not found.")
        return -1

def undo_repost(tweet: Locator, page: Page, i: int):
    undo_button = tweet.locator('button[data-testid="unretweet"]')
    if undo_button.count() > 0:
        page.wait_for_timeout(random.uniform(400, 1500))
        undo_button.click()
        confirm_button = page.locator('div[data-testid="unretweetConfirm"]')
        confirm_button.wait_for(state="visible", timeout=1400)
        confirm_button.click()
        page.wait_for_timeout(random.uniform(400, 1500))
        print(f"Undo repost confirmed on tweet {i + 1} ✅")
        return 0
    else:
        print(f"Tweet {i + 1} is not reposted or undo button not found.")
        return -1

def delete_post(tweet: Locator, page: Page, i: int):
    if tweet.locator("span", has_text=display_name).count() > 0:
        print("this is my post!")
        caret = tweet.locator('button[data-testid="caret"]')
        if caret.count() == 0:
            print(f"[{i}] No caret menu in this tweet.")
            return -1
        page.wait_for_timeout(random.uniform(300, 800))
        caret.click()

        # 2) Click the "Delete" menu item (menu is rendered at page level)
        try:
            # Prefer ARIA role selector
            delete_item = page.get_by_role("menuitem", name="Delete")
            delete_item.wait_for(state="visible", timeout=3000)
        except Exception:
            # Fallback to text selector if role isn’t available
            delete_item = page.locator('[role="menuitem"]:has-text("Delete")').first
            delete_item.wait_for(state="visible", timeout=3000)

        delete_item.click()

        # 3) Confirm delete in the sheet/dialog
        try:
            # Twitter/X uses this test id in confirmation sheets
            confirm = page.locator('[data-testid="confirmationSheetConfirm"]')
            confirm.wait_for(state="visible", timeout=3000)
            confirm.click()
        except Exception:
            # Fallback: a button with text "Delete"
            page.locator('button:has-text("Delete")').first.click()

        page.wait_for_timeout(random.uniform(400, 900))
        print(f"[{i}] Tweet deleted ✅")
        return 0
    else:
        print("this is not my post trying to undo repost")
        return undo_repost(tweet, page, i)

def collect_and_process(page: Page, mode: Mode = 'likes', target=20, max_stalls=3 ) -> int:
    seen = set()
    stalls = 0
    processed = 0

    def harvest_batch():
        nonlocal processed
        articles = page.locator("article[data-testid='tweet']")
        n = articles.count()
        for idx in range(n):
            tweet = articles.nth(idx)
            a = tweet.locator("a[href*='/status/']").first
            try:
                href = a.get_attribute("href", timeout=10000)
            except Exception  as e:
                print("Failed on tweet:", href, e)
                continue
            if not href:
                continue
            if href.startswith("/"):
                href = "https://x.com" + href
            if href in seen:
                continue
            seen.add(href)

            try:
                if mode == "retweets":
                    processed += undo_repost(tweet, page, processed)
                elif mode == "posts":
                    processed += delete_post(tweet, page, processed)
                elif mode == "likes":
                    processed += unlike_post(tweet, page, processed)
                else:
                    raise ValueError("Invalid mode")
            except Exception  as e:
                print("Failed on tweet:", href, e)

            processed += 1
            if processed >= target:
                break
        return n

    # initial harvest
    harvest_batch()

    while processed < target and stalls < max_stalls:
        # scroll (mouse.wheel is resilient to re-renders)
        try:
            page.mouse.wheel(0, 2200)
        except Exception as e:
            print(f"An unexpected error occurred: {e}")
            page.evaluate("window.scrollBy(0, 2500)")

        page.wait_for_timeout(random.uniform(800, 1500))

        before = len(seen)
        harvest_batch()
        after = len(seen)

        if after == before:
            stalls += 1
        else:
            stalls = 0

    print(f"Processed {processed} tweets (attempted undo repost).")
    return processed

# def download_media(url, filename, directory=media_dir):
#     """Download media file from URL and save to directory with filename."""
#     try:
#         response = requests.get(url, stream=True)
#         if response.status_code == 200:
#             # Ensure unique filename by appending timestamp if needed
#             base, ext = os.path.splitext(filename)
#             filepath = os.path.join(directory, f"{base}_{int(time.time())}{ext}")
#             with open(filepath, 'wb') as f:
#                 for chunk in response.iter_content(1024):
#                     if chunk:
#                         f.write(chunk)
#             print(f"Saved media: {filepath}")
#         else:
#             print(f"Failed to download {url}: Status code {response.status_code}")
#     except Exception as e:
#         print(f"Error downloading {url}: {e}")


USER_DATA_DIR = "my_twitter_profile"

with sync_playwright() as p:
    context = p.chromium.launch_persistent_context(
        user_data_dir=USER_DATA_DIR,
        headless=False,
        args=["--start-maximized"]
    )

    page = context.new_page()
    page.goto("https://twitter.com/login")

    #LOGIN=====LOGIN=====LOGIN=====LOGIN=====LOGIN=====LOGIN=====LOGIN=====LOGIN=====LOGIN=====LOGIN=====LOGIN=====LOGIN=====LOGIN=====LOGIN=====LOGIN

    try:
        page.wait_for_selector('span:has-text("Phone, email, or username")', state='visible', timeout=5000)
        page.wait_for_timeout(random.uniform(500, 1500))

        #click on the user name box
        page.click('label:has(span:has-text("Phone, email, or username")) input')
        page.wait_for_timeout(random.uniform(500, 1500))

        # fill the user name box with email
        page.fill('label:has(span:has-text("Phone, email, or username")) input', email)
        page.wait_for_timeout(random.uniform(500, 1500))

        #click on next
        page.click('button:has(span:has-text("Next"))')
        page.wait_for_timeout(random.uniform(500, 1500))

        # IF THE IS A PROBLEM WITH THE LOGIN!!!
        page.wait_for_selector('span:has-text("Phone or username")', state='visible',
                               timeout=8000)
        page.wait_for_timeout(random.uniform(500, 1500))

        page.click('label:has(span:has-text("Phone or username")) input')
        page.wait_for_timeout(random.uniform(300, 1000))

        page.fill('span:has-text("Phone or username")', username)
        page.wait_for_timeout(random.uniform(300, 1000))

        page.click('button:has(span:has-text("Next"))')
        page.wait_for_timeout(random.uniform(500, 1500))

        # PASSWORD
        page.wait_for_selector('span:has-text("password")', state='visible', timeout=3000)

        # Click the input field near the span with the text
        page.click('label:has(span:has-text("password")) input')

        # Fill the input field near the span with the text
        page.fill('label:has(span:has-text("password")) input', password)
    except Exception as e:
        print(f"Login page not found: {e}. Assuming already logged in.")

    # input("🔐 התחבר ידנית לטוויטר ואז לחץ Enter כאן...")


    # page.click('[data-testid="UserAvatar-Container-Orelmuseri"] a')
    # page.wait_for_timeout(1000)
    #
    # page.click('a[href="/Orelmuseri/with_replies"]')
    # page.wait_for_timeout(1000)
    #
    # page.click('a[href="/Orelmuseri/likes"]')

    # page.wait_for_timeout(10000)

    while True :
        goto_section(page,mode=MODE)
        page.wait_for_timeout(10000)

        tweets = collect_and_process(page, target=10000,mode = MODE)

    print(f"Found {tweets} tweets")

    page.close()

    context.close()
