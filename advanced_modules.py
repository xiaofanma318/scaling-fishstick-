"""增量扩展模块：竞品研究、内容流水线、多账号日历、飞书同步、视频智能分析。"""
import streamlit as st
import pandas as pd
import json, io, os, base64, subprocess, tempfile
from datetime import date, datetime, timedelta
from pathlib import Path

TABLES = {
    "competitors": [],
    "calendar": [],
    "accounts": [],
    "pipeline": [],
    "video_reports": []
}

def _db(db):
    for k, v in TABLES.items():
        db.setdefault(k, v.copy())
    return db

def _save():
    try:
        Path("workbench_data.json").write_text(
            json.dumps(st.session_state.db, ensure_ascii=False, indent=2),
            encoding="utf-8"
        )
    except Exception as exc:
        st.error(f"保存数据失败：{exc}")

def _add(db, table, row):
    row["id"] = datetime.now().strftime("%Y%m%d%H%M%S%f")
    row["created_at"] = datetime.now().strftime("%Y-%m-%d %H:%M")
    db[table].append(row)
    st.session_state.db = db
    _save()

def _ai(generate, prompt, fallback):
    try:
        return generate(prompt, fallback)
    except Exception as exc:
        st.error(f"生成失败：{exc}")
        return fallback

def render_competitors(db, generate, build_prompt):
    st.subheader("竞品账号研究中心")
    st.caption("以人工登记的公开信息为依据，不自动登录、爬取或绕过平台限制。")
    with st.form("competitor_add"):
        c1,c2=st.columns(2)
        name=c1.text_input("账号名称")
        platform=c2.selectbox("平台",["抖音","视频号","小红书","快手","B站","其他"])
        link=st.text_input("账号主页链接")
        niche=st.text_input("账号领域 / 定位")
        audience=st.text_input("目标受众")
        style=st.text_input("内容风格 / 差异点")
        strengths=st.text_area("代表内容、优势与观察")
        submitted=st.form_submit_button("保存竞品档案")
    if submitted and name.strip():
        _add(db,"competitors",{"账号":name,"平台":platform,"主页":link,"领域":niche,"受众":audience,"风格":style,"观察":strengths})
        st.success("竞品档案已保存。")
    records=db.get("competitors",[])
    if records:
        st.markdown("#### 已登记账号")
        st.dataframe(pd.DataFrame(records),use_container_width=True,hide_index=True)
        names=[x.get("账号","") for x in records]
        chosen=st.selectbox("选择账号生成对标分析",names)
        target=next(x for x in records if x.get("账号")==chosen)
        if st.button("生成竞品策略分析",type="primary"):
            fallback=f"账号：{chosen}\n定位：{target.get('领域')}\n建议：持续记录其高互动选题、开头钩子、内容结构和评论区问题；不要直接复制作品。"
            prompt=build_prompt("根据登记资料生成竞品账号分析：定位、受众、内容支柱、选题规律、表达风格、可借鉴机制、差异化机会、30天观察指标。对资料不足处明确标注，不要编造数据。",json.dumps(target,ensure_ascii=False))
            st.session_state.competitor_report=_ai(generate,prompt,fallback)
        if st.session_state.get("competitor_report"):
            st.text_area("竞品分析报告",st.session_state.competitor_report,height=350)
    else:
        st.info("先登记至少一个竞品账号。建议每周更新其代表作品、更新频率和互动表现。")

