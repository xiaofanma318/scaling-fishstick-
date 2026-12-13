import streamlit as st
import pandas as pd
import json, os, re, io
from datetime import datetime
from pathlib import Path

st.set_page_config(page_title="短视频 AI 内容指挥中心", page_icon="🎬", layout="wide")

# ---------- Theme / helpers ----------
st.markdown("""
<style>
.block-container{padding-top:1.6rem;max-width:1400px}
.hero{padding:1.35rem 1.5rem;border-radius:18px;background:linear-gradient(115deg,#14243a,#263d55);color:white;margin-bottom:1rem}
.hero h1{font-size:2rem;margin:0 0 .35rem 0}
.hero p{color:#d6e2ef;margin:0}
.metric-card{padding:1rem;border:1px solid rgba(128,128,128,.25);border-radius:14px}
.small-muted{color:#8b949e;font-size:.88rem}
</style>
""", unsafe_allow_html=True)

DATA_FILE = Path("workbench_data.json")
DEFAULT_DATA = {"ideas": [], "assets": [], "projects": [], "reviews": []}

def load_data():
    if "db" in st.session_state:
        return st.session_state.db
    try:
        if DATA_FILE.exists():
            obj = json.loads(DATA_FILE.read_text(encoding="utf-8"))
            st.session_state.db = {**DEFAULT_DATA, **obj}
        else:
            st.session_state.db = DEFAULT_DATA.copy()
    except Exception:
        st.session_state.db = DEFAULT_DATA.copy()
    return st.session_state.db

def save_data():
    DATA_FILE.write_text(json.dumps(st.session_state.db, ensure_ascii=False, indent=2), encoding="utf-8")

def add_record(table, record):
    db = load_data()
    record["id"] = datetime.now().strftime("%Y%m%d%H%M%S%f")
    record["created_at"] = datetime.now().strftime("%Y-%m-%d %H:%M")
    db[table].append(record)
    save_data()

def simple_analysis(title, transcript, notes, platform):
    text = (transcript or "") + "\n" + (notes or "")
    sentences = [x.strip() for x in re.split(r"[。！？.!?\n]+", text) if len(x.strip()) > 5]
    hook = sentences[0] if sentences else (title or "需要补充视频内容")
    themes = []
    for kw in ["团队","方法","效率","经验","成长","产品","客户","运营","内容","创业","生活","教程","避坑"]:
        if kw in text: themes.append(kw)
    return {
        "核心主题": title or (themes[0] if themes else "待识别主题"),
        "核心观点": sentences[1] if len(sentences)>1 else "根据现有输入，提炼视频希望观众记住的一个核心结论。",
        "开头钩子": hook[:120],
        "内容结构": ["开头：提出痛点/反常识观点", "中段：解释原因并给出案例或方法", "结尾：总结观点并引导互动"],
        "情绪与表达": "建议采用具体场景 + 明确判断 + 可执行方法，避免空泛口号。",
        "可复用方法": ["提炼一句能独立传播的观点", "把抽象结论转换成具体场景", "用步骤/案例支撑观点"],
        "衍生选题": [f"为什么{title or '很多团队'}总是重复从零开始？", f"{title or '这个问题'}背后最容易被忽略的3个细节", f"用一个流程，把{title or '内容工作'}变成可复用资产"],
        "数据说明": "当前为基于手动提供文本的规则分析，不是对原视频画面的自动识别。"
    }

def build_prompt(task, context, extra=""):
    return f"""你是一名资深短视频内容策略顾问。请用中文输出，结构清晰、结论具体、避免空话。
任务：{task}
背景材料：
{context}
补充要求：
{extra}
请给出可执行结果，并明确区分已知事实、推断和建议。"""

def ai_call(prompt, model, base_url, api_key):
    # OpenAI-compatible Chat Completions endpoint
    import requests
    url = base_url.rstrip("/") + "/chat/completions"
    r = requests.post(url, headers={"Authorization": f"Bearer {api_key}", "Content-Type":"application/json"},
        json={"model":model,"messages":[{"role":"user","content":prompt}],"temperature":0.7}, timeout=90)
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"]

db = load_data()

