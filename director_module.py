import streamlit as st
import json
from datetime import datetime

AUTHOR = "双哥导演 Skill v7｜对白防串人版"

def _default():
    return {"id":datetime.now().strftime("%Y%m%d%H%M%S%f"),"name":"未命名短剧项目","script":"","duration":"30秒","aspect":"9:16","style":"","style_options":"","style_confirmed":False,"storyboard":"","characters":"","dialogue_map":"","continuity":"","image_confirmed":False,"video_prompt":"","h3_mode":"Ref2VA","h3_output":"","stage":"风格定调"}

def _save(db,p):
    rows=db.setdefault("director_projects",[])
    p["updated_at"]=datetime.now().strftime("%Y-%m-%d %H:%M")
    for i,x in enumerate(rows):
        if x.get("id")==p["id"]: rows[i]=p; return
    rows.append(p)

def _load(db,pid):
    for x in db.setdefault("director_projects",[]):
        if x.get("id")==pid: return {**_default(),**x}
    return _default()

def render_director(db,generate,build_prompt,add_record,save_data):
    st.markdown("## 🎬 双哥导演 · AI短剧分镜工作台")
    st.caption("基于双哥导演 Skill v7｜对白防串人版进行网页化实现，保留来源署名。")
    rows=db.setdefault("director_projects",[])
    opts=["＋ 新建项目"]+[f"{x.get('name','未命名')} · {x.get('updated_at','未保存')}" for x in rows]
    choice=st.selectbox("项目",opts)
    if choice=="＋ 新建项目":
        draft_id=st.session_state.get("director_draft_id")
        if draft_id:
            p=_load(db,draft_id)
        else:
            p=_default()
            st.session_state.director_draft_id=p["id"]
    else:
        p=_load(db,rows[opts.index(choice)-1]["id"])
        st.session_state.director_draft_id=None
    p["name"]=st.text_input("项目名称",p["name"])
    tabs=st.tabs(["项目与风格","九宫格分镜","角色与连续性","图片与视频提示词","H3交付"])
    with tabs[0]:
        p["duration"]=st.selectbox("时长",["15秒","30秒","45秒","60秒","90秒","120秒"],index=["15秒","30秒","45秒","60秒","90秒","120秒"].index(p["duration"]) if p["duration"] in ["15秒","30秒","45秒","60秒","90秒","120秒"] else 1)
        p["aspect"]=st.selectbox("画幅",["9:16","16:9","1:1"],index=["9:16","16:9","1:1"].index(p["aspect"]) if p["aspect"] in ["9:16","16:9","1:1"] else 0)
        p["script"]=st.text_area("完整剧本（保留原对白和商品信息）",p["script"],height=220)
        if st.button("分析剧本，给出2–3套导演风格方案"):
            if not p["script"].strip(): st.warning("请先输入剧本。")
            else:
                q=build_prompt("只做导演风格定调，给出2-3套适配方案。每套按画面形式、构图和镜头、色调和用光、表演和节奏描述；不要拆分镜，不要改剧情对白。",p["script"]+"\n时长："+p["duration"]+"；画幅："+p["aspect"])
                p["style_options"]=generate(q,"方案A：电影写实、自然光、克制表演；方案B：商业短剧、强情绪、快速反应镜头。请配置AI接口获取完整方案。")
        p["style_options"]=st.text_area("风格方案",p["style_options"],height=180)
        p["style"]=st.text_input("最终选定风格",p["style"])
        p["style_confirmed"]=st.checkbox("确认导演风格",value=p["style_confirmed"])
    with tabs[1]:
        st.caption("每段最多15秒，每段9格。每格包含编号、时间、景别画面、动作、台词/声音、前后镜头衔接。")
        if st.button("生成逐段九宫格生图提示词"):
            if not p["script"].strip() or not p["style_confirmed"]: st.warning("请先输入剧本并确认导演风格。")
            else:
                q=build_prompt("将剧本拆为分镜：每段最多15秒，每段9格；每格写编号、时间、景别/画面、动作、原台词/声音、前后衔接。长片按时长扩展段数。保持剧情、对白、商品信息不变。输出逐段九宫格生图提示词，只交提示词，不自动生图。", "风格："+p["style"]+"\n剧本："+p["script"])
                p["storyboard"]=generate(q,"请配置模型API以生成完整分镜提示词。")
        p["storyboard"]=st.text_area("分镜 / 生图提示词",p["storyboard"],height=360)
    with tabs[2]:
        p["characters"]=st.text_area("角色库：固定角色名｜标签｜外观服装｜参考图识别特征",p["characters"],height=140)
        p["dialogue_map"]=st.text_area("对白归属表：编号｜时间｜说话角色/发声源｜原句｜口型目标｜同框不对嘴角色",p["dialogue_map"],height=180)
        if st.button("AI提取角色和对白归属"):
            q=build_prompt("提取固定角色库和逐句对白归属表。逐字保留原句，不漏句、不换人、不重复。听者不对嘴，画外音不让当前人物动嘴；除非明确齐声，不得多人同时开口。字段：编号、时间、说话角色/发声源、原句、口型目标、同框不对嘴角色。",p["script"])
            p["dialogue_map"]=generate(q,"请配置模型API后生成对白归属表。")
        checks=["开头0-3秒明确首个画面、景别、机位、人物位置姿态视线、手和道具、背景地标、主光","真实切镜标注切出→切入，并核对位置、朝向、视线、持物手和动作进度","换场景使用正确场景首帧，不继承错误背景","逐句标注画内/画外和是否看到嘴；听者不对嘴","全身镜头头顶到鞋底完整入画并留安全边","脸、服装、体型、肢体数量、音色保持一致"]
        done=[]
        for i,c in enumerate(checks):
            if st.checkbox(c,key="dircheck"+p["id"]+str(i)): done.append("✓ "+c)
        p["continuity"]="\n".join(done)
        st.caption(f"连续性检查：{len(done)}/{len(checks)} 项完成。提示词不能保证视频模型完全遵循。")
    with tabs[3]:
        files=st.file_uploader("上传已确认的九宫格/首帧参考图",type=["png","jpg","jpeg","webp"],accept_multiple_files=True)
        if files:
            cols=st.columns(min(3,len(files)))
            for i,f in enumerate(files):
                with cols[i%len(cols)]: st.image(f,caption=f.name,use_container_width=True)
        p["image_confirmed"]=st.checkbox("已人工核验图片数量、顺序、人物服装、道具、动作衔接和光色",value=p["image_confirmed"])
        p["video_prompt"]=st.text_area("逐段视频提示词",p["video_prompt"],height=220)
        if st.button("生成逐段视频提示词草稿"):
            if not p["image_confirmed"] or not p["storyboard"]: st.warning("需先完成分镜并确认参考图。")
            else:
                q=build_prompt("依据最终分镜生成每段独立视频提示词。明确首镜、开头3秒、真实切镜、人物位置朝向、持物手、道具和动作连续性；逐句对白绑定正确说话人和口型目标，听者不对嘴；时间和台词不改写。",p["storyboard"]+"\n角色："+p["characters"]+"\n对白："+p["dialogue_map"])
                p["video_prompt"]=generate(q,"请配置模型API后生成逐段视频提示词。")
        st.info("只生成提示词，不调用视频生成工具、不提交渲染、不查询渲染状态。")
    with tabs[4]:
        p["h3_mode"]=st.selectbox("H3模式",["Ref2VA","T2VA","I2VA","L2VA","FL2VA"])
        st.caption("Ref2VA必须六字段；其他模式仅三个字段。镜头描述英文，中文对白逐字保留。")
        if st.button("转换为MiniMax H3提示词"):
            if not p["video_prompt"].strip(): st.warning("请先完成视频提示词。")
            elif p["h3_mode"]=="Ref2VA" and not p["image_confirmed"]: st.warning("Ref2VA需要先确认九宫格参考图。")
            else:
                fields="subject_definitions、summary、retention_analysis、detailed_description、overall_soundscape、non_diegetic_music" if p["h3_mode"]=="Ref2VA" else "integrated_multimodal_description、overall_soundscape、non_diegetic_music"
                q=build_prompt("严格转写为MiniMax H3 "+p["h3_mode"]+"格式。字段必须且只能是："+fields+"。镜头描述用英文，中文对白逐字保留，不翻译；核对角色标签、时间、口型和音频源；不虚构媒体附件。只生成文本，不生成视频。",p["video_prompt"]+"\n角色："+p["characters"]+"\n对白："+p["dialogue_map"])
                p["h3_output"]=generate(q,"请配置模型API后生成H3格式文本。")
                p["stage"]="H3文本已交付"
        p["h3_output"]=st.text_area("H3提示词文本",p["h3_output"],height=300)
        if p["h3_output"]: st.info("H3 提示词已交付，未生成视频。")
        st.download_button("下载H3 TXT",p["h3_output"],file_name="MiniMax_H3_prompt.txt")
    _save(db,p)
    save_data()
    c1,c2=st.columns(2)
    with c1: st.download_button("导出项目JSON",json.dumps(p,ensure_ascii=False,indent=2),file_name="director_project.json")
    with c2: st.download_button("导出项目Markdown","\n".join(["# "+p["name"],"> "+AUTHOR,"## 剧本",p["script"],"## 风格",p["style"],"## 分镜",p["storyboard"],"## 角色",p["characters"],"## 对白归属",p["dialogue_map"],"## 连续性",p["continuity"],"## 视频提示词",p["video_prompt"],"## H3",p["h3_output"]]),file_name="director_project.md")
    if st.button("保存当前项目"): _save(db,p); st.success("项目已保存。")
    st.caption("云端临时文件不保证永久保存，请定期导出 JSON 备份。")