def render_pipeline(db, generate, build_prompt):
    st.subheader("AI 内容生产流水线")
    st.caption("把研究、选题、脚本、拍摄清单、发布包装串成可追踪流程。每个阶段的产物均可保存。")
    with st.form("pipeline_form"):
        account=st.text_input("所属账号 / 品牌")
        topic=st.text_input("内容主题 / 用户问题")
        audience=st.text_input("目标受众")
        goal=st.selectbox("内容目标",["涨粉获客","品牌认知","产品转化","用户教育","互动讨论"])
        format_=st.selectbox("内容形式",["真人口播","情景短剧","门店实拍","产品展示","图文混剪","采访"])
        tone=st.selectbox("表达风格",["真实分享","观点犀利","专业讲解","故事叙述","轻松幽默","品牌营销"])
        constraints=st.text_area("产品信息、案例、禁用表达和其他限制")
        go=st.form_submit_button("生成完整生产方案",type="primary")
    if go:
        context=f"账号：{account}\n主题：{topic}\n受众：{audience}\n目标：{goal}\n形式：{format_}\n风格：{tone}\n限制：{constraints}"
        fallback=f"""【选题定位】{topic}
【开头钩子】从目标受众正在经历的具体问题切入。
【逐字稿】先描述真实场景，再提出观点，给出3个步骤或一个案例，最后总结并设置自然互动。
【分镜清单】1. 开场人物近景；2. 场景/产品细节；3. 方法步骤字幕；4. 结果或案例；5. 结尾行动引导。
【拍摄清单】人物、场景、产品/道具、补充空镜、收音与灯光。
【发布包装】封面：一个明确结果；标题：问题+收益；文案：补充价值；评论区：提出具体问题。
【质检】核对事实、授权、品牌规范和平台规则。"""
        prompt=build_prompt("产出完整短视频生产包：内容策略、3个差异化选题标题、每个钩子、最终逐字稿、逐镜头分镜（景别/画面/台词/字幕/时长）、拍摄物料清单、剪辑节奏、封面标题、发布文案、评论区引导、发布前质检表。输出可直接执行的版本。",context)
        st.session_state.pipeline_result=_ai(generate,prompt,fallback)
        st.session_state.pipeline_context={"账号":account,"主题":topic,"受众":audience,"目标":goal,"形式":format_}
    if st.session_state.get("pipeline_result"):
        result=st.text_area("生产方案（可编辑）",st.session_state.pipeline_result,height=520)
        if st.button("保存到生产项目"):
            row={**st.session_state.get("pipeline_context",{}),"阶段":"生产方案已生成","生产方案":result}
            _add(db,"pipeline",row)
            _add(db,"projects",{"项目名称":row.get("主题") or "流水线项目","阶段":"生产方案已生成","脚本":result,"账号":row.get("账号","")})
            st.success("已保存到流水线记录和原有内容项目。")
    if db.get("pipeline"):
        st.markdown("#### 历史生产项目")
        st.dataframe(pd.DataFrame(db["pipeline"][-30:][::-1]),use_container_width=True,hide_index=True)

def render_accounts_calendar(db):
    st.subheader("多账号运营与内容日历")
    st.caption("账号档案与排期使用原有数据文件保存；排期可导出 CSV。")
    tab1,tab2=st.tabs(["账号管理","内容日历"])
    with tab1:
        with st.form("account_form"):
            a,b=st.columns(2)
            name=a.text_input("账号名称")
            platform=b.selectbox("平台",["抖音","视频号","小红书","快手","B站","其他"],key="account_platform")
            owner=st.text_input("负责人 / 运营人")
            positioning=st.text_input("账号定位")
            target=st.text_input("目标受众")
            cadence=st.selectbox("更新频率",["每日","每周3-4条","每周1-2条","不固定"])
            ok=st.form_submit_button("添加账号")
        if ok and name.strip():
            _add(db,"accounts",{"账号":name,"平台":platform,"负责人":owner,"定位":positioning,"受众":target,"更新频率":cadence})
            st.success("账号已添加。")
        if db.get("accounts"):
            st.dataframe(pd.DataFrame(db["accounts"]),use_container_width=True,hide_index=True)
    with tab2:
        accounts=[x.get("账号","未命名") for x in db.get("accounts",[])]
        with st.form("calendar_form"):
            title=st.text_input("内容标题 / 选题")
            account=st.selectbox("所属账号",accounts if accounts else ["默认账号"])
            due=st.date_input("计划发布日期",value=date.today()+timedelta(days=1))
            status=st.selectbox("制作状态",["待策划","脚本中","待拍摄","待剪辑","待审核","待发布","已发布"])
            channel=st.selectbox("内容类型",["口播","剧情","产品","门店","知识","活动","其他"])
            note=st.text_area("备注 / 负责人 / 物料")
            ok=st.form_submit_button("加入内容日历")
        if ok and title.strip():
            _add(db,"calendar",{"标题":title,"账号":account,"计划日期":str(due),"状态":status,"类型":channel,"备注":note})
            st.success("已加入排期。")
        events=db.get("calendar",[])
        if events:
            frame=pd.DataFrame(events)
            frame["_sort"]=pd.to_datetime(frame["计划日期"],errors="coerce")
            frame=frame.sort_values("_sort").drop(columns=["_sort"])
            st.dataframe(frame,use_container_width=True,hide_index=True)
            st.download_button("导出排期 CSV",frame.to_csv(index=False).encode("utf-8-sig"),"内容日历.csv","text/csv")
            pending=sum(1 for x in events if x.get("状态")!="已发布")
            st.metric("待完成排期",pending)
        else:
            st.info("还没有排期。先添加账号，再把选题加入内容日历。")

