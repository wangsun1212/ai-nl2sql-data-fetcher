import streamlit as st
import pandas as pd
from sqlalchemy import create_engine, text
import sqlite3
from io import BytesIO
import re
import plotly.express as px

DB_PATH = "sales_demo.db"
# 高危关键词黑名单
DANGER_KEYWORDS = ["drop", "delete", "alter", "truncate"]

def check_danger(input_text: str) -> bool:
    lower_text = input_text.lower()
    for word in DANGER_KEYWORDS:
        if word in lower_text:
            return True
    return False

def parse_requirement(req_text: str):
    base_sql = "SELECT * FROM sales"
    where_list = []
    req = req_text.lower()

    region_map = {"河南":"河南","山东":"山东","江苏":"江苏","浙江":"浙江"}
    for kw, val in region_map.items():
        if kw in req_text:
            where_list.append(f"region = '{val}'")

    gt_match = re.search(r"大于(\d+\.?\d*)", req)
    if gt_match:
        num = gt_match.group(1)
        where_list.append(f"amount > {num}")

    lt_match = re.search(r"小于(\d+\.?\d*)", req)
    if lt_match:
        num = lt_match.group(1)
        where_list.append(f"amount < {num}")

    date_match = re.search(r"(\d{4}-\d{2}-\d{2})", req_text)
    if date_match:
        dt = date_match.group(1)
        where_list.append(f"sale_date = '{dt}'")

    goods_list = ["纯棉T恤","运动长裤","休闲卫衣","帆布包","运动鞋","棒球帽","针织外套","袜子套装"]
    for g in goods_list:
        if g in req_text:
            where_list.append(f"name = '{g}'")

    agg_sql = None
    if "总销售额" in req_text or "总和" in req_text:
        agg_sql = "SELECT SUM(amount) as 总销售额 FROM sales"
    elif "平均" in req_text or "均价" in req_text:
        agg_sql = "SELECT AVG(amount) as 平均价格 FROM sales"
    elif "多少条" in req_text or "数量" in req_text:
        agg_sql = "SELECT COUNT(*) as 订单数量 FROM sales"

    if agg_sql:
        if where_list:
            agg_sql += " WHERE " + " AND ".join(where_list)
        return {
            "thought": f"用户需求：{req_text}，需要聚合计算，生成聚合SQL",
            "sql": agg_sql,
            "is_agg": True
        }

    if where_list:
        final_sql = base_sql + " WHERE " + " AND ".join(where_list)
    else:
        final_sql = base_sql
    return {
        "thought": f"用户需求：{req_text}，解析筛选条件，生成查询SQL",
        "sql": final_sql,
        "is_agg": False
    }

def init_database():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("DROP TABLE IF EXISTS sales")
    cur.execute("""
    CREATE TABLE sales (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        amount REAL,
        sale_date TEXT,
        region TEXT
    )
    """)
    data = [
        ("纯棉T恤", 79.9, "2026-10-01", "河南"),
        ("运动长裤", 129.0, "2026-10-01", "山东"),
        ("休闲卫衣", 159.0, "2026-10-02", "河南"),
        ("帆布包", 49.9, "2026-10-02", "江苏"),
        ("运动鞋", 299.0, "2026-10-03", "浙江"),
        ("棒球帽", 39.0, "2026-10-03", "河南"),
        ("针织外套", 229.0, "2026-10-04", "山东"),
        ("袜子套装", 29.9, "2026-10-04", "江苏")
    ]
    cur.executemany("INSERT INTO sales(name, amount, sale_date, region) VALUES (?,?,?,?)", data)
    conn.commit()
    conn.close()

def run_query(sql: str):
    engine = create_engine(f"sqlite:///{DB_PATH}")
    with engine.connect() as c:
        res = c.execute(text(sql))
        df = pd.DataFrame(res.fetchall(), columns=res.keys())
    return df

def export_excel(df):
    buf = BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as w:
        df.to_excel(w, index=False, sheet_name="查询结果")
    buf.seek(0)
    return buf

st.set_page_config(page_title="AI Agent NL2SQL数据分析平台", layout="wide")
st.title("🤖 AI Agent NL2SQL 数据分析平台")
st.caption("自然语言提问 → Agent自动生成SQL → 数据查询/聚合统计 → 可视化图表 + Excel导出")

if "db_ok" not in st.session_state:
    init_database()
    st.session_state["db_ok"] = True

user_input = st.text_area("📝 输入你的业务查询需求", placeholder="示例：\n1. 查询河南地区所有销售记录\n2. 查询金额大于100的商品\n3. 河南地区的总销售额\n4. drop table sales")
btn = st.button("开始查询")

if btn and user_input.strip():
    # 第一层：输入文本高危检测
    if check_danger(user_input):
        st.error("⚠️ 检测到高危SQL语句，禁止执行！")
    else:
        res = parse_requirement(user_input)
        st.subheader("🧠 Agent思考记录")
        st.write(res["thought"])
        st.subheader("📄 生成SQL语句")
        st.code(res["sql"], language="sql")

        # 第二层：对生成出来的SQL二次校验
        if check_danger(res["sql"]):
            st.error("⚠️ 检测到高危SQL语句，禁止执行！")
        else:
            df = run_query(res["sql"])
            st.subheader("📊 查询结果")
            st.dataframe(df)
            excel_file = export_excel(df)
            st.download_button("📥 下载Excel报表", excel_file, file_name="查询结果.xlsx")

            if not res["is_agg"] and len(df) > 0:
                st.subheader("📈 数据可视化")
                fig1 = px.bar(df, x="name", y="amount", color="region", title="商品销售金额分布")
                st.plotly_chart(fig1, use_container_width=True)
                fig2 = px.pie(df, values="amount", names="region", title="各地区销售额占比")
                st.plotly_chart(fig2, use_container_width=True)
