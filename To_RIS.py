import pandas as pd
import re

# ========= 配置区 =========
EXCEL_FILE = "pubmed_results.csv"
OUTPUT_RIS = "references.ris"
REFERENCE_TYPE = "JOUR"   # 期刊论文
# =========================


def parse_publish_date(text):
    """
    从类似：
    2025 Jul 9;125(13):6309-6365.
    中解析 Year / Volume / Issue / Pages
    """
    year = volume = issue = start_page = end_page = ""

    if isinstance(text, str):
        # 年份
        year_match = re.search(r"(19|20)\d{2}", text)
        if year_match:
            year = year_match.group()

        # 卷(期)
        vol_issue_match = re.search(r"(\d+)\s*\((\d+)\)", text)
        if vol_issue_match:
            volume, issue = vol_issue_match.groups()

        # 页码
        page_match = re.search(r":(\d+)-(\d+)", text)
        if page_match:
            start_page, end_page = page_match.groups()

    return year, volume, issue, start_page, end_page


def format_authors(author_text):
    """
    将：
    Qi Sun; Hanping Wang; Juan Xie
    转换为：
    AU  - Sun, Qi
    AU  - Wang, Hanping
    """
    authors = []
    if isinstance(author_text, str):
        for a in author_text.split(";"):
            a = a.strip()
            if not a:
                continue
            parts = a.split()
            if len(parts) >= 2:
                last = parts[-1]
                first = " ".join(parts[:-1])
                authors.append(f"{last}, {first}")
            else:
                authors.append(a)
    return authors


def main():
    df = pd.read_csv(EXCEL_FILE)

    with open(OUTPUT_RIS, "w", encoding="utf-8") as f:
        for _, row in df.iterrows():

            f.write(f"TY  - {REFERENCE_TYPE}\n")

            # Title
            if pd.notna(row.get("Title")):
                f.write(f"TI  - {row['Title']}\n")

            # Authors
            for author in format_authors(row.get("Authors")):
                f.write(f"AU  - {author}\n")

            # Journal
            if pd.notna(row.get("Journal")):
                f.write(f"JO  - {row['Journal']}\n")

            # Publish_date
            year, volume, issue, sp, ep = parse_publish_date(row.get("Publish_date"))
            if year:
                f.write(f"PY  - {year}\n")
            if volume:
                f.write(f"VL  - {volume}\n")
            if issue:
                f.write(f"IS  - {issue}\n")
            if sp:
                f.write(f"SP  - {sp}\n")
            if ep:
                f.write(f"EP  - {ep}\n")

            # Abstract
            if pd.notna(row.get("Abstract")):
                f.write(f"AB  - {row['Abstract']}\n")

            # Keywords
            if pd.notna(row.get("Keywords")):
                f.write(f"KW  - {row['Keywords']}\n")

            # 自定义信息 → Notes 字段
            if pd.notna(row.get("Impact_Factor")):
                f.write(f"N1  - Impact Factor: {row['Impact_Factor']}\n")
            if pd.notna(row.get("MI")):
                f.write(f"N2  - MI: {row['MI']}\n")
            if pd.notna(row.get("H指数")):
                f.write(f"N3  - H指数: {row['H指数']}\n")
            if pd.notna(row.get("年文章数")):
                f.write(f"N4  - 年文章数: {row['年文章数']}\n")

            f.write("ER  -\n\n")

    print(f"RIS 文件已生成：{OUTPUT_RIS}")


if __name__ == "__main__":
    main()
