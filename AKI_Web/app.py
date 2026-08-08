from pathlib import Path
from typing import TypeAlias

import streamlit as st


ImageSpec: TypeAlias = tuple[str, str, str]
MetricSpec: TypeAlias = tuple[str, str]


st.set_page_config(
    page_title="AKI 医院汇报展示",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="collapsed",
)

PROJECT_ROOT = Path(__file__).resolve().parent
PICTURE_DIR = PROJECT_ROOT / "pictures"

PAGE_CSS = """
<style>
.stApp {
    background: #ffffff;
    color: #1f2937;
}

.block-container {
    max-width: 1320px;
    padding-top: 1.25rem;
    padding-bottom: 2.5rem;
}

[data-testid="stSidebar"],
[data-testid="collapsedControl"] {
    display: none;
}

header[data-testid="stHeader"] {
    background: rgba(255, 255, 255, 0.92);
}

footer {
    visibility: hidden;
}

h1 {
    color: #172033;
    font-size: 2.15rem !important;
    line-height: 1.25 !important;
    margin: 0 0 0.25rem 0 !important;
}

h2 {
    color: #172033;
    font-size: 1.45rem !important;
    line-height: 1.35 !important;
    margin-top: 2rem !important;
    margin-bottom: 0.55rem !important;
    padding-bottom: 0.45rem;
    border-bottom: 1px solid #e4e7ec;
}

.page-subtitle {
    color: #667085;
    font-size: 1rem;
    margin-bottom: 1rem;
}

.stat-card {
    min-height: 86px;
    padding: 0.78rem 1rem;
    background: #ffffff;
    border: 1px solid #e4e7ec;
    border-radius: 10px;
}

.stat-label {
    color: #667085;
    font-size: 0.86rem;
    margin-bottom: 0.25rem;
}

.stat-value {
    color: #101828;
    font-size: 1.55rem;
    font-weight: 700;
}

.takeaway {
    margin: 0.45rem 0 0.9rem 0;
    padding: 0.68rem 0.9rem;
    background: #f8fafc;
    border-left: 4px solid #475467;
    border-radius: 0 7px 7px 0;
    color: #344054;
    font-size: 0.95rem;
    line-height: 1.7;
}

.figure-title {
    margin: 0.55rem 0 0.35rem 0;
    color: #344054;
    font-size: 0.94rem;
    font-weight: 600;
    text-align: center;
}

[data-testid="stImage"] img {
    border-radius: 6px;
}

[data-testid="stImageCaption"] {
    font-size: 0.78rem;
    line-height: 1.45;
}

.note-box {
    margin-top: 0.65rem;
    padding: 0.62rem 0.8rem;
    background: #ffffff;
    border: 1px solid #e4e7ec;
    border-radius: 8px;
    color: #667085;
    font-size: 0.84rem;
    line-height: 1.65;
}

.metric-strip {
    display: flex;
    flex-wrap: wrap;
    gap: 0.45rem;
    margin: 0 0 0.7rem 0;
}

.metric-chip {
    padding: 0.38rem 0.65rem;
    border: 1px solid #e4e7ec;
    border-radius: 999px;
    background: #ffffff;
    color: #475467;
    font-size: 0.82rem;
}

.metric-chip strong {
    color: #172033;
}

.summary-box {
    margin-top: 0.65rem;
    padding: 0.85rem 1rem;
    background: #ffffff;
    border: 1px solid #e4e7ec;
    border-radius: 10px;
    color: #344054;
    line-height: 1.75;
}

.summary-item {
    margin-bottom: 0.45rem;
}

.summary-item:last-child {
    margin-bottom: 0;
}

.page-footer {
    margin-top: 2rem;
    padding-top: 0.8rem;
    border-top: 1px solid #eaecf0;
    color: #98a2b3;
    font-size: 0.8rem;
    text-align: center;
}
</style>
"""

st.markdown(PAGE_CSS, unsafe_allow_html=True)


def render_stat_card(label: str, value: str) -> None:
    html = (
        '<div class="stat-card">'
        f'<div class="stat-label">{label}</div>'
        f'<div class="stat-value">{value}</div>'
        '</div>'
    )
    st.markdown(html, unsafe_allow_html=True)


def render_metric_strip(metrics: list[MetricSpec]) -> None:
    if not metrics:
        return

    chips = "".join(
        f'<span class="metric-chip">{label}：<strong>{value}</strong></span>'
        for label, value in metrics
    )
    st.markdown(
        f'<div class="metric-strip">{chips}</div>',
        unsafe_allow_html=True,
    )