# Sidebar
with st.sidebar:
    st.markdown("## 🎬 内容指挥中心")
    page = st.radio("工作模块", ["总览仪表盘","爆款视频拆解","AI 选题工厂","脚本生产中心","内容资产库","发布复盘","竞品账号研究","AI 内容生产流水线","多账号运营与内容日历","飞书数据同步","视频智能分析","数据管理","部署与使用说明"])
    st.divider()
    st.markdown("### AI 接口（可选）")
    provider = st.selectbox("接口类型", ["OpenAI 兼容接口"])
    base_url = st.text_input("API Base URL", value=os.getenv("AI_BASE_URL","https://api.openai.com/v1"))
    model = st.text_input("模型名称", value=os.getenv("AI_MODEL","gpt-4o-mini"))
    api_key = st.text_input("API Key", value=os.getenv("AI_API_KEY",""), type="password", help="仅在当前会话使用；不要把密钥写进代码或提交到 GitHub。")
    st.caption("不填 API Key 也能使用模板和资产管理；AI 自动生成需要可用的模型 API。")

def generate(prompt, fallback):
    if api_key.strip():
        try:
            with st.spinner("正在调用模型…"):
                return ai_call(prompt, model, base_url, api_key.strip())
        except Exception as e:
            st.error(f"AI 接口调用失败：{e}")
            st.info("请检查 API Base URL、模型名称、API Key、账户额度和网络。以下提供本地模板结果。")
    return fallback

# Header
st.markdown('<div class="hero"><h1>短视频 AI 内容指挥中心</h1><p>从爆款拆解、选题策划、脚本生产，到内容资产沉淀与发布复盘。</p></div>', unsafe_allow_html=True)

if page == "总览仪表盘":
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("选题储备", len(db["ideas"]))
    c2.metric("内容项目", len(db["projects"]))
    c3.metric("素材资产", len(db["assets"]))
    c4.metric("复盘记录", len(db["reviews"]))
    st.subheader("今日工作流")
    steps = [("01","拆解参考内容","输入抖音链接、字幕或视频观察笔记"),("02","沉淀有效方法","将钩子、结构、案例存入资产库"),("03","生成新选题与脚本","基于账号定位和素材进行二次创作"),("04","记录发布结果","用数据复盘，反哺选题和脚本")]
    cols=st.columns(4)
    for col,(n,t,d) in zip(cols,steps):
        with col:
            st.markdown(f'<div class="metric-card"><div class="small-muted">{n}</div><b>{t}</b><p class="small-muted">{d}</p></div>',unsafe_allow_html=True)
    st.subheader("最近内容项目")
    if db["projects"]:
        st.dataframe(pd.DataFrame(db["projects"][-10:][::-1]), use_container_width=True, hide_index=True)
    else:
        st.info("还没有项目。先到「爆款视频拆解」或「AI 选题工厂」创建第一条内容。")
    st.subheader("最近复盘")
    if db["reviews"]:
        st.dataframe(pd.DataFrame(db["reviews"][-5:][::-1]), use_container_width=True, hide_index=True)

elif page == "爆款视频拆解":
    st.subheader("爆款视频拆解")
    st.caption("支持抖音链接登记、视频上传、字幕/口播粘贴。当前版本不会绕过平台权限抓取视频；链接仅作为来源记录。")
    url = st.text_input("抖音视频链接", placeholder="https://v.douyin.com/...")
    title = st.text_input("视频标题 / 主题")
    uploaded = st.file_uploader("上传视频（用于人工查看；当前版本不自动转写）", type=["mp4","mov","m4v","webm"])
    transcript = st.text_area("粘贴字幕 / 口播文案", height=180, placeholder="把视频字幕或口播内容粘贴到这里…")
    notes = st.text_area("补充观察（画面、节奏、评论区、账号定位）", height=100)
    platform = st.selectbox("平台", ["抖音","视频号","小红书","快手","其他"])
    if st.button("生成拆解报告", type="primary", use_container_width=True):
        fallback = json.dumps(simple_analysis(title, transcript, notes, platform), ensure_ascii=False, indent=2)
        prompt = build_prompt("拆解一条短视频。分析核心主题、目标受众、开头钩子、叙事结构、情绪机制、信息密度、可复用技巧、风险和衍生选题。", f"平台：{platform}\n标题：{title}\n链接：{url}\n字幕：{transcript}\n观察：{notes}")
        result = generate(prompt, fallback)
        st.session_state.last_analysis = result
        st.session_state.last_source = {"url":url,"title":title,"platform":platform,"transcript":transcript,"notes":notes}
    if "last_analysis" in st.session_state:
        st.markdown("### 拆解结果")
        st.text_area("分析报告（可编辑、复制）", value=st.session_state.last_analysis, height=420)
        if st.button("保存到内容项目 + 素材资产"):
            src=st.session_state.get("last_source",{})
            add_record("projects", {"项目名称":src.get("title") or "未命名视频拆解","来源链接":src.get("url",""),"平台":src.get("platform","抖音"),"阶段":"已拆解","分析报告":st.session_state.last_analysis})
            add_record("assets", {"素材名称":(src.get("title") or "视频拆解")+"｜分析方法","类型":"爆款案例","内容":st.session_state.last_analysis,"来源":src.get("url","")})
            st.success("已保存。")

