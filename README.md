# 短视频 AI 内容指挥中心（MVP 0.2）

一个优先免费、可部署到 Streamlit Community Cloud 的个人短视频工作台。

## 功能
- 总览仪表盘
- 爆款视频拆解（抖音链接登记 + 字幕/观察笔记分析）
- AI 选题工厂
- 脚本生产中心
- 内容资产库
- 发布复盘
- JSON 备份导入/导出、Excel 导出

## 本地运行
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## 免费云端部署
1. 将本目录上传到 GitHub 仓库（建议 Private）。
2. 登录 https://share.streamlit.io/
3. 选择仓库、分支 main、入口文件 app.py。
4. Deploy。

## AI 模型
左侧边栏支持 OpenAI 兼容接口。需要用户自己的 API Key；API 费用取决于模型供应商。
不要把密钥提交到 GitHub。当前 UI 中输入的密钥只用于当前会话。

## 重要限制
- 抖音链接不会被自动抓取；请粘贴字幕或口播文本，或补充观察笔记。
- 视频上传目前不自动转写或视觉识别。
- Streamlit Cloud 本地文件存储不保证持久化。请定期导出 JSON 备份；后续可接飞书多维表格或 Supabase。
- 本项目不处理登录绕过、验证码绕过或受限内容采集。


## 新增模块（MVP 0.2）
- 竞品账号研究：人工维护公开账号档案，AI 输出定位、内容支柱、差异化机会和观察指标；不自动抓取平台内容。
- AI 内容生产流水线：一次生成选题策略、逐字稿、分镜、拍摄清单和发布包装，并保存到生产项目。
- 多账号运营与内容日历：管理账号档案、排期状态并导出 CSV。
- 飞书多维表格同步：使用飞书自建应用凭证，将本地排期批量写入指定数据表。重复同步可能新增重复行，需人工核对。
- 视频智能分析：尝试使用 FFmpeg 抽取关键帧和音轨，调用兼容的转写与视觉模型。需要可用的 API 服务和模型支持；失败时可回到原有手动字幕拆解流程。

## 更新与数据保护
- 本次更新新增 `advanced_modules.py`，原有功能代码保留；`app.py` 只增加导航和模块入口。
- 旧版 JSON 数据结构会在运行时补充新表，不会主动删除旧表或记录。
- 更新前请在「数据管理」下载 JSON 备份。Streamlit Cloud 本地文件系统并非可靠的长期数据库；生产使用建议接入持久化数据库。
- 飞书同步凭证仅在页面表单输入，不要写入代码、GitHub 或公开仓库。
