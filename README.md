# Remote Conversation

使用 MkDocs 搭建的对话文字流静态站点，通过 GitHub Pages（`gh-pages` 分支）部署。

每条消息展示**语句内容**与**时间**，左右分栏的聊天气泡布局，支持深色模式与移动端。

## 目录结构

```
remote_conversation/
├── mkdocs.yml                     # 站点配置（material 主题）
├── generate.py                    # data/*.json → docs/index.md 生成脚本
├── requirements.txt               # Python 依赖
├── deploy.sh                      # 本地一键部署脚本
├── .github/workflows/deploy.yml   # 定时构建并推送 gh-pages 分支
├── data/                          # 对话数据（由其他主机 git push 提交）
│   └── example.json               # 示例数据，可删除
└── docs/
    ├── css/chat.css               # 聊天气泡样式
    └── index.md                   # 生成产物（已 gitignore，构建时生成）
```

## 数据格式

`data/` 目录下每个 `*.json` 文件为一段会话，按会话开始时间倒序展示：

```json
{
  "title": "会话标题",
  "created_at": "2026-11-27 13:00",
  "messages": [
    {
      "speaker": "user",
      "name": "张三",
      "text": "语句内容，支持多行",
      "time": "2026-11-27 13:00:05"
    },
    {
      "speaker": "assistant",
      "name": "助手",
      "text": "回复内容",
      "time": "2026-11-27 13:00:08"
    }
  ]
}
```

字段说明：

| 字段 | 必填 | 说明 |
|------|------|------|
| `title` | 否 | 会话标题，缺省用文件名 |
| `created_at` | 否 | 会话开始时间，缺省取第一条消息的 `time` |
| `messages` | 是 | 消息数组 |
| `messages[].speaker` | 否 | `"user"` 渲染为右侧气泡，其余值均渲染为左侧 |
| `messages[].name` | 否 | 显示名，缺省为「用户」/「助手」 |
| `messages[].text` | 是 | 语句内容，支持 `\n` 换行，HTML 会被转义 |
| `messages[].time` | 否 | 消息时间戳，展示在气泡下方 |

## 部署

推送到 GitHub 后，在仓库 **Settings → Pages** 中将 Source 设为 `gh-pages` 分支即可。

- **自动部署**：`.github/workflows/deploy.yml` 每 30 分钟（可调 cron）拉取最新提交（即其他主机 push 的最新数据），重新生成并构建站点后推送到 `gh-pages` 分支；push 到 master 时也会触发。
- **手动部署**：本地执行 `./deploy.sh`（生成 → 构建 → `mkdocs gh-deploy` 推送 gh-pages）。

> 本仓库不实现数据拉取与推理逻辑：定时触发时 Actions 的 checkout 即完成对最新数据的拉取。

## 本地开发

```bash
pip install -r requirements.txt
python generate.py
mkdocs serve   # http://127.0.0.1:8000 实时预览
```