elif page == "AI 选题工厂":
    st.subheader("AI 选题工厂")
    niche=st.text_input("账号领域 / 品牌", placeholder="例如：服装零售、儿童摄影、个人成长")
    audience=st.text_input("目标受众", placeholder="例如：25-40岁女性消费者 / 门店店长")
    pain=st.text_area("用户痛点 / 经营问题", placeholder="写下受众最关心的问题…")
    reference=st.text_area("可参考的内容资产（可选）", placeholder="粘贴之前拆解的案例、钩子或经验…")
    count=st.slider("生成选题数量",5,30,12)
    if st.button("生成选题", type="primary"):
        fallback="\n".join([f"{i+1}. {niche or '账号'}如何解决{pain or '常见问题'}？——用具体案例拆解" for i in range(count)])
        prompt=build_prompt(f"为账号生成{count}个短视频选题。每条包含标题、受众痛点、核心观点、内容角度、开头钩子和推荐理由。避免同质化。",f"领域：{niche}\n受众：{audience}\n痛点：{pain}\n参考资产：{reference}")
        st.session_state.topic_result=generate(prompt,fallback)
    if "topic_result" in st.session_state:
        st.text_area("选题结果",st.session_state.topic_result,height=380)
        new_idea=st.text_input("将其中一条选题保存到选题池（粘贴标题）")
        if st.button("保存选题"):
            if new_idea.strip():
                add_record("ideas",{"选题":new_idea.strip(),"领域":niche,"受众":audience,"状态":"待评估"})
                st.success("已加入选题池。")

elif page == "脚本生产中心":
    st.subheader("脚本生产中心")
    topic=st.text_input("本期选题")
    audience=st.text_input("目标受众",key="script_aud")
    duration=st.selectbox("视频时长",["15-30秒","30-60秒","60-90秒","90-180秒"])
    style=st.selectbox("表达风格",["真实分享","观点犀利","专业讲解","故事叙述","轻松幽默","品牌营销"])
    structure=st.selectbox("脚本结构",["痛点-原因-方法-行动","反常识-论证-结论","故事-冲突-转折-启发","场景-问题-解决方案"])
    details=st.text_area("产品 / 案例 / 必须出现的信息")
    if st.button("生成脚本",type="primary"):
        fallback=f"""【标题】{topic}\n【开头钩子】你有没有遇到过这样的情况？\n【正文】先呈现一个具体场景，再解释问题原因，给出三步可执行方法，并用案例支撑。\n【结尾】总结核心观点，引导观众评论或收藏。\n【拍摄提示】中近景口播；关键步骤用字幕卡；案例处插入现场素材。\n【发布文案】围绕{topic}提出一个具体问题。"""
        prompt=build_prompt("生成可直接拍摄的短视频逐字稿和分镜。包括标题、3个备选钩子、逐字稿、镜头/景别/动作/字幕/道具、剪辑节奏、封面文案、发布文案和评论区互动。",f"选题：{topic}\n受众：{audience}\n时长：{duration}\n风格：{style}\n结构：{structure}\n补充：{details}")
        st.session_state.script_result=generate(prompt,fallback)
    if "script_result" in st.session_state:
        st.text_area("脚本与分镜",st.session_state.script_result,height=500)
        if st.button("保存为内容项目"):
            add_record("projects",{"项目名称":topic or "未命名脚本","阶段":"脚本完成","脚本":st.session_state.script_result})
            st.success("已保存。")

elif page == "内容资产库":
    st.subheader("内容资产库")
    with st.form("asset_form"):
        name=st.text_input("素材名称")
        typ=st.selectbox("素材类型",["开头钩子","爆款案例","金句观点","脚本结构","用户痛点","品牌表达","拍摄素材","其他"])
        content=st.text_area("素材内容")
        source=st.text_input("来源链接 / 备注")
        submitted=st.form_submit_button("添加资产")
    if submitted and name.strip():
        add_record("assets",{"素材名称":name,"类型":typ,"内容":content,"来源":source})
        st.success("资产已保存。")
    if db["assets"]:
        df=pd.DataFrame(db["assets"])
        query=st.text_input("搜索资产")
        if query:
            df=df[df.astype(str).apply(lambda c:c.str.contains(query,case=False,na=False)).any(axis=1)]
        st.dataframe(df, use_container_width=True, hide_index=True)
    else: st.info("资产库为空。")

