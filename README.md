# 短视频 AI 内容指挥中心（MVP 0.1）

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
