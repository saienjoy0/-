import pandas as pd
from playwright.sync_api import sync_playwright
import time
import csv
import os

# 21952078 TAKEDA REIU
# Diwen script

csv_path = "extracted_evaluation_data_zh(2).csv"
save_path = r"C:\Users\81807\Desktop\result_diwen.csv"
target_url = "https://chatai.tydic.com/chat/"

def main():
    print("start diwen process...")

    # read csv
    try:
        df = pd.read_csv(csv_path, encoding='utf-8')
    except:
        df = pd.read_csv(csv_path, encoding='gb18030')

    # check processed
    start_idx = 0
    if os.path.isfile(save_path):
        try:
            temp = pd.read_csv(save_path, encoding='utf-8-sig')
            start_idx = len(temp)
        except:
            pass
    
    print("starting from index:", start_idx)

    with sync_playwright() as p:
        try:
            browser = p.chromium.connect_over_cdp("http://localhost:9222")
            context = browser.contexts[0]
            
            if len(context.pages) > 0:
                page = context.pages[0]
            else:
                page = context.new_page()
                page.goto(target_url)
            
            print("browser connected")

            if "tydic.com" not in page.url:
                print("warning: url might be wrong")
                time.sleep(2)

        except Exception as e:
            print("connection error", e)
            return

        for i in range(start_idx, len(df)):
            row = df.iloc[i]
            q = str(row.get('Question', ''))
            
            print(i, q[:10])
            ans = ""

            try:
                # input
                sel = ".n-input__textarea-el"
                try:
                    page.click(sel)
                    page.fill(sel, "")
                    time.sleep(0.1)
                    page.fill(sel, q)
                except:
                    page.fill("textarea[placeholder*='请输入问题']", q)
                
                time.sleep(1)

                # click send
                clicked = False
                
                # try svg path
                svg = page.query_selector("path[d^='M1.946 9.316']")
                if svg:
                    try:
                        svg.click()
                        clicked = True
                    except:
                        try:
                            svg.xpath("..").click()
                            clicked = True
                        except:
                            pass
                
                if not clicked:
                    # fallback buttons
                    btns = page.query_selector_all(".n-button--primary")
                    if not btns:
                        btns = page.query_selector_all("div[role='button']")
                    
                    if btns:
                        btns[-1].click()
                        clicked = True

                if not clicked:
                    page.press(sel, "Enter")

                # wait
                time.sleep(30)

                # get answer
                ps = page.query_selector_all("p")
                if ps:
                    for k in range(1, 10):
                        if len(ps) >= k:
                            t = ps[-k].inner_text().strip()
                            if t and t != q and len(t) > 1:
                                ans = t
                                break
                
                if not ans:
                    # fallback
                    box = page.query_selector_all(".markdown-body")
                    if box:
                        ans = box[-1].inner_text().strip()

                if not ans:
                    ans = "failed"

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