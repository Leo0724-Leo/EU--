import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import io
import os

# ─────────────────────────────────────────────
#  页面配置
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="EU 每日广告费比表",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
#  全局样式
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Syne:wght@400;600;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Syne', sans-serif;
}

/* 顶部标题区 */
.hero {
    background: linear-gradient(135deg, #0f0f0f 0%, #1a1a2e 50%, #16213e 100%);
    border-radius: 16px;
    padding: 2.5rem 3rem;
    margin-bottom: 2rem;
    border: 1px solid #2a2a4a;
    position: relative;
    overflow: hidden;
}
.hero::before {
    content: '';
    position: absolute;
    top: -50%;
    right: -10%;
    width: 400px;
    height: 400px;
    background: radial-gradient(circle, rgba(99,102,241,0.15) 0%, transparent 70%);
    pointer-events: none;
}
.hero h1 {
    font-size: 2.4rem;
    font-weight: 800;
    color: #ffffff;
    margin: 0 0 0.4rem 0;
    letter-spacing: -0.03em;
    line-height: 1.1;
}
.hero p {
    color: #8b8bb0;
    font-size: 1rem;
    margin: 0;
    font-family: 'DM Mono', monospace;
}
.hero .badge {
    display: inline-block;
    background: rgba(99,102,241,0.2);
    border: 1px solid rgba(99,102,241,0.4);
    color: #a5b4fc;
    font-size: 0.7rem;
    font-family: 'DM Mono', monospace;
    padding: 0.2rem 0.7rem;
    border-radius: 999px;
    margin-bottom: 1rem;
    letter-spacing: 0.1em;
    text-transform: uppercase;
}

/* KPI 卡片 */
.kpi-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 1rem;
    margin-bottom: 2rem;
}
.kpi-card {
    background: #111827;
    border: 1px solid #1f2937;
    border-radius: 12px;
    padding: 1.4rem 1.6rem;
    transition: border-color 0.2s;
}
.kpi-card:hover { border-color: #6366f1; }
.kpi-label {
    font-size: 0.72rem;
    color: #6b7280;
    font-family: 'DM Mono', monospace;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    margin-bottom: 0.5rem;
}
.kpi-value {
    font-size: 1.9rem;
    font-weight: 800;
    color: #f9fafb;
    letter-spacing: -0.02em;
    line-height: 1;
}
.kpi-sub {
    font-size: 0.75rem;
    color: #4b5563;
    margin-top: 0.3rem;
    font-family: 'DM Mono', monospace;
}

/* 上传区 */
.upload-section {
    background: #0d1117;
    border: 1.5px dashed #2d3748;
    border-radius: 12px;
    padding: 1.5rem;
    margin-bottom: 1rem;
    transition: border-color 0.2s;
}
.upload-section:hover { border-color: #6366f1; }
.upload-title {
    font-size: 0.8rem;
    font-weight: 600;
    color: #9ca3af;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    margin-bottom: 0.8rem;
    font-family: 'DM Mono', monospace;
}

/* Tab 样式覆盖 */
.stTabs [data-baseweb="tab-list"] {
    background: #111827;
    border-radius: 10px;
    padding: 4px;
    gap: 4px;
    border: 1px solid #1f2937;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 7px;
    font-family: 'Syne', sans-serif;
    font-weight: 600;
    font-size: 0.9rem;
    color: #6b7280;
    padding: 0.5rem 1.5rem;
}
.stTabs [aria-selected="true"] {
    background: #6366f1 !important;
    color: white !important;
}

/* 数据表 */
.dataframe {
    font-family: 'DM Mono', monospace !important;
    font-size: 0.82rem !important;
}

/* 侧边栏 */
section[data-testid="stSidebar"] {
    background: #0d1117;
    border-right: 1px solid #1f2937;
}

/* 状态消息 */
.status-ok {
    background: rgba(16, 185, 129, 0.1);
    border: 1px solid rgba(16, 185, 129, 0.3);
    color: #6ee7b7;
    border-radius: 8px;
    padding: 0.7rem 1rem;
    font-family: 'DM Mono', monospace;
    font-size: 0.82rem;
}
.status-warn {
    background: rgba(245, 158, 11, 0.1);
    border: 1px solid rgba(245, 158, 11, 0.3);
    color: #fcd34d;
    border-radius: 8px;
    padding: 0.7rem 1rem;
    font-family: 'DM Mono', monospace;
    font-size: 0.82rem;
}

/* 隐藏 Streamlit 默认页脚 */
footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  常量
# ─────────────────────────────────────────────
TAX_RATE_DICT = {
    "BE": 0.21, "DE": 0.19, "NL": 0.21, "PL": 0.23, "SE": 0.25,
    "IT": 0.22, "FR": 0.20, "ES": 0.21, "UK": 0.20, "LU": 0.16,
    "RE": 0.20, "CH": 0.08, "PF": 0.20, "GB": 0.20, "AT": 0.20,
    "DK": 0.25, "CZ": 0.21, "BG": 0.20, "SI": 0.22, "GR": 0.24,
    "LT": 0.21, "IE": 0.23, "HR": 0.25, "EE": 0.20, "HU": 0.27,
    "RO": 0.19, "MT": 0.18, "CY": 0.19, "LV": 0.21, "PT": 0.23,
    "AR": 0.21, "MC": 0.20, "FI": 0.24, "SK": 0.20,
}
TARGET_COUNTRIES = ["DE", "FR", "IT", "ES"]
COUNTRY_FLAGS = {"DE": "🇩🇪", "FR": "🇫🇷", "IT": "🇮🇹", "ES": "🇪🇸"}
COUNTRY_COLORS = {"DE": "#6366f1", "FR": "#f59e0b", "IT": "#10b981", "ES": "#ef4444"}

# ─────────────────────────────────────────────
#  计算函数：Step 1 — 订单处理
# ─────────────────────────────────────────────
def process_orders(order_file) -> pd.DataFrame:
    df = pd.read_excel(order_file, sheet_name="EU-Order")

    df['purchase_datetime'] = pd.to_datetime(df['purchase-date'])
    df['Date'] = df['purchase_datetime'] + timedelta(hours=1)
    df['Date2'] = df['Date'].dt.strftime('%Y/%m/%d')
    df['国家'] = df['sales-channel'].str[-2:].str.upper()
    df['税率'] = df['国家'].map(TAX_RATE_DICT).fillna(0)

    for col in ['item-price', 'item-promotion-discount', 'item-tax']:
        df[col] = df[col].fillna(0)

    def calc_sales(row):
        multiplier = 1 if row['item-tax'] == 0 else 1 + row['税率']
        return row['item-price'] - row['item-promotion-discount'] * multiplier

    def calc_tax_sales(row):
        if row['item-tax'] == 0:
            return row['销售额']
        return row['销售额'] / (1 + row['税率'])

    df['销售额'] = df.apply(calc_sales, axis=1)
    df['扣税后销额'] = df.apply(calc_tax_sales, axis=1)

    df_filter = df[df['国家'].isin(TARGET_COUNTRIES)].copy()
    df_summary = df_filter.groupby(['Date2', '国家'])['扣税后销额'].sum().reset_index()
    df_summary['扣税后销额'] = df_summary['扣税后销额'].round(2)
    df_summary['Date2'] = pd.to_datetime(df_summary['Date2'])
    df_summary = df_summary.sort_values(['国家', 'Date2'])
    df_summary['Date2'] = df_summary['Date2'].dt.strftime('%Y/%m/%d')
    return df_summary

# ─────────────────────────────────────────────
#  计算函数：Step 2 — 合并广告数据
# ─────────────────────────────────────────────
def clean_num(x):
    if pd.isna(x):
        return 0.0
    x = str(x).replace(',', '').replace('€', '').strip()
    return float(x) if x else 0.0

def process_ads(ad_file, df_order: pd.DataFrame) -> pd.DataFrame:
    df_ad = pd.read_excel(ad_file)
    df_ad = df_ad[df_ad['国家'].isin(TARGET_COUNTRIES)].copy()
    df_ad['日期'] = pd.to_datetime(df_ad['日期']).dt.strftime('%Y/%m/%d')
    df_ad['花费'] = df_ad['花费'].apply(clean_num)
    df_ad['广告销售额'] = df_ad['广告销售额'].apply(clean_num)

    df_ad_sum = df_ad.groupby(['日期', '国家'], as_index=False).agg(
        {'花费': 'sum', '广告销售额': 'sum'}
    ).round(2)
    df_ad_sum.rename(columns={'日期': 'Date2'}, inplace=True)

    df_final = pd.merge(df_order, df_ad_sum, on=['Date2', '国家'], how='left').fillna(0)
    df_final['Date2'] = pd.to_datetime(df_final['Date2'])
    df_final = df_final.sort_values(['国家', 'Date2'])
    df_final['花费'] = df_final['花费'].rename if False else df_final['花费']
    df_final = df_final[['Date2', '国家', '扣税后销额', '花费', '广告销售额']]
    df_final.rename(columns={'花费': '广告花费'}, inplace=True)
    # 新增计算列
    df_final['ACOS'] = (df_final['广告花费'] / df_final['广告销售额'].replace(0, float('nan'))).round(4)
    df_final['广告费比'] = (df_final['广告花费'] / df_final['扣税后销额'].replace(0, float('nan'))).round(4)
    df_final['Date2_str'] = df_final['Date2'].dt.strftime('%Y/%m/%d')
    return df_final

# ─────────────────────────────────────────────
#  生成下载用 Excel
# ─────────────────────────────────────────────
def to_excel_bytes(df: pd.DataFrame) -> bytes:
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine='openpyxl') as writer:
        for country in TARGET_COUNTRIES:
            sub = df[df['国家'] == country].copy()
            sub['Date2'] = sub['Date2'].dt.strftime('%Y/%m/%d')
            sub.drop(columns=['Date2_str'], errors='ignore').to_excel(
                writer, sheet_name=country, index=False
            )
    return buf.getvalue()

# ─────────────────────────────────────────────
#  Hero 标题
# ─────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <div class="badge">EU Ad Dashboard</div>
  <h1>每日广告费比表</h1>
  <p>DE · FR · IT · ES &nbsp;|&nbsp; 上传数据源 → 自动计算 → 可视化结果</p>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  侧边栏：文件上传
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 📁 上传数据源")
    st.markdown("每天早上上传最新两个文件，结果自动刷新。")
    st.markdown("---")

    st.markdown('<div class="upload-title">Step 1 · 订单数据</div>', unsafe_allow_html=True)
    order_file = st.file_uploader(
        "数据源.xlsx（Sheet: EU-Order）",
        type=["xlsx"],
        key="order",
        help="包含 purchase-date、sales-channel、item-price 等字段"
    )

    st.markdown("---")
    st.markdown('<div class="upload-title">Step 2 · 广告数据</div>', unsafe_allow_html=True)
    ad_file = st.file_uploader(
        "EU-广告.xlsx",
        type=["xlsx"],
        key="ad",
        help="包含 日期、国家、花费、广告销售额 字段"
    )

    st.markdown("---")
    run_btn = st.button("⚡ 开始计算", use_container_width=True, type="primary")

    st.markdown("---")
    st.markdown("""
    <div style='font-size:0.72rem;color:#4b5563;font-family:DM Mono,monospace;line-height:1.8'>
    字段说明<br>
    · 扣税后销额：剔除税后实收<br>
    · 广告花费：各国当日花费<br>
    · 广告销售额：广告带来销售<br>
    · ACOS：花费/广告销售额<br>
    · 广告费比：花费/扣税后销额
    </div>
    """, unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  主逻辑
# ─────────────────────────────────────────────
if run_btn:
    if not order_file:
        st.error("⚠️ 请先上传订单数据（数据源.xlsx）")
    elif not ad_file:
        st.error("⚠️ 请先上传广告数据（EU-广告.xlsx）")
    else:
        with st.spinner("计算中，请稍候…"):
            try:
                df_order = process_orders(order_file)
                df_final = process_ads(ad_file, df_order)
                st.session_state['df_final'] = df_final
                st.session_state['computed'] = True
            except Exception as e:
                st.error(f"计算出错：{e}")
                st.session_state['computed'] = False

# ─────────────────────────────────────────────
#  展示结果
# ─────────────────────────────────────────────
if st.session_state.get('computed'):
    df = st.session_state['df_final']

    # ── 全局 KPI ──────────────────────────────
    total_sales = df['扣税后销额'].sum()
    total_ad_cost = df['广告花费'].sum()
    total_ad_sales = df['广告销售额'].sum()
    overall_acos = total_ad_cost / total_ad_sales if total_ad_sales > 0 else 0
    overall_ratio = total_ad_cost / total_sales if total_sales > 0 else 0
    date_range = f"{df['Date2'].min().strftime('%m/%d')} – {df['Date2'].max().strftime('%m/%d')}"

    st.markdown(f"""
    <div class="kpi-grid">
      <div class="kpi-card">
        <div class="kpi-label">扣税后总销额</div>
        <div class="kpi-value">€{total_sales:,.0f}</div>
        <div class="kpi-sub">{date_range}</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">广告总花费</div>
        <div class="kpi-value">€{total_ad_cost:,.0f}</div>
        <div class="kpi-sub">DE · FR · IT · ES</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">整体广告费比</div>
        <div class="kpi-value">{overall_ratio:.1%}</div>
        <div class="kpi-sub">ACOS {overall_acos:.1%}</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # ── 下载按钮 ────────────────────────────
    col_dl, col_tip = st.columns([1, 3])
    with col_dl:
        yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
        st.download_button(
            label="📥 下载结果 Excel",
            data=to_excel_bytes(df),
            file_name=f"{yesterday}每日广告费比表.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )
    with col_tip:
        st.markdown(f"""
        <div class="status-ok">✅ 计算完成 · 数据区间 {date_range} · 共 {len(df)} 条记录（4国合计）</div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── 四国 Tabs ────────────────────────────
    tabs = st.tabs([f"{COUNTRY_FLAGS[c]} {c}" for c in TARGET_COUNTRIES])

    for i, country in enumerate(TARGET_COUNTRIES):
        with tabs[i]:
            sub = df[df['国家'] == country].copy()

            if sub.empty:
                st.warning(f"{country} 暂无数据")
                continue

            # 国家小 KPI
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("扣税后销额", f"€{sub['扣税后销额'].sum():,.0f}")
            c2.metric("广告花费", f"€{sub['广告花费'].sum():,.0f}")
            c3.metric("广告销售额", f"€{sub['广告销售额'].sum():,.0f}")
            ad_ratio = sub['广告花费'].sum() / sub['扣税后销额'].sum() if sub['扣税后销额'].sum() > 0 else 0
            c4.metric("广告费比", f"{ad_ratio:.1%}")

            st.markdown("<br>", unsafe_allow_html=True)

            # 折线图
            color = COUNTRY_COLORS[country]
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=sub['Date2'], y=sub['扣税后销额'],
                name='扣税后销额', mode='lines+markers',
                line=dict(color=color, width=2.5),
                marker=dict(size=6, color=color),
                fill='tozeroy',
                fillcolor=f"rgba{tuple(int(color.lstrip('#')[i:i+2], 16) for i in (0,2,4)) + (0.08,)}",
            ))
            fig.add_trace(go.Scatter(
                x=sub['Date2'], y=sub['广告花费'],
                name='广告花费', mode='lines+markers',
                line=dict(color='#f59e0b', width=2, dash='dot'),
                marker=dict(size=5, color='#f59e0b'),
            ))
            fig.add_trace(go.Scatter(
                x=sub['Date2'], y=sub['广告销售额'],
                name='广告销售额', mode='lines+markers',
                line=dict(color='#10b981', width=2, dash='dash'),
                marker=dict(size=5, color='#10b981'),
            ))
            fig.update_layout(
                height=320,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(family='DM Mono', color='#9ca3af', size=11),
                legend=dict(
                    orientation='h', yanchor='bottom', y=1.02,
                    xanchor='right', x=1,
                    bgcolor='rgba(0,0,0,0)',
                    font=dict(size=11)
                ),
                xaxis=dict(
                    showgrid=False, tickfont=dict(size=10),
                    tickangle=-30, linecolor='#1f2937',
                ),
                yaxis=dict(
                    showgrid=True, gridcolor='#1f2937',
                    tickprefix='€', tickfont=dict(size=10),
                    zeroline=False,
                ),
                margin=dict(l=10, r=10, t=30, b=10),
                hovermode='x unified',
            )
            st.plotly_chart(fig, use_container_width=True)

            # 广告费比柱状图
            fig2 = go.Figure()
            fig2.add_trace(go.Bar(
                x=sub['Date2'], y=sub['广告费比'],
                name='广告费比',
                marker_color=color,
                opacity=0.85,
            ))
            fig2.add_trace(go.Scatter(
                x=sub['Date2'], y=sub['ACOS'],
                name='ACOS', mode='lines+markers',
                line=dict(color='#a78bfa', width=2),
                marker=dict(size=5),
            ))
            fig2.update_layout(
                height=220,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(family='DM Mono', color='#9ca3af', size=11),
                legend=dict(
                    orientation='h', yanchor='bottom', y=1.02,
                    xanchor='right', x=1, bgcolor='rgba(0,0,0,0)',
                ),
                xaxis=dict(showgrid=False, tickfont=dict(size=10), tickangle=-30, linecolor='#1f2937'),
                yaxis=dict(showgrid=True, gridcolor='#1f2937', tickformat='.1%', tickfont=dict(size=10), zeroline=False),
                margin=dict(l=10, r=10, t=30, b=10),
                hovermode='x unified',
            )
            st.plotly_chart(fig2, use_container_width=True)

            # 明细表
            display = sub[['Date2_str', '扣税后销额', '广告花费', '广告销售额', 'ACOS', '广告费比']].copy()
            display.columns = ['日期', '扣税后销额(€)', '广告花费(€)', '广告销售额(€)', 'ACOS', '广告费比']
            display['ACOS'] = display['ACOS'].apply(lambda x: f"{x:.1%}" if pd.notna(x) else '-')
            display['广告费比'] = display['广告费比'].apply(lambda x: f"{x:.1%}" if pd.notna(x) else '-')
            st.dataframe(
                display,
                use_container_width=True,
                hide_index=True,
                height=min(400, 40 + len(display) * 35),
            )

else:
    # 引导状态
    st.markdown("""
    <div style="
        text-align:center;
        padding: 5rem 2rem;
        color: #374151;
        border: 1px dashed #1f2937;
        border-radius: 16px;
        background: #0d1117;
    ">
        <div style="font-size:3rem;margin-bottom:1rem">📂</div>
        <div style="font-family:'Syne',sans-serif;font-size:1.2rem;font-weight:600;color:#6b7280;margin-bottom:0.5rem">
            在左侧上传两个数据文件
        </div>
        <div style="font-family:'DM Mono',monospace;font-size:0.8rem;color:#374151">
            数据源.xlsx &nbsp;+&nbsp; EU-广告.xlsx &nbsp;→&nbsp; 点击「开始计算」
        </div>
    </div>
    """, unsafe_allow_html=True)
