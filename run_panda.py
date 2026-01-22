import pandas as pd
from playwright.sync_api import sync_playwright
import time
import csv
import os

# 21952078 TAKEDA REIU
# panda

csv_path = "extracted_evaluation_data_zh(2).csv"
save_path = r"C:\Users\81807\Desktop\result_panda.csv"

# 42 start
start_from = 41 

def main():
    print("start processing...")

    try:
        df = pd.read_csv(csv_path, encoding='utf-8')
    except:
        df = pd.read_csv(csv_path, encoding='gb18030')

    # check existing
    current_idx = 0
    if os.path.isfile(save_path):
        try:
            temp = pd.read_csv(save_path, encoding='utf-8-sig')
            current_idx = len(temp)
        except:
            pass
    
    if current_idx < start_from:
        current_idx = start_from
    
    print("index:", current_idx)

    with sync_playwright() as p:
        try:
            browser = p.chromium.connect_over_cdp("http://localhost:9222")
            context = browser.contexts[0]
            page = context.pages[0]
            print("browser connected")
        except Exception as e:
            print("connect error", e)
            return

        for i in range(current_idx, len(df)):
            row = df.iloc[i]
            q = str(row.get('Question', ''))
            
            print(i, q[:10])
            ans = ""

            try:
                # input
                el = page.query_selector("textarea")
                if not el:
                    el = page.query_selector("div[contenteditable='true']")

                if el:
                    try:
                        el.fill(q)
                    except:
                        el.click()
                        page.keyboard.insert_text(q)
                else:
                    print("no input found")
                    time.sleep(2)
                    continue

                # send
                time.sleep(0.5)
                page.keyboard.press("Enter")
                
                # wait
                time.sleep(30)

                # get answer
                ps = page.query_selector_all("p")
                if ps:
                    # check last few paragraphs
                    for k in range(1, 10):
                        if len(ps) >= k:
                            t = ps[-k].inner_text().strip()
                            if t and t != q:
                                ans = t
                                break
                
                if not ans:
                    # fallback
                    box = page.query_selector_all(".message-content")
                    if box:
                        ans = box[-1].inner_text().strip()

            except Exception as e:
                print("error", e)
                ans = "error"

            # save
            with open(save_path, "a", encoding='utf-8-sig', newline='') as f:
                writer = csv.writer(f)
                if i == 0 and not os.path.isfile(save_path):
                    writer.writerow(["Dimension", "Question", "Ground_Truth", "Model_Answer"])
                writer.writerow([row.get('Dimension',''), q, row.get('Ground_Truth',''), ans])

            print("saved")
            time.sleep(3)

if __name__ == "__main__":
    main()