def render_feishu(db):
    st.subheader("飞书多维表格同步")
    st.warning("需要你在飞书开放平台创建自建应用，并授予目标多维表格读写权限。凭证只在当前会话输入，不要提交到 GitHub。")
    st.markdown("准备：App ID、App Secret、Base App Token、目标 Table ID。目标表需提前建立字段：标题、账号、计划日期、状态、类型、备注。")
    with st.form("feishu_config"):
        app_id=st.text_input("飞书 App ID")
        app_secret=st.text_input("飞书 App Secret",type="password")
        app_token=st.text_input("多维表格 App Token")
        table_id=st.text_input("数据表 Table ID")
        submitted=st.form_submit_button("连接并同步内容日历")
    if submitted:
        if not all([app_id,app_secret,app_token,table_id]):
            st.error("请完整填写四项配置。")
        elif not db.get("calendar"):
            st.info("本地内容日历为空，无记录可同步。")
        else:
            try:
                import requests
                token_resp=requests.post("https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal",
                    json={"app_id":app_id,"app_secret":app_secret},timeout=20)
                token_resp.raise_for_status()
                token_data=token_resp.json()
                if token_data.get("code")!=0:
                    raise RuntimeError(token_data.get("msg","获取 tenant_access_token 失败"))
                token=token_data["tenant_access_token"]
                records=[]
                for item in db["calendar"]:
                    fields={"标题":item.get("标题",""),"账号":item.get("账号",""),"计划日期":item.get("计划日期",""),"状态":item.get("状态",""),"类型":item.get("类型",""),"备注":item.get("备注","")}
                    records.append({"fields":fields})
                endpoint=f"https://open.feishu.cn/open-apis/bitable/v1/apps/{app_token}/tables/{table_id}/records/batch_create"
                response=requests.post(endpoint,headers={"Authorization":f"Bearer {token}","Content-Type":"application/json"},json={"records":records},timeout=30)
                response.raise_for_status()
                result=response.json()
                if result.get("code")!=0:
                    raise RuntimeError(result.get("msg","飞书同步失败"))
                st.success(f"同步请求成功：已提交 {len(records)} 条记录。请到飞书表格核对字段和记录。")
            except Exception as exc:
                st.error(f"同步失败：{exc}")
    st.caption("注意：每次点击会将本地全部排期作为新记录写入，不会自动去重；重复同步可能产生重复行。建议先在飞书表中检查，后续版本可增加按记录 ID 更新/去重。")

