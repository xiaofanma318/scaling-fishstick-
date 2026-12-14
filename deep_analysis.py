"""深度爆款拆解模块。仅依据用户提供的字幕、文稿和观察信息分析，不伪造视频事实。"""
import json
import re
import streamlit as st
import pandas as pd
from datetime import datetime

def _count_chars(text):
    return len(re.sub(r"\s+", "", text or ""))

def _fallback_report(title, transcript, notes, positioning, audience, goal, platform):
    text = (transcript or "").strip()
    observations = (notes or "").strip()
    sentences = [x.strip() for x in re.split(r"[。！？!?；;\n]+", text) if len(x.strip()) > 5]
    first = sentences[0] if sentences else "未提供可核验的开场文案"
    second = sentences[1] if len(sentences) > 1 else "未提供足够文本，无法可靠判断论证推进"
    words = re.findall(r"[\u4e00-\u9fff]{2,}", text)
    freq = {}
    for w in words:
        if len(w) <= 6:
            freq[w] = freq.get(w, 0) + 1
    themes = sorted(freq.items(), key=lambda x: x[1], reverse=True)[:8]
    return f"""# 深度爆款拆解报告（基础分析模式）

> 当前未检测到可用模型调用结果。本报告只提供分析框架和已输入文本的初步观察，不会把猜测包装成视频事实。配置可用的 AI API 后重新生成，可获得完整策略分析。

## 0. 分析输入与可信度
- 平台：{platform}
- 视频标题/主题：{title or "未填写"}
- 账号定位：{positioning or "未提供"}
- 目标受众：{audience or "未提供"}
- 本次分析目标：{goal}
- 字幕/文稿字符数：{_count_chars(text)}
- 人工观察字符数：{_count_chars(observations)}
- 证据完整度：{"中" if _count_chars(text)>=300 else "低"}。仅凭链接不能读取视频内容；没有字幕、画面观察和数据时，不应判断具体镜头、节奏、评论反馈或爆款原因。

## 1. 已知内容提取
- 开场文本（按输入顺序）：{first}
- 后续文本片段：{second}
- 文本高频词（仅作线索，不等于主题结论）：{", ".join([x[0] for x in themes]) or "暂无"}
- 用户补充观察：{observations or "未提供"}

## 2. 核心分析：目前能判断什么
当前输入可以用于识别文案主题、开头表达和部分论点；但尚不足以可靠判断：
- 画面构图、人物动作、场景切换与镜头语言；
- 每个段落的准确时间点、剪辑节奏和完播曲线；
- 点赞、评论、收藏、转发等真实表现及其因果关系；
- 受众实际反应和账号历史内容表现。

## 3. 建议补齐的证据
1. 完整字幕/口播稿，最好保留时间戳。
2. 关键画面截图或按顺序描述：开场、中段转折、结尾。
3. 视频时长、点赞/评论/收藏/分享等可见数据（注明采集时间）。
4. 代表性评论或高频问题（隐去个人信息）。
5. 账号定位与本次希望达成的目标。

## 4. 可复用拆解工作表
| 分析维度 | 需要回答的问题 | 当前状态 |
|---|---|---|
| 选题价值 | 解决了谁的什么具体问题？ | 待补证据 |
| 开头钩子 | 用冲突、结果、反常识还是身份共鸣？ | 仅有首句线索 |
| 信息结构 | 痛点—原因—方法—证明如何推进？ | 待完整文稿 |
| 情绪机制 | 观众在哪一段产生焦虑、好奇或认同？ | 待画面/评论 |
| 可信度 | 案例、数字、过程是否支撑观点？ | 待核验 |
| 视觉表达 | 人物、场景、字幕、道具如何辅助理解？ | 待关键帧 |
| 转化设计 | 结尾引导观众做什么？ | 待结尾文本 |
| 可复制性 | 哪些是结构方法，哪些依赖原作者资源？ | 待补账号背景 |

## 5. 初步改编方向（待证据补齐后定稿）
不要照搬原视频的标题、台词或独特表达。建议先保留其问题意识，再替换为你的目标受众、真实案例和品牌/业务场景。
- 方向 A：从目标受众最常见的具体困扰切入。
- 方向 B：用一个真实案例呈现错误做法与改进过程。
- 方向 C：把抽象观点拆成可执行步骤，并说明适用边界。

## 6. 当前结论
本次基础模式不输出“爆款原因已确认”或虚构的镜头时间轴。补充完整字幕、画面观察和数据后，再进行因果假设、结构复盘和可直接拍摄的二创方案。
"""

