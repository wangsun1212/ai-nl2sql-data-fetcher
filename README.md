\# AI Agent NL2SQL 数据分析平台

> 基于Python+Streamlit+SQLite实现的自然语言转SQL自动取数分析工具，面向业务人员，无需掌握SQL即可完成数据查询、指标统计、可视化与报表导出。



\## ✨ 项目功能

\- ✅ 自然语言解析：中文一句话自动识别筛选条件，生成可执行SQL

\- ✅ 多类型查询：明细筛选、范围条件查询（大于/小于）

\- ✅ 聚合统计：支持求和、平均值、计数等指标计算

\- ✅ 可视化展示：自动生成柱状图、饼图，直观展示数据分布

\- ✅ 报表导出：查询结果一键导出Excel文件，自动成表

\- ✅ 安全防护：内置高危关键词黑名单，拦截DROP/DELETE等危险操作，防止误删与SQL注入



\## 🛠️ 技术栈

Python | Streamlit | SQLite | Pandas | Plotly | SQLAlchemy



\## 📸 演示截图

\### 1. 多地区明细查询（分段）

!\[明细查询片段1](demo1\_1.png)

!\[明细查询片段2](demo1\_2.png)

!\[明细查询片段3](demo1\_3.png)



\### 2. 条件筛选：金额大于100的商品（分段）

!\[大于100片段1](demo2\_1.png)

!\[大于100片段2](demo2\_2.png)

!\[大于100片段3](demo2\_3.png)



\### 3. 聚合指标求和

!\[聚合指标求和](demo3.png)



\### 4. 高危SQL拦截校验

!\[高危SQL拦截校验](demo4.png)



\## 📦 运行方式

1\. 安装依赖

```bash

pip install streamlit pandas plotly sqlalchemy openpyxl

