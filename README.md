# AI PR Reviewer

AI 辅助代码审查工具，帮助你在开发过程中自动审查代码变更。
<img width="1243" height="508" alt="image" src="https://github.com/user-attachments/assets/19d123b5-c121-472c-914c-ac9fcfdfe1c7" />

## 项目结构

```
ai_pr/
├── backend/              # Python 后端核心
│   ├── src/ai_pr/
│   │   ├── models/      # AI 模型接入 (OpenAI, Anthropic, Ollama)
│   │   ├── reviewers/   # 审查引擎 (代码质量, 安全)
│   │   ├── git/         # Git 操作与 diff 解析
│   │   ├── config/      # 配置管理
│   │   ├── server/      # API 服务
│   │   └── cli.py       # 命令行入口
│   └── pyproject.toml
│
├── vscode-extension/    # VS Code 插件
│   ├── src/
│   │   ├── extension.ts # 插件入口
│   │   ├── client.ts    # 后端通信客户端
│   │   └── reviewView.ts # 结果展示视图
│   └── package.json
│
├── test-repo/           # 测试用 Git 仓库
│   └── (包含示例代码和测试分支)
│
└── docs/                # 文档
```

## 快速开始

### 1. 安装后端

```bash
cd backend
poetry install
cp .env.example .env
# 编辑 .env，填入你的 API keys
```

### 2. 使用 CLI

```bash
# 审查当前变更
poetry run ai-pr review

# 审查暂存的变更
poetry run ai-pr review --staged

# 启动 API 服务
poetry run ai-pr serve
```

### 3. VS Code 插件

```bash
cd vscode-extension
npm install
npm run compile
# 在 VS Code 中按 F5 启动扩展开发主机
```

## 功能特性

- **多模型支持**: OpenAI GPT, Anthropic Claude, Ollama 本地模型
- **综合审查**: 代码质量、安全漏洞、最佳实践
- **Git 集成**: 分析 diff、分支对比
- **CLI + IDE**: 命令行工具 + VS Code 插件

## 测试

使用 `test-repo/` 进行真实场景测试:

```bash
cd test-repo
git checkout feature/bad-code
# 然后运行审查来查看效果
```