def render_video_intelligence(db, generate, build_prompt, model, base_url, api_key):
    st.subheader("视频智能分析")
    st.caption("上传视频后尝试抽取关键帧和音轨转写，再结合字幕与画面生成分析。需配置支持 Whisper 兼容接口的模型服务；视频时长和大小受托管环境限制。")
    uploaded=st.file_uploader("上传视频文件",type=["mp4","mov","m4v","webm"],key="video_intel_upload")
    title=st.text_input("视频主题 / 标题",key="video_intel_title")
    extra=st.text_area("补充背景（账号定位、目标受众、分析重点）",key="video_intel_extra")
    if st.button("分析视频",type="primary",disabled=uploaded is None):
        try:
            import imageio_ffmpeg
            import requests
            raw=uploaded.getvalue()
            if len(raw)>180*1024*1024:
                raise ValueError("当前版本单个视频上限为 180MB，请压缩后重试。")
            ffmpeg=imageio_ffmpeg.get_ffmpeg_exe()
            with tempfile.TemporaryDirectory() as td:
                src=Path(td)/"input_video"
                src.write_bytes(raw)
                # Extract up to 6 representative frames.
                probe=subprocess.run([ffmpeg,"-i",str(src),"-vf","fps=1/8,scale=768:-1","-frames:v","6",str(Path(td)/"frame_%02d.jpg"),"-y"],
                    capture_output=True,text=True,timeout=90)
                frames=sorted(Path(td).glob("frame_*.jpg"))
                # Extract audio as a compact mono track for transcription.
                audio=Path(td)/"audio.mp3"
                subprocess.run([ffmpeg,"-i",str(src),"-vn","-ac","1","-ar","16000","-b:a","48k",str(audio),"-y"],
                    capture_output=True,text=True,timeout=180)
                transcript=""
                if audio.exists() and audio.stat().st_size>1000 and api_key.strip():
                    with audio.open("rb") as af:
                        tr=requests.post(base_url.rstrip("/")+"/audio/transcriptions",
                            headers={"Authorization":f"Bearer {api_key.strip()}"},
                            data={"model":"whisper-1"},files={"file":("audio.mp3",af,"audio/mpeg")},timeout=180)
                    if tr.ok:
                        transcript=tr.json().get("text","")
                    else:
                        st.warning(f"自动转写接口不可用：{tr.status_code}。可稍后手动补充字幕。")
                frame_data=[]
                for frame in frames:
                    frame_data.append("data:image/jpeg;base64,"+base64.b64encode(frame.read_bytes()).decode("ascii"))
                vision_text=""
                if api_key.strip() and frame_data:
                    messages=[{"role":"user","content":[{"type":"text","text":f"请分析这段短视频的画面。标题：{title}。背景：{extra}。按镜头顺序说明主体、场景、动作、字幕/视觉元素、节奏变化。不要推测无法确认的事实。"}]+[{"type":"image_url","image_url":{"url":u}} for u in frame_data]}]
                    vr=requests.post(base_url.rstrip("/")+"/chat/completions",
                        headers={"Authorization":f"Bearer {api_key.strip()}","Content-Type":"application/json"},
                        json={"model":model,"messages":messages,"temperature":0.2},timeout=120)
                    if vr.ok:
                        vision_text=vr.json()["choices"][0]["message"]["content"]
                    else:
                        st.warning(f"画面理解接口不可用：{vr.status_code}。")
                if not transcript and not vision_text:
                    raise RuntimeError("未能获得字幕或画面分析。请配置兼容的 API Key/模型服务，或手动提供字幕后使用原有「爆款视频拆解」模块。")
                prompt=build_prompt("基于下列转写与画面观察，输出视频智能分析报告：内容摘要、开头钩子、叙事结构、镜头语言、字幕与视觉包装、节奏、受众价值、可复用技巧、衍生选题。严格区分转写事实和画面推断。",f"标题：{title}\n背景：{extra}\n自动转写：{transcript}\n关键帧观察：{vision_text}")
                fallback=f"【转写】\n{transcript or '未获得自动转写'}\n\n【画面观察】\n{vision_text or '未获得自动画面理解'}"
                report=_ai(generate,prompt,fallback)
                st.session_state.video_intel_report=report
                st.session_state.video_intel_meta={"标题":title,"转写":transcript,"画面观察":vision_text,"关键帧数":len(frames)}
        except Exception as exc:
            st.error(f"视频分析未完成：{exc}")
    if st.session_state.get("video_intel_report"):
        report=st.text_area("视频分析报告",st.session_state.video_intel_report,height=500)
        st.caption(f"关键帧：{st.session_state.video_intel_meta.get('关键帧数',0)} 张")
        if st.button("保存视频分析报告"):
            meta=st.session_state.video_intel_meta
            _add(db,"video_reports",{"标题":meta.get("标题"),"报告":report,"转写":meta.get("转写"),"画面观察":meta.get("画面观察")})
            _add(db,"assets",{"素材名称":(meta.get("标题") or "视频")+"｜智能分析","类型":"爆款案例","内容":report,"来源":"视频上传分析"})
            st.success("已保存到视频分析记录和原有素材资产库。")
    if db.get("video_reports"):
        st.markdown("#### 历史分析")
        st.dataframe(pd.DataFrame(db["video_reports"][-20:][::-1]),use_container_width=True,hide_index=True)

def render_advanced(page, db, generate, build_prompt, model, base_url, api_key):
    _db(db)
    if page=="竞品账号研究":
        render_competitors(db,generate,build_prompt)
    elif page=="AI 内容生产流水线":
        render_pipeline(db,generate,build_prompt)
    elif page=="多账号运营与内容日历":
        render_accounts_calendar(db)
    elif page=="飞书数据同步":
        render_feishu(db)
    elif page=="视频智能分析":
        render_video_intelligence(db,generate,build_prompt,model,base_url,api_key)