def render_deep_analysis(db, generate, build_prompt, add_record):
    st.subheader("爆款视频深度拆解")
    st.caption("目标：从“内容摘要”升级为“证据拆解 + 爆款机制假设 + 可执行二创方案”。链接只登记来源；没有视频文本/画面证据时，不会编造内容。")
    with st.form("deep_viral_analysis_form"):
        url = st.text_input("抖音视频链接", placeholder="粘贴完整分享链接")
        title = st.text_input("视频标题 / 主题")
        platform = st.selectbox("平台", ["抖音", "视频号", "小红书", "快手", "其他"])
        c1, c2 = st.columns(2)
        positioning = c1.text_input("你的账号 / 品牌定位", placeholder="例如：服装零售门店、儿童摄影品牌")
        audience = c2.text_input("目标受众", placeholder="例如：25-40岁女性消费者")
        goal = st.selectbox("本次拆解目的", ["学习选题与流量机制", "改编成自己的视频", "品牌/门店营销转化", "竞品研究", "学习拍摄与剪辑表达"])
        uploaded = st.file_uploader("上传视频（保留原有入口，供你人工核对；当前不会自动解析视频文件）", type=["mp4", "mov", "m4v", "webm"], key="deep_analysis_video_upload")
        transcript = st.text_area("完整字幕 / 口播文案（尽量保留原顺序和时间戳）", height=260, placeholder="建议粘贴完整字幕。若有时间戳请保留，例如 00:00-00:05。")
        notes = st.text_area("画面与运营观察（按时间顺序填写）", height=180, placeholder="例如：0-3秒人物近景+大字标题；中段切换门店实拍；结尾展示结果并引导评论。也可补充时长、点赞、评论、收藏、分享及代表评论。")
        st.caption("建议输入：完整文稿 + 至少 3 段画面观察 + 公开可见数据。数据请注明采集时间；不要粘贴他人隐私。")
        submitted = st.form_submit_button("生成深度拆解报告", type="primary", use_container_width=True)
    if submitted:
        chars = _count_chars(transcript)
        note_chars = _count_chars(notes)
        if not url.strip() and not title.strip():
            st.error("请至少填写视频链接或标题。")
        elif chars < 80 and note_chars < 120:
            st.warning("当前输入不足以支撑有参考价值的拆解。请补充至少约 80 字字幕，或 120 字画面/运营观察。仅有链接时无法确认视频内容。")
        else:
            context = {
                "平台": platform, "链接": url, "标题": title,
                "分析者账号定位": positioning, "目标受众": audience,
                "拆解目的": goal, "上传视频文件名": uploaded.name if uploaded else "", "完整字幕": transcript, "画面与运营观察": notes,
                "字幕字符数": chars, "观察字符数": note_chars
            }
            prompt = build_prompt(
                "你是资深短视频内容策略总监、编导和增长分析师。请对这条视频做深度拆解，输出中文专业报告，目标是让运营人员能据此复刻方法而非照抄内容。报告必须充分展开，建议 2500-4000 个汉字；不得用泛泛建议凑字数。严格遵守：只把输入中明确出现的信息写成事实；推断必须标注【推断】并说明证据；缺失内容写【待补证据】，绝不编造镜头、时间戳、数据、评论或爆款表现。若只有字幕，视觉分析必须说明证据不足。按以下结构输出：\n1. 执行摘要：一句话概括主题、核心价值、适用人群、可借鉴程度。\n2. 视频信息卡：主题、形式、时长/数据（没有则标缺失）、输入证据完整度。\n3. 选题与受众：用户需求、痛点、观看动机、内容承诺、受众具体场景。\n4. 开头逐句拆解：原文引用仅限用户输入，分析前3秒/第一句话的注意力机制、信息缺口、冲突、利益点；给出钩子公式。\n5. 内容结构时间线：按输入时间戳或段落顺序逐段列出“内容/功能/观众心理/承接作用/证据”，没有时间戳不得虚构秒数。\n6. 叙事与说服机制：冲突、反差、故事、案例、数据、步骤、身份认同、情绪变化，逐项判断是否存在。\n7. 信息密度与表达：具体性、可理解性、可信度、节奏线索、重复和冗余。\n8. 视听表达：仅依据观察描述分析景别、主体、动作、场景、字幕、道具、声音、剪辑；缺信息逐项标待补。\n9. 互动与转化：结尾 CTA、评论触发点、收藏/分享价值、潜在转化路径；没有证据不得假设。\n10. 为什么可能有效：列出 3-5 个机制假设，每项给证据、作用路径、置信度和验证方法；不要把相关性说成因果。\n11. 可复制资产：可迁移的选题公式、钩子模板、结构模板、表达技巧；明确哪些不能照搬。\n12. 针对用户账号的改编策略：结合定位和受众，提出 3 个差异化方向，分别说明切入点、用户价值、原创素材需求、风险。\n13. 可直接拍摄的二创方案：推荐一个方向，给出标题 5 个、开头钩子 3 个、完整口播稿、分镜表（镜头/画面/台词/字幕/道具/建议时长；时长标为创作建议而非原片事实）、封面文案、发布文案、评论区引导。\n14. 发布前质检：事实、原创性、品牌适配、平台合规、镜头素材、行动引导。\n15. 结论与待补材料：明确本次分析的边界和下一步最有价值的补充信息。",
                json.dumps(context, ensure_ascii=False),
                "不要只给摘要。每一项都要结合输入具体分析。若输入不足，先说明限制并给出可执行的补充清单；二创稿也必须标记哪些内容需要用户提供真实案例或产品信息。"
            )
            fallback = _fallback_report(title, transcript, notes, positioning, audience, goal, platform)
            with st.spinner("正在生成深度拆解报告…"):
                report = generate(prompt, fallback)
            st.session_state.deep_analysis_report = report
            st.session_state.deep_analysis_source = context
            st.success("报告已生成。请检查事实标注与待补证据，再保存到项目和素材库。")
    if st.session_state.get("deep_analysis_report"):
        source = st.session_state.get("deep_analysis_source", {})
        st.markdown("### 深度拆解报告")
        st.caption("报告可以编辑。请先核对原视频事实，再将推断转化为测试假设。")
        report = st.text_area("报告内容（可编辑）", value=st.session_state.deep_analysis_report, height=720, key="deep_analysis_report_editor")
        st.session_state.deep_analysis_report = report
        c1, c2 = st.columns(2)
        with c1:
            if st.button("保存到内容项目 + 素材资产", type="primary", use_container_width=True):
                name = source.get("标题") or source.get("链接") or "未命名爆款拆解"
                add_record("projects", {"项目名称": name + "｜深度拆解", "来源链接": source.get("链接",""), "平台": source.get("平台","抖音"), "阶段": "已完成深度拆解", "分析报告": report, "分析输入": source})
                add_record("assets", {"素材名称": name + "｜爆款深度拆解", "类型": "爆款案例", "内容": report, "来源": source.get("链接","")})
                st.success("已保存到原有内容项目和素材资产库。")
        with c2:
            st.download_button("下载 Markdown 报告", report, file_name="爆款视频深度拆解.md", mime="text/markdown", use_container_width=True)
    history = [x for x in db.get("projects", []) if x.get("阶段") == "已完成深度拆解"]
    if history:
        st.markdown("#### 历史深度拆解")
        st.dataframe(pd.DataFrame(history[-20:][::-1]), use_container_width=True, hide_index=True)
