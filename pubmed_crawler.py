import time
import random
import csv
import os
import urllib.parse
import traceback

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager


# ================= 浏览器 =================
def create_driver(headless=False):
    chrome_options = Options()
    if headless:
        chrome_options.add_argument("--headless=new")
        chrome_options.add_argument("--window-size=1920,1080")
        chrome_options.add_argument("--disable-gpu")

    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_argument("--start-maximized")
    chrome_options.add_argument("--disable-infobars")
    chrome_options.add_argument("--disable-extensions")

    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)

    driver.execute_cdp_cmd(
        "Page.addScriptToEvaluateOnNewDocument",
        {"source": "Object.defineProperty(navigator,'webdriver',{get:()=>undefined})"},
    )
    return driver


# ================= 期刊信息 =================
def get_impact_factor(driver, journal_name):
    info = {"MI": "N/A", "H指数": "N/A", "影响指数": "N/A", "年文章数": "N/A"}
    if not journal_name:
        return info

    try:
        encoded = urllib.parse.quote(journal_name)
        url = f"https://www.medsci.cn/sci/index.do?fullname={encoded}&page=1&type=sci"
        driver.get(url)

        wait = WebDriverWait(driver, 10)
        p = wait.until(
            EC.presence_of_element_located(
                (By.XPATH, '//p[contains(@class,"info-li")]')
            )
        )
        for span in p.find_elements(By.TAG_NAME, "span"):
            if "：" in span.text:
                k, v = span.text.split("：", 1)
                if k.strip() in info:
                    info[k.strip()] = v.strip()
    except:
        pass

    return info


# ================= 文章解析 =================
def parse_article(driver, driver_if, fields):
    data = {}

    def safe(find_func):
        try:
            return find_func()
        except:
            return "N/A"

    if fields["Title"]:
        data["Title"] = safe(
            lambda: driver.find_element(
                By.XPATH, '//*[@id="full-view-heading"]/h1'
            ).text
        )

    if fields["Authors"]:
        data["Authors"] = safe(
            lambda: "; ".join(
                a.text.strip()
                for a in driver.find_elements(
                    By.CSS_SELECTOR, "div.authors-list a.full-name"
                )
            )
        )

    if fields["Journal"]:
        journal = safe(
            lambda: driver.find_element(
                By.ID, "full-view-journal-trigger"
            ).text.strip()
        )
        data["Journal"] = journal
    else:
        journal = None

    if fields["Publish_date"]:
        data["Publish_date"] = safe(
            lambda: driver.find_element(By.CSS_SELECTOR, "span.cit").text.strip()
        )

    if fields["Abstract"]:
        data["Abstract"] = safe(
            lambda: driver.find_element(By.ID, "eng-abstract").text.strip()
        )

    if fields["Keywords"]:
        data["Keywords"] = safe(
            lambda: driver.find_element(
                By.XPATH,
                '//strong[normalize-space(text())="Keywords:"]/parent::p',
            )
            .text.replace("Keywords:", "")
            .strip()
        )

    if any(
        fields[k]
        for k in ["Impact_Factor", "MI", "H指数", "年文章数"]
    ):
        info = get_impact_factor(driver_if, journal)
        if fields["Impact_Factor"]:
            data["Impact_Factor"] = info["影响指数"]
        if fields["MI"]:
            data["MI"] = info["MI"]
        if fields["H指数"]:
            data["H指数"] = info["H指数"]
        if fields["年文章数"]:
            data["年文章数"] = info["年文章数"]

    return data


# ================= 总文章数 =================
def get_total_articles(driver):
    try:
        text = driver.find_element(
            By.XPATH, '//span[@class="count"]'
        ).text  # "2 of 50"
        return int(text.split("of")[1].strip())
    except:
        return None


# ================= CSV =================
def save_csv(rows, path):
    if not rows:
        return

    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


# ================= 主入口 =================
def crawl_pubmed(
    keyword,
    out_dir,
    fields,
    headless=False,
    progress_callback=None,
    log_callback=None,
):
    def log(msg):
        if log_callback:
            log_callback(msg)

    driver = create_driver(headless)
    driver_if = create_driver(headless)

    try:
        url = f"https://pubmed.ncbi.nlm.nih.gov/?term={keyword}"
        driver.get(url)
        time.sleep(2)

        first = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable(
                (
                    By.XPATH,
                    '//*[@id="search-results"]/section/div[2]/div/article[1]/div[2]/div[1]/a',
                )
            )
        )
        first.click()

        total = get_total_articles(driver)

        if progress_callback and total:
            progress_callback(0, total)

        results = []

        for i in range(total or 999999):
            time.sleep(random.uniform(1.5, 3))

            data = parse_article(driver, driver_if, fields)
            results.append(data)

            log(f"[{i+1}] {data.get('Title','')}")

            if progress_callback and total:
                progress_callback(i + 1, total)

            try:
                next_btn = WebDriverWait(driver, 10).until(
                    EC.element_to_be_clickable(
                        (
                            By.XPATH,
                            '//div[contains(@class,"next") and contains(@class,"visible")]//a',
                        )
                    )
                )
                next_btn.click()
            except:
                break

        os.makedirs(out_dir, exist_ok=True)
        save_csv(results, os.path.join(out_dir, "pubmed_results.csv"))

    except Exception:
        log(traceback.format_exc())
    finally:
        driver.quit()
        driver_if.quit()
