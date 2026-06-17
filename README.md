# AI 社交媒体舆论分析工具 (CCNeed 复刻版)

基于 [CCNeed AI 用户洞察平台](https://world.usight.club) 的 "鹅腿阿姨" 舆论分析案例复刻的数据分析工具。

## 架构设计

本工具复刻了 CCNeed 的多智能体分析架构：

```
┌──────────────────────────────────────────────────┐
│                  Captain Agent                    │
│              (任务编排 & 路由)                      │
├──────────────────────────────────────────────────┤
│                                                    │
│  ┌──────────┐   ┌───────────┐   ┌──────────────┐ │
│  │  Analyst  │   │  Explorer  │   │Report Gen.   │ │
│  │  分析员    │   │  研究员    │   │ 报告生成器    │ │
│  └────┬─────┘   └─────┬─────┘   └──────┬───────┘ │
│       │               │                │          │
│  ┌────▼──────────────▼────────────────▼──────┐   │
│  │           Tool Layer                       │   │
│  │  GetKBStats │ SearchPosts │ RunCode        │   │
│  │  GetPost    │ Skill Load  │ TodoWrite/Agent│   │
│  └─────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────┘
```

## 分析维度

1. **情感 × 平台交叉分析** — 各平台情绪分布差异
2. **时间序列分析** — 舆论爆发节奏
3. **话题分布分析** — 网友讨论重点
4. **互动量分析** — 传播力最强的帖子
5. **热门帖子一览** — 高互动帖子内容
6. **AI 智能分析** — 6 大 Findings + 结构化报告

## 运行方式

```bash
cd data-analysis-tool
pip install streamlit pandas plotly
streamlit run app.py
```

## 原工具分析流程（CCNeed）

1. 用户提问 → Captain Agent 接收任务
2. Captian 调用 `GetKBStats` 获取知识库概览
3. Captian 加载 `routing-by-depth` 技能，判断分析深度
4. Captain 派 **Analyst Agent** 进行多维度深度挖掘（5 个维度）
5. Analyst 使用 `SearchPosts`/`GetPost` 拉取数据，`RunCode` 执行 Python 分析
6. Analyst 产出 5 份 finding 文件
7. Captain 派 **Report Generator** 读取 findings 并生成结构化报告
8. 报告包含：结论、逐一论证（5 小节）、行动建议、46 条原文引用、3 张图表
