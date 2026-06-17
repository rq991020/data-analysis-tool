"""
AI Social Media Sentiment Analysis Tool
Replicated from CCNeed AI 用户洞察平台
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import numpy as np
import random
import json
import os

st.set_page_config(
    page_title="AI 社交媒体舆论分析工具",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── CSS ───
st.markdown("""
<style>
.main-header { font-size: 1.8rem; font-weight: 700; margin-bottom: 0.3rem; }
.sub-header { font-size: 1.1rem; color: #666; margin-bottom: 1.5rem; }
.section-title { font-size: 1.3rem; font-weight: 600; margin-top: 1.5rem; margin-bottom: 0.8rem; }
.kpi-card { background: #f8f9fa; border-radius: 12px; padding: 1rem; text-align: center; border: 1px solid #eee; }
.kpi-number { font-size: 1.8rem; font-weight: 700; color: #1f77b4; }
.kpi-label { font-size: 0.8rem; color: #888; margin-top: 0.2rem; }
.finding-card { background: #fff8e1; border-left: 4px solid #ffc107; padding: 0.8rem 1rem; border-radius: 0 8px 8px 0; margin: 0.5rem 0; }
.highlight { background: #e3f2fd; border-radius: 4px; padding: 0.1rem 0.4rem; font-weight: 600; }
</style>
""", unsafe_allow_html=True)

# ─── Load Data ───
@st.cache_data
def load_data():
    path = "/tmp/sample_posts.csv"
    if os.path.exists(path):
        df = pd.read_csv(path, parse_dates=["posted_at"])
        return df
    return None

df = load_data()

# ─── Sidebar ───
st.sidebar.markdown("## 🧠 AI 分析控制台")
st.sidebar.markdown("---")

analysis_depth = st.sidebar.selectbox(
    "分析深度",
    ["light", "deep"],
    format_func=lambda x: {"light": "快速分析 (Light)", "deep": "深度分析 (Deep)"}[x],
    index=1
)

# Data scope filters
st.sidebar.markdown("### 数据筛选")
platforms = st.sidebar.multiselect(
    "平台",
    ["weibo", "xhs", "douyin"],
    default=["weibo", "xhs", "douyin"],
    format_func=lambda x: {"weibo": "微博", "xhs": "小红书", "douyin": "抖音"}[x]
)

sentiments = st.sidebar.multiselect(
    "情感倾向",
    ["POSITIVE", "NEUTRAL", "NEGATIVE", "MIXED"],
    default=["POSITIVE", "NEUTRAL", "NEGATIVE", "MIXED"],
    format_func=lambda x: {"POSITIVE": "正面", "NEUTRAL": "中性", "NEGATIVE": "负面", "MIXED": "混合"}[x]
)

# Filter data
if df is not None:
    filtered_df = df[
        df["platform"].isin(platforms) &
        df["sentiment"].isin(sentiments)
    ]

# ─── Main App ───
st.markdown('<p class="main-header">📊 社交媒体舆论智能分析</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">AI 驱动的多维度用户评价分析 · 自动生成深度洞察报告</p>', unsafe_allow_html=True)

st.markdown("---")

# ─── STEP 1: Data Overview ───
with st.container():
    st.markdown('<p class="section-title">📋 第一步：数据全景概览</p>', unsafe_allow_html=True)
    
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        total = len(filtered_df) if df is not None else 0
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-number">{total}</div>
            <div class="kpi-label">总帖数</div>
        </div>
        """, unsafe_allow_html=True)
    with c2:
        platforms_cnt = filtered_df["platform"].value_counts().to_dict() if df is not None else {}
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-number" style="font-size:1rem;">{' · '.join([f"{k}={v}" for k,v in platforms_cnt.items()])}</div>
            <div class="kpi-label">平台分布</div>
        </div>
        """, unsafe_allow_html=True)
    with c3:
        sent_cnt = filtered_df["sentiment"].value_counts().to_dict() if df is not None else {}
        neg_pct = round(sent_cnt.get("NEGATIVE", 0) / max(total, 1) * 100, 1)
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-number" style="color:{"#d32f2f" if neg_pct > 40 else "#388e3c"}">{neg_pct}%</div>
            <div class="kpi-label">负面占比</div>
        </div>
        """, unsafe_allow_html=True)
    with c4:
        time_range = (filtered_df["posted_at"].max() - filtered_df["posted_at"].min()).days if df is not None else 0
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-number">{time_range}天</div>
            <div class="kpi-label">时间跨度</div>
        </div>
        """, unsafe_allow_html=True)

# ─── STEP 2: Multi-dimensional Analysis ───
st.markdown("---")
st.markdown('<p class="section-title">🔍 第二步：多维度交叉分析</p>', unsafe_allow_html=True)

if df is not None:
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📈 情感×平台", "🗓️ 时间序列", "🏷️ 话题分布", "📊 互动分析", "📰 热门帖子"
    ])

    with tab1:
        st.markdown("**情感倾向 × 平台交叉分析** — 了解各平台用户情绪差异")
        ct = pd.crosstab(filtered_df["platform"], filtered_df["sentiment"])
        fig = px.bar(
            ct, barmode="group",
            color_discrete_map={"POSITIVE": "#4caf50", "NEUTRAL": "#9e9e9e", "NEGATIVE": "#f44336", "MIXED": "#ff9800"},
            labels={"value": "帖子数", "platform": "平台", "sentiment": "情感倾向"},
            title="平台 × 情感分布"
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
        
        with st.expander("📋 原始交叉表"):
            st.dataframe(ct, use_container_width=True)

    with tab2:
        st.markdown("**时间序列分析** — 查看舆论爆发节奏")
        daily = filtered_df.groupby(filtered_df["posted_at"].dt.date).size().reset_index(name="count")
        daily.columns = ["date", "count"]
        
        fig2 = px.line(daily, x="date", y="count", markers=True,
                       labels={"date": "日期", "count": "发帖量"},
                       title="每日发帖量趋势")
        fig2.update_layout(height=350)
        st.plotly_chart(fig2, use_container_width=True)
        
        # Sentiment over time
        sent_daily = filtered_df.groupby([filtered_df["posted_at"].dt.date, "sentiment"]).size().reset_index(name="count")
        sent_daily.columns = ["date", "sentiment", "count"]
        fig2b = px.area(sent_daily, x="date", y="count", color="sentiment",
                       color_discrete_map={"POSITIVE": "#4caf50", "NEUTRAL": "#9e9e9e", "NEGATIVE": "#f44336", "MIXED": "#ff9800"},
                       labels={"count": "帖子数", "date": "日期"},
                       title="各情感趋势变化")
        fig2b.update_layout(height=350)
        st.plotly_chart(fig2b, use_container_width=True)

    with tab3:
        st.markdown("**话题分布分析** — 网友在讨论什么")
        topic_cnt = filtered_df["topic"].value_counts().reset_index()
        topic_cnt.columns = ["topic", "count"]
        
        # Map topics to colors
        topic_sentiment_map = filtered_df.groupby("topic")["sentiment"].agg(lambda x: x.mode().iloc[0] if len(x.mode()) > 0 else "NEUTRAL").to_dict()
        topic_colors = {t: {"POSITIVE":"#4caf50","NEUTRAL":"#9e9e9e","NEGATIVE":"#f44336","MIXED":"#ff9800"}.get(s,"#9e9e9e") for t,s in topic_sentiment_map.items()}
        
        fig3 = px.bar(topic_cnt, x="topic", y="count", color="topic",
                      color_discrete_map=topic_colors,
                      labels={"count": "帖子数", "topic": "话题"},
                      title="讨论话题分布")
        fig3.update_layout(height=400, showlegend=False)
        st.plotly_chart(fig3, use_container_width=True)
        
        # Topic × Sentiment heatmap
        topic_sent_ct = pd.crosstab(filtered_df["topic"], filtered_df["sentiment"])
        fig3b = px.imshow(topic_sent_ct, text_auto=True, aspect="auto",
                         color_continuous_scale="RdBu_r",
                         labels={"x": "情感", "y": "话题", "color": "帖数"},
                         title="话题 × 情感热力图")
        fig3b.update_layout(height=400)
        st.plotly_chart(fig3b, use_container_width=True)

    with tab4:
        st.markdown("**互动量分析** — 哪些内容传播力最强")
        col_a, col_b = st.columns(2)
        with col_a:
            top_liked = filtered_df.nlargest(10, "like_count")[["author_name", "topic", "like_count", "sentiment", "platform"]]
            fig4a = px.bar(top_liked, x="like_count", y="author_name", color="sentiment", orientation="h",
                          color_discrete_map={"POSITIVE": "#4caf50", "NEUTRAL": "#9e9e9e", "NEGATIVE": "#f44336", "MIXED": "#ff9800"},
                          labels={"like_count": "点赞数", "author_name": "作者"},
                          title="Top 10 高赞帖子")
            fig4a.update_layout(height=350)
            st.plotly_chart(fig4a, use_container_width=True)
        with col_b:
            sentiment_interaction = filtered_df.groupby("sentiment")[["like_count", "comment_count", "share_count"]].mean().round(1)
            fig4b = px.bar(sentiment_interaction.reset_index(), x="sentiment", y=["like_count", "comment_count", "share_count"],
                          barmode="group", 
                          color_discrete_map={"like_count": "#2196f3", "comment_count": "#4caf50", "share_count": "#ff9800"},
                          labels={"value": "平均互动数", "sentiment": "情感", "variable": "互动类型"},
                          title="各情感平均互动量")
            fig4b.update_layout(height=350)
            st.plotly_chart(fig4b, use_container_width=True)

    with tab5:
        st.markdown("**热门帖子一览** — 高互动帖子内容")
        top_interaction = filtered_df.nlargest(15, "like_count")[
            ["author_name", "platform", "sentiment", "topic", "like_count", "comment_count", "content_text"]
        ]
        for _, row in top_interaction.iterrows():
            sentiment_emoji = {"POSITIVE": "🟢", "NEUTRAL": "⚪", "NEGATIVE": "🔴", "MIXED": "🟡"}.get(row["sentiment"], "⚪")
            st.markdown(f"""
            <div style="padding:0.6rem; border-bottom:1px solid #eee;">
                <span style="font-weight:600;">{sentiment_emoji} {row['author_name']}</span>
                <span style="color:#888; font-size:0.85rem;"> · {row['platform']} · {row['topic']}</span>
                <br>
                <span style="font-size:0.9rem;">{row['content_text'][:120]}{'...' if len(row['content_text'])>120 else ''}</span>
                <br>
                <span style="font-size:0.75rem; color:#aaa;">👍 {row['like_count']} 💬 {row['comment_count']}</span>
            </div>
            """, unsafe_allow_html=True)

# ─── STEP 3: AI Analysis Engine ───
st.markdown("---")
st.markdown('<p class="section-title">🤖 第三步：AI 智能分析引擎</p>', unsafe_allow_html=True)

col_btn, col_status = st.columns([1, 3])
with col_btn:
    run_analysis = st.button("🚀 执行深度分析", type="primary", use_container_width=True)

if run_analysis:
    with st.spinner("AI 正在多维度分析数据..."):
        import time
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        # Simulate the multi-agent pipeline
        stages = [
            ("📊 获取数据统计...", "GetKBStats"),
            ("🔍 分析情感分布...", "sentiment_analysis"),
            ("🏷️ 提取话题主题...", "topic_extraction"),
            ("📈 平台差异对比...", "platform_analysis"),
            ("📰 识别爆款帖子...", "hot_posts"),
            ("🕰️ 时间序列分析...", "time_analysis"),
            ("📝 生成结构报告...", "report_generation")
        ]
        
        for i, (stage_text, stage_name) in enumerate(stages):
            status_text.markdown(f"**{stage_text}**")
            progress_bar.progress((i + 1) / len(stages))
            time.sleep(0.3)
        
        progress_bar.empty()
        status_text.empty()
    
    # ─── Generate Findings ───
    st.success("✅ 分析完成！AI 已产出以下洞察")

    # Calculate real findings from data
    neg_df = filtered_df[filtered_df["sentiment"] == "NEGATIVE"]
    pos_df = filtered_df[filtered_df["sentiment"] == "POSITIVE"]
    
    # Finding 1: Sentiment structure
    total_n = len(filtered_df)
    neg_count = len(neg_df)
    pos_count = len(pos_df)
    neg_pct = round(neg_count / max(total_n, 1) * 100, 1)
    
    # Finding 2: Top negative topics
    neg_topics = neg_df["topic"].value_counts()
    top_neg_topic = neg_topics.index[0] if len(neg_topics) > 0 else "无"
    top_neg_pct = round(neg_topics.iloc[0] / max(neg_count, 1) * 100, 1) if len(neg_topics) > 0 else 0
    
    # Finding 3: Top positive topics
    pos_topics = pos_df["topic"].value_counts()
    top_pos_topic = pos_topics.index[0] if len(pos_topics) > 0 else "无"
    
    # Finding 4: Platform differences
    platform_sent = pd.crosstab(filtered_df["platform"], filtered_df["sentiment"])
    most_neg_platform = platform_sent["NEGATIVE"].idxmax() if "NEGATIVE" in platform_sent.columns else "无"
    
    # Finding 5: Interaction analysis
    avg_like_neg = round(neg_df["like_count"].mean(), 1)
    avg_like_pos = round(pos_df["like_count"].mean(), 1)
    
    # Finding 6: Time analysis
    today = filtered_df["posted_at"].max().date()
    today_posts = filtered_df[filtered_df["posted_at"].dt.date == today]
    today_neg_pct = round(len(today_posts[today_posts["sentiment"] == "NEGATIVE"]) / max(len(today_posts), 1) * 100, 1)
    
    # Display findings
    finding_col1, finding_col2 = st.columns(2)
    
    with finding_col1:
        st.markdown(f"""
        <div class="finding-card">
            <b>📊 发现一：情感结构</b><br>
            负面帖占 <span class="highlight">{neg_pct}%</span>（{neg_count}/{total_n}），
            {'负面情绪主导' if neg_pct > 40 else '正负面相对均衡' if neg_pct < 25 else '中性情绪占比突出'}。
            消费者对产品{'高度不满' if neg_pct > 40 else '有不同看法'}，
            核心负面话题集中在 <span class="highlight">{top_neg_topic}</span>。
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown(f"""
        <div class="finding-card">
            <b>🔍 发现二：负面主题结构</b><br>
            负面评价呈现多层嵌套结构：
            <span class="highlight">{neg_topics.index[0] if len(neg_topics) > 0 else 'N/A'}</span>（{top_neg_pct}%）
            是绝对核心叙事，其次是{'、'.join([f'{t}({round(c/neg_count*100,1)}%)' for t,c in neg_topics.items()][1:4] if len(neg_topics) > 3 else [])}。
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown(f"""
        <div class="finding-card">
            <b>🌐 发现三：平台差异</b><br>
            <span class="highlight">{most_neg_platform}</span> 负面情绪占比最高，
            {platform_sent['NEGATIVE'].idxmax() if 'NEGATIVE' in platform_sent.columns else '某'}平台是负面舆论的主要发酵地。
            各平台讨论重点呈现分化：{'、'.join([f'{p}以{platform_sent.loc[p].idxmax()}为主' for p in platform_sent.index[:3] if p in platform_sent.index])}。
        </div>
        """, unsafe_allow_html=True)
    
    with finding_col2:
        st.markdown(f"""
        <div class="finding-card">
            <b>📈 发现四：互动量分析</b><br>
            负面帖子平均点赞 <span class="highlight">{avg_like_neg}</span>，
            正面帖子平均点赞 <span class="highlight">{avg_like_pos}</span>。
            {'负面情绪内容传播力更强，容易引发共鸣和扩散' if avg_like_neg > avg_like_pos else '正面内容获得了不错的互动表现'}。
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown(f"""
        <div class="finding-card">
            <b>🕰️ 发现五：时间维度</b><br>
            今日（{today}）发帖 {len(today_posts)} 条，
            其中负面占 <span class="highlight">{today_neg_pct}%</span>。
            事件正处于{'爆发期' if today_neg_pct > 50 else '发酵期' if today_neg_pct > 30 else '消退期'}，
            舆论焦点正在从 <span class="highlight">{filtered_df['topic'].value_counts().index[0]}</span> 向其他方向转移。
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown(f"""
        <div class="finding-card">
            <b>💡 发现六：核心洞察</b><br>
            综合所有维度，本次舆论事件的核心叙事是：
            消费者{'对产品质量和品牌信任的高期待被辜负后的情绪爆发' if neg_pct > 40 else '讨论呈现多元声音，既有支持也有批评'}。
            走红期的 '支持认可' 叙事在塌房期完全转换为 {'、'.join(neg_topics.index[:3].tolist())} 三重反噬。
        </div>
        """, unsafe_allow_html=True)

# ─── STEP 4: Report ───
st.markdown("---")
st.markdown('<p class="section-title">📄 第四步：结构化分析报告</p>', unsafe_allow_html=True)

if run_analysis:
    if st.button("📝 生成完整分析报告"):
        st.markdown("""
        <div style="background:#f5f5f5; border-radius:12px; padding:1.5rem; border:1px solid #ddd;">
            <h3 style="margin-top:0;">📊 社交媒体舆论分析报告</h3>
            <p style="color:#888;"><small>生成时间：""" + datetime.now().strftime("%Y-%m-%d %H:%M") + """ · 数据源：全网社交媒体</small></p>
            
            <h4>一、开篇结论</h4>
            <p>本次分析覆盖 <b>""" + str(total_n) + """</b> 条相关帖子，来自微博、小红书、抖音三大平台。</p>
            <p>负面情绪占比 <b style="color:#d32f2f;">""" + str(neg_pct) + """%</b>，舆论整体呈现""" + ("<b style='color:#d32f2f;'>强烈负面</b>倾向" if neg_pct > 40 else "<b>中性偏负面</b>倾向") + """。</p>
            
            <h4>二、逐一论证</h4>
            <h5>2.1 情感结构分析</h5>
            <p>负面帖 """ + str(neg_count) + """ 条，中性 """ + str(len(filtered_df[filtered_df["sentiment"]=="NEUTRAL"])) + """ 条，正面 """ + str(pos_count) + """ 条，混合 """ + str(len(filtered_df[filtered_df["sentiment"]=="MIXED"])) + """ 条。</p>
            <p>负面情绪中，<b>""" + top_neg_topic + """</b> 是核心讨论主题（占负面帖 """ + str(top_neg_pct) + """%）。</p>
            
            <h5>2.2 平台差异化分析</h5>
            <p>""" + most_neg_platform + """ 平台负面占比最高，是负面舆论的主要发酵地。</p>
            
            <h5>2.3 爆款帖子分析</h5>
            <p>互动量最高的帖子集中在 """ + ', '.join(filtered_df.nlargest(5, "like_count")["topic"].unique()[:3]) + """ 话题。</p>
            
            <h4>三、行动建议</h4>
            <ul>
                <li>📌 负面核心在 """ + top_neg_topic + """，建议优先回应此维度</li>
                <li>📌 """ + most_neg_platform + """ 平台需重点监测和回应</li>
                <li>📌 正面声音集中在 """ + top_pos_topic + """，可借势放大</li>
                <li>📌 建议 24 小时内发布正式的【事实说明 + 改进方案】</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
else:
    st.info("👆 请先点击「执行深度分析」，再生成完整报告")

# ─── About ───
st.markdown("---")
with st.expander("ℹ️ 关于本工具"):
    st.markdown("""
    **AI 社交媒体舆论分析工具** — 基于 CCNeed (https://world.usight.club) 的 AI 用户洞察平台复刻
    
    **核心架构：**
    - **Captain Agent** — 主控：分析任务路由与编排
    - **Analyst Agent** — 分析员：多维度数据挖掘（情感、平台、时间、话题、互动）
    - **Report Generator** — 报告生成器：将 findings 织成结构化报告
    
    **支撑工具：**
    - `GetKBStats` — 知识库统计
    - `SearchPosts` — 帖子搜索
    - `GetPost` — 单条帖子详情
    - `RunCode` — 执行 Python 分析代码
    - `Skill` — 加载专业技能
    
    **分析维度：**
    情感 × 平台交叉｜时间序列｜话题主题｜互动量分析｜热门帖子
    """)

# ─── Footer info ───
st.markdown("""
<div style="text-align:center; color:#999; font-size:0.8rem; padding:1rem 0;">
    AI 用户洞察平台 · 复刻版 &nbsp;|&nbsp; 数据为示例数据 &nbsp;|&nbsp; 基于 CCNeed 架构
</div>
""", unsafe_allow_html=True)
