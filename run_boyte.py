import pandas as pd
from playwright.sync_api import sync_playwright
import time
import csv
import os

# 21952078 TAKEDA REIU
# boyte script

csv_path = "extracted_evaluation_data_zh(2).csv"
save_path = r"C:\Users\81807\Desktop\result_boyte.csv"
target_url = "https://ai-chat.poi-t.cn/"

def main():
    print("start boyte...")

    try:
        df = pd.read_csv(csv_path, encoding='utf-8')
    except:
        df = pd.read_csv(csv_path, encoding='gb18030')

    start_idx = 0
    if os.path.isfile(save_path):
        try:
            temp = pd.read_csv(save_path, encoding='utf-8-sig')
            start_idx = len(temp)
        except:
            pass
    
    print("idx:", start_idx)

    with sync_playwright() as p:
        try:
            browser = p.chromium.connect_over_cdp("http://localhost:9222")
            context = browser.contexts[0]
            page = context.new_page()
            print("connected")
        except:
            print("browser error")
            return

        try:
            page.goto(target_url)
            time.sleep(5)

            for i in range(start_idx, len(df)):
                row = df.iloc[i]
                q = str(row.get('Question', ''))
                
                print(i, q[:10])
                ans = ""

                try:
                    # input
                    sel = "textarea[placeholder='请输入问题...']"
                    try:
                        page.click(sel)
                        page.fill(sel, "")
                        time.sleep(0.5)
                        page.fill(sel, q)
                    except:
                        page.fill(".el-textarea__inner", q)

                    time.sleep(1)

                    # send
                    sent = False
                    # try various element ui buttons
                    btns = [
                        ".el-icon-position",
                        ".el-icon-s-promotion", 
                        ".el-button--primary", 
                        "button.el-button"
                    ]

                    for b in btns:
                        el = page.query_selector(f"{b}:visible")
                        if el:
                            el.click()
                            sent = True
                            break
                    
                    if not sent:
                        page.press(sel, "Enter")

                    # wait
                    time.sleep(8)

                    # get ans
                    ps = page.query_selector_all("p")
                    got = False
                    if ps:
                        for k in range(1, 6):
                            if len(ps) >= k:
                                t = ps[-k].inner_text().strip()
                                if t and t != q:
                                    ans = t
                                    got = True
                                    break
                    
                    if not got:
                        box = page.query_selector_all(".markdown-body")
                        if not box:
                            box = page.query_selector_all(".content")
                        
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

        except Exception as e:
            print("fatal error", e)

if __name__ == "__main__":
    main()