def render_image_card(spec: ImageSpec) -> None:
    filename, title, caption = spec
    image_path = PICTURE_DIR / filename

    st.markdown(
        f'<div class="figure-title">{title}</div>',
        unsafe_allow_html=True,
    )

    if image_path.is_file():
        st.image(image_path, width="stretch")
        if caption:
            st.caption(caption)
    else:
        st.warning(f"未找到图片：{filename}\n\n当前查找位置：{image_path}")


def render_centered_image(spec: ImageSpec, width_ratio: float = 0.82) -> None:
    side_ratio = max((1.0 - width_ratio) / 2.0, 0.01)
    left, center, right = st.columns(
        [side_ratio, width_ratio, side_ratio],
        gap="small",
    )
    del left, right
    with center:
        render_image_card(spec)


def render_image_grid(
    images: list[ImageSpec],
    *,
    lead_full: bool = False,
    single_ratio: float = 0.82,
) -> None:
    if not images:
        return

    start_index = 0
    if lead_full:
        render_centered_image(images[0], width_ratio=0.72)
        start_index = 1

    remaining = images[start_index:]
    if not remaining:
        return

    if len(remaining) == 1:
        render_centered_image(remaining[0], width_ratio=single_ratio)
        return

    for index in range(0, len(remaining), 2):
        row = remaining[index:index + 2]

        if len(row) == 1:
            render_centered_image(row[0], width_ratio=single_ratio)
            continue

        col_1, col_2 = st.columns(2, gap="medium")
        with col_1:
            render_image_card(row[0])
        with col_2:
            render_image_card(row[1])


def render_section(
    title: str,
    takeaway: str,
    images: list[ImageSpec],
    *,
    metrics: list[MetricSpec] | None = None,
    footnote: str = "",
    lead_full: bool = False,
    single_ratio: float = 0.82,
) -> None:
    st.markdown(f"## {title}")
    st.markdown(
        f'<div class="takeaway">{takeaway}</div>',
        unsafe_allow_html=True,
    )

    render_metric_strip(metrics or [])
    render_image_grid(
        images,
        lead_full=lead_full,
        single_ratio=single_ratio,
    )

    if footnote:
        st.markdown(
            f'<div class="note-box">{footnote}</div>',
            unsafe_allow_html=True,
        )


# 页面顶部
st.title("老年患者非心脏大血管手术后 AKI 风险评估")
st.markdown(
    '<div class="page-subtitle">基于回顾性队列的统计分析与预警模型结果展示</div>',
    unsafe_allow_html=True,
)

stat_col_1, stat_col_2, stat_col_3 = st.columns(3, gap="medium")
with stat_col_1:
    render_stat_card("主分析队列", "21,630")
with stat_col_2:
    render_stat_card("AKI", "471")
with stat_col_3:
    render_stat_card("非 AKI", "21,159")

st.markdown(
    '<div class="note-box">本页面用于研究结果汇报。相关因素分析不代表因果关系；'
    '2023—2024 年结果属于锁定模型后的单中心历史时间留出测试，不属于独立外部验证；'
    '模型结果不能直接替代临床判断。</div>',
    unsafe_allow_html=True,
)


render_section(
    title="一、研究对象与数据处理",
    takeaway=(
        "研究基于老年非心脏大血管手术患者回顾性队列，完成病例筛选、变量审查、"
        "缺失情况评估及分析队列构建。"
    ),
    metrics=[
        ("开发期", "2015—2022 年，15,290 例"),
        ("历史时间测试", "2023—2024 年，6,340 例"),
    ],
    images=[
        ("病例纳入流程.png", "病例纳入流程", ""),
        (
            "候选变量构成及原始缺失情况.png",
            "候选变量构成及原始缺失情况",
            "",
        ),
    ],
)


render_section(
    title="二、术后 AKI 相关因素分析",
    takeaway=(
        "多变量分析提示，年龄、男性、急诊手术、ASA 分级、既往高血压、"
        "术前肾功能及实验室指标、手术时长和部分术中用药与术后 AKI 存在统计学关联。"
    ),
    images=[
        (
            "AKI组与非AKI组主要分类特征比较.png",
            "AKI 组与非 AKI 组主要分类特征比较",
            "",
        ),
        (
            "单因素Logistic回归森林图.png",
            "单因素 Logistic 回归分析",
            "",
        ),
        (
            "术后AKI主要相关因素_多变量Logistic森林图.png",
            "多变量 Logistic 回归分析",
            "",
        ),
    ],
    footnote=(
        "回归结果反映的是统计学关联。术中用药也可能是病情严重程度的标志，"
        "相关结果不能直接解释为因果作用。"
    ),
    lead_full=True,
    single_ratio=0.82,
)


render_section(
    title="三、纯术前风险预测模型",
    takeaway=(
        "纯加性 EBM 在仅使用术前信息的条件下形成风险排序；"
        "历史时间测试显示模型具有一定区分能力，但绝对风险存在整体高估。"
    ),
    metrics=[
        ("PR-AUC", "0.125"),
        ("ROC-AUC", "0.795"),
        ("Brier 评分", "0.0145"),
    ],
    images=[
        (
            "术后AKI术前预测模型的开发与选择.png",
            "术前模型的开发与选择",
            "",
        ),
        (
            "术后AKI术前预测模型的区分度与校准.png",
            "术前模型的区分度与校准",
            "",
        ),
    ],
    footnote=(
        "2023—2024 年数据不参与候选模型比较、参数调整或阈值确定。"
        "该测试用于评价时间迁移表现，但不属于独立外部验证。"
    ),
)


render_section(
    title="四、风险分层及临床应用价值",
    takeaway=(
        "无预警、黄色预警和红色预警为三个互斥等级；"
        "黄色及以上预警则包括黄色和红色，用于评价整体筛查工作量。"
    ),
    metrics=[
        ("黄色及以上灵敏度", "87.4%"),
        ("每 1,000 台手术预警", "463 次"),
        ("红色预警实际 AKI 率", "23.7%"),
    ],
    images=[
        (
            "不同预警等级的患者构成及实际AKI发生率 (1).png",
            "不同预警等级的患者构成及实际 AKI 发生率",
            "",
        ),
        (
            "黄色及以上预警的筛查工作量与探索性净获益.png",
            "黄色及以上预警的筛查工作量与探索性净获益",
            "",
        ),
    ],
    footnote=(
        "黄色阈值适合触发低成本人工复核；红色阈值用于标识少量、高度富集的重点患者。"
        "预警不是 AKI 诊断，也不能自动触发高成本检查或治疗。"
    ),
)


render_section(
    title="五、围术期动态风险更新",
    takeaway=(
        "T0 为当前主体术前模型；T1 增量有限，T2-early 可减少预警工作量但会损失灵敏度，"
        "T2-D1 仅适用于特定条件队列。后续更新均不足以自动取消前阶段预警。"
    ),
    metrics=[
        ("T1 假阳性减少", "4.06%"),
        ("T2-early 假阳性减少", "50.51%"),
        ("T2-D1 灵敏度", "86.0%"),
    ],
    images=[
        (
            "围术期动态风险更新.png",
            "T0、T1、T2-early 与 T2-D1 风险更新",
            "",
        ),
    ],
    footnote=(
        "T2-D1 是术后第 1 天条件队列中的研究性分支，不宜与全队列模型直接横向比较。"
    ),
    single_ratio=0.78,
)


render_section(
    title="六、模型可解释性分析",
    takeaway=(
        "EBM 可展示模型主要利用了哪些术前信息，以及关键变量在不同取值下对预测得分的贡献。"
    ),
    images=[
        (
            "EBM模型可解释性分析.png",
            "EBM 模型全局可解释性分析",
            "",
        ),
    ],
    footnote=(
        "变量重要性和效应值反映模型内部的预测贡献，"
        "不等同于多变量回归中的独立关联，也不代表因果效应。"
    ),
    single_ratio=0.86,
)


st.markdown("## 总结")
summary_html = (
    '<div class="summary-box">'
    '<div class="summary-item"><strong>1.</strong> 已完成数据审核、队列构建、相关因素分析、'
    '纯术前模型开发及围术期动态风险更新的系统性研究展示。</div>'
    '<div class="summary-item"><strong>2.</strong> T0 纯术前模型可用于风险排序与分级预警；'
    '黄色阈值侧重高灵敏度筛查，红色阈值用于标识高度富集的重点患者。</div>'
    '<div class="summary-item"><strong>3.</strong> 当前证据来自回顾性单中心数据和历史时间测试；'
    '正式临床应用前仍需新的时间队列验证或前瞻性静默运行。</div>'
    '</div>'
)
st.markdown(summary_html, unsafe_allow_html=True)

st.markdown(
    '<div class="page-footer">AKI 统计分析与风险预测模型研究展示</div>',
    unsafe_allow_html=True,
)
