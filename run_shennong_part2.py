import pandas as pd
from playwright.sync_api import sync_playwright
import time
import csv
import os

# --- Config ---
INPUT_CSV = "evaluation_dataset_part2.csv"
OUTPUT_CSV = r"C:\Users\81807\Desktop\result_shennong_part2.csv"
TARGET_URL = "https://xinlun.fastersoft.com.cn"

START_INDEX = 1  # 基本1。再開時は自動計算されるため変更不要
INPUT_SELECTOR = ".to-send-input"

WAIT_TIME = 30
COOL_TIME = 3

def run():
    print("--- ShenNong Automation Start ---")

    # Load Data
    try:
        try:
            df = pd.read_csv(INPUT_CSV, encoding='utf-8')
        except:
            df = pd.read_csv(INPUT_CSV, encoding='gb18030')
    except:
        print(f"Error: {INPUT_CSV} not found.")
        return

    # Check Resume Point
    current_count = 0
    if os.path.isfile(OUTPUT_CSV):
        try:
            current_count = len(pd.read_csv(OUTPUT_CSV, encoding='utf-8-sig'))
        except:
            pass
    
    start_pos = max(current_count, START_INDEX - 1)
    print(f"Total: {len(df)}, Resume from: {start_pos + 1}")

    # Connect to Chrome (Start Chrome with: --remote-debugging-port=9222)
    with sync_playwright() as p:
        try:
            browser = p.chromium.connect_over_cdp("http://localhost:9222")
            context = browser.contexts[0]
            page = context.pages[0] if context.pages else context.new_page()
            
            if not context.pages:
                page.goto(TARGET_URL)
            
            time.sleep(2)

            for i in range(start_pos, len(df)):
                row = df.iloc[i]
                q = str(row.get('Question', ''))
                
                print(f"[{i+1}/{len(df)}] Processing...")
                ans = ""

                try:
                    # Input
                    try:
                        page.click(INPUT_SELECTOR)
                        page.fill(INPUT_SELECTOR, "")
                        time.sleep(0.5)
                        page.fill(INPUT_SELECTOR, q)
                    except:
                        print("Input Error: Field not found.")
                        time.sleep(5)
                        continue

                    time.sleep(1)

                    # Send
                    btns = [".send-btn", ".to-send-btn", ".icon-send", "div[class*='send']", "button[class*='send']", ".submit-btn", "svg"]
                    sent = False
                    for b in btns:
                        if page.query_selector(f"{b}:visible"):
                            page.click(b)
                            sent = True
                            break
                    if not sent:
                        page.press(INPUT_SELECTOR, "Enter")

                    time.sleep(WAIT_TIME)

                    # Fetch
                    ps = page.query_selector_all("p")
                    if ps:
                        for k in range(1, 10):
                            if len(ps) >= k:
                                t = ps[-k].inner_text().strip()
                                if t and t != q and len(t) > 1:
                                    ans = t
                                    break
                    
                    if not ans: ans = "Fetch Failed"

                except Exception as e:
                    print(f"Loop Error: {e}")
                    ans = "ERROR"

                # Save
                write_header = not os.path.isfile(OUTPUT_CSV) or os.stat(OUTPUT_CSV).st_size == 0
                with open(OUTPUT_CSV, "a", encoding='utf-8-sig', newline='') as f:
                    writer = csv.writer(f, quoting=csv.QUOTE_MINIMAL)
                    if write_header:
                        writer.writerow(["Dimension", "Question", "Ground_Truth", "Model_Answer"])
                    writer.writerow([row.get('Dimension',''), q, row.get('Ground_Truth',''), ans])

                time.sleep(COOL_TIME)

        except Exception as e:
            print(f"Connection/Global Error: {e}")

if __name__ == "__main__":
    run()