elif page == "发布复盘":
    st.subheader("发布复盘")
    with st.form("review_form"):
        name=st.text_input("视频 / 项目名称")
        publish_date=st.date_input("发布日期")
        views=st.number_input("播放量",min_value=0,step=100)
        likes=st.number_input("点赞",min_value=0,step=10)
        comments=st.number_input("评论",min_value=0,step=10)
        saves=st.number_input("收藏",min_value=0,step=10)
        shares=st.number_input("分享",min_value=0,step=10)
        follows=st.number_input("新增关注",min_value=0,step=1)
        note=st.text_area("复盘结论：什么有效？什么需要调整？")
        submitted=st.form_submit_button("保存复盘")
    if submitted:
        er=(likes+comments+saves+shares)/views*100 if views else 0
        add_record("reviews",{"项目":name,"发布日期":str(publish_date),"播放量":int(views),"点赞":int(likes),"评论":int(comments),"收藏":int(saves),"分享":int(shares),"新增关注":int(follows),"互动率(%)":round(er,2),"复盘":note})
        st.success(f"已保存，互动率：{er:.2f}%")
    if db["reviews"]:
        df=pd.DataFrame(db["reviews"])
        st.dataframe(df,use_container_width=True,hide_index=True)
        if "播放量" in df.columns and "互动率(%)" in df.columns:
            st.bar_chart(df.set_index("项目")[["播放量"]])
            st.line_chart(df.set_index("项目")[["互动率(%)"]])

elif page == "数据管理":
    st.subheader("数据管理与备份")
    st.warning("免费云端部署的本地文件可能在重新部署或实例回收后丢失。重要数据请定期导出备份；多人协作和长期持久化建议后续接入飞书多维表格或 Supabase。")
    raw=json.dumps(db,ensure_ascii=False,indent=2)
    st.download_button("下载完整数据备份（JSON）",raw,file_name="douyin_workbench_backup.json",mime="application/json")
    up=st.file_uploader("导入之前的 JSON 备份",type=["json"])
    if up and st.button("导入并覆盖当前数据"):
        try:
            obj=json.load(up)
            st.session_state.db={**DEFAULT_DATA,**obj}
            save_data()
            st.success("备份已导入。")
            st.rerun()
        except Exception as e: st.error(f"导入失败：{e}")
    st.markdown("#### 导出为 Excel")
    buf=io.BytesIO()
    with pd.ExcelWriter(buf,engine="openpyxl") as writer:
        for key,label in [("ideas","选题池"),("assets","素材资产"),("projects","内容项目"),("reviews","发布复盘")]:
            pd.DataFrame(db[key]).to_excel(writer,index=False,sheet_name=label)
    st.download_button("下载 Excel 工作簿",buf.getvalue(),file_name="短视频内容资产库.xlsx",mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

elif page in ["竞品账号研究","AI 内容生产流水线","多账号运营与内容日历","飞书数据同步","视频智能分析"]:
    from advanced_modules import render_advanced
    render_advanced(page, db, generate, build_prompt, model, base_url, api_key)

else:
    st.subheader("部署与使用说明")
    st.markdown("""
### 云端部署（免费方案）
1. 解压本项目 ZIP。
2. 将文件上传到自己的 GitHub 仓库（建议设为 Private）。
3. 打开 [Streamlit Community Cloud](https://share.streamlit.io/) 并使用 GitHub 登录。
4. 选择仓库、分支 `main`、主文件 `app.py`，点击 Deploy。
5. 部署完成后会生成一个网页地址，可在电脑和手机浏览器打开。

### AI 接口配置
- 在左侧输入 OpenAI 兼容 API Base URL、模型名和 API Key。
- API Key 只在当前会话输入，不要写入 GitHub。
- 若不配置 API Key，仍可使用表格管理和本地规则模板，但 AI 生成质量有限。

### 当前版本边界
- 不会自动绕过抖音登录、验证码、隐私或访问限制。
- 粘贴链接只登记来源；请同时提供字幕/文案，才能做可靠拆解。
- 上传视频目前仅用于记录文件，尚未实现自动语音识别、画面理解。
- 云端免费实例的本地 JSON 存储不保证永久持久化，请定期备份。
- 当前为单用户 MVP，没有账号登录、团队权限和自动飞书同步。
""")
    st.markdown("[Streamlit 官方部署文档](https://docs.streamlit.io/deploy/streamlit-community-cloud)")

st.divider()
st.caption("短视频 AI 内容指挥中心 · MVP 0.1 | 先沉淀，再复用，再迭代")
