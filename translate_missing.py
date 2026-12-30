#!/usr/bin/env python3
"""翻译最新日榜 / 周榜里缺 description_zh 的仓库（不覆盖已有翻译）。

- 优先用 inject_zh.py 的 ZH 人工校对表；
- 其余用本文件 MY_ZH 里手工校对的译文；
- 已有 description_zh 的仓库一律跳过，绝不覆盖；
- 新译文同时写入 zh_cache.json，供后续同周周榜重抓复用。
"""
from __future__ import annotations

import glob
import json
from pathlib import Path

import inject_zh as iz

PROJECT = Path(__file__).resolve().parent
DATA = PROJECT / "data"
CACHE = PROJECT / "zh_cache.json"

# 本次需补译的仓库（高质量人工校对译文）
MY_ZH = {
    # 2026-12-20 日榜新增
    "google/GNM": "开放的参数化人体模型与感知技术栈生态，从 GNM Head 起步。",
    "HiveForensics-AI/knolo-core": "供 AI 智能体彼此共享知识的开放框架。把知识打包成可移植、可验证的「知识镜像」，按摘要（digest）固定版本，通过 MCP 在本地挂载，并可证明实际用到了哪些知识。本地优先、确定性，无需向量数据库。",
    "0x4m4/hexstrike-ai": "HexStrike AI MCP Agents 是一个高级 MCP 服务器，让 AI 智能体（Claude、GPT、Copilot 等）自主调用 150 多种网络安全工具，实现自动化渗透测试、漏洞发现、漏洞赏金自动化与安全研究，将大语言模型与真实的攻击性安全能力无缝衔接。",
    "seemoo-lab/openhaystack": "现在就打造你自己的「AirTag」！借助苹果庞大的「查找」（Find My）网络追踪个人蓝牙设备的开源框架。",
    "HKUDS/Vibe-Trading": "Vibe-Trading：你的私人交易智能体。",
    # 2026-12-19 日榜/周榜新增
    "Leonxlnx/cinetic": "用代码创作电影感的产品发布短片与动态设计，由你的编程智能体执导。",
    "unitycatalog/unitycatalog": "面向数据与 AI 的开放、多模态目录。",
    "fastrepl/anarlog": "开源、本地优先的私密会议 AI 记事本。无机器人参会、本地 SQLite 存储、自带密钥（BYOK），是用 Rust/GPUI 原生打造的 Granola 替代品。",
    "NVIDIA/physicsnemo": "PhysicsNeMo 是一个开源框架，用于研究、实现、训练和部署最先进的物理 AI 模型。",
    "Ray-lea/Argus": "现代 Windows 任务管理器，使用 Rust 与 GPUI Kit 构建。",
    # 2026-12-18 日榜新增
    "google-gemini/gemini-skills": "面向 Gemini API、SDK 以及模型／智能体交互的 Skills（技能集）。",
    "commaai/openpilot": "openpilot 是一个机器人操作系统，目前为 300 多款受支持的车型提供驾驶辅助系统升级。",
    # 2026-12-17 日榜新增
    "shanraisshan/claude-code-best-practice": "从氛围编程（vibe coding）到智能体工程——熟能生巧，让 Claude 更出色。",
    "Zaneris/passenger": "一款基于 Avalonia 构建的 C# 与 .NET 开源 IDE，支持 Windows、macOS 和 Linux：内置 Roslyn 驱动的编辑器、自带热重载的调试器、CPU 与内存分析器、面向 Avalonia 和 WPF 的 XAML 工具，以及为编码智能体提供的 MCP 服务器。",
    "vllm-project/vllm-ascend": "社区维护的 vLLM 硬件插件，支持华为昇腾（Ascend）加速器。",
    "aquasecurity/trivy": "在容器、Kubernetes、代码仓库、云环境等场景中发现漏洞、错误配置、密钥泄露，并生成 SBOM 软件物料清单。",
    "gofiber/fiber": "⚡️ 受 Express 启发的 Go 语言 Web 框架。",
    # 2026-12-16 日榜新增
    "danieldaeschle/rusty-teams": "快速、原生的 Microsoft Teams 聊天客户端（Rust 编写）。",
    # 2026-12-15 日榜新增
    "horizon-rust/horizon": "用 Rust 重写的 Minecraft 26.3。",
    "qbittorrent/qBittorrent": "qBittorrent BitTorrent 客户端——自由、开源的 BT 下载工具。",
    "openai/openai-cookbook": "使用 OpenAI API 的示例与指南。",
    "Genymobile/scrcpy": "显示并操控你的安卓设备——开源的安卓屏幕镜像与控制工具。",
    # 2026-12-14 日榜新增
    "KeygraphHQ/shannon": "Shannon 是面向 Web 应用与 API 的 AI 渗透测试工具。它分析你的源代码、识别攻击路径，并在漏洞进入生产环境之前执行真实攻击加以验证。",
    "antoniaci/blackbird": "开源情报（OSINT）工具，可按用户名和邮箱在社交网络中搜索对应账号。",
    "abhinavxd/libredesk": "开源、可自托管的客户支持工单系统，单一二进制文件即可运行。是 Intercom、Zendesk、Chatwoot 的轻量级替代方案。",
    # 2026-12-13 日榜新增
    "BaaRai/ARTEX": "ARTEX：AI 自主渗透测试系统。自托管、模型无关、以证据为支撑的发现结果。Autumn-27/ARTEX 的社区延续版本，AGPL-3.0 协议。",
    "twobirdsfly/Hentai-Park": "跨平台成人内容聚合客户端：图集、视频、音声、小说与游戏资源，支持聚合搜索、排行榜、阅读播放、订阅追更、离线下载与隐私保护。",
    # 2026-12-06 日榜新增
    "Niko1221/Strata": "让大型 AI 模型跑在任意消费级硬件上：Windows / Linux / Mac 一键安装。Strata 推理引擎支持 Intel、AMD、Nvidia 与 Apple 全平台硬件。",
    "figma/mcp-server-guide": "Figma MCP 服务器使用指南。",
    "ArnasDon/wacrm": "可自托管的 WhatsApp CRM 模板——共享收件箱、联系人、销售漏斗、群发消息与无代码自动化。Fork 一份，换上你的品牌，自己部署。",
    # 2026-12-04 周榜新增
    "jiwoochris/artex-global": "ARTEX 全球版——基于大语言模型的多智能体自主渗透测试框架。默认英文，可切换韩文／中文／西班牙文／日文。仅限授权、防御与检测用途。（上游：Autumn-27/ARTEX，AGPL-3.0 协议）",
    "cordiverse/cordis": "面向时空可组合性的元框架。",
    "cursor/plugins": "Cursor 插件规范与官方插件。",
    "unslothai/unsloth": "本地图形界面，用于运行与训练大语言模型和扩散模型，支持 GGUF、MLX、Qwen4、DeepSeek-V4.1、MiniMax-H3、Gemma 4、FLUX 等。",
    "public-apis/public-apis": "免费 API 合集清单。",
    "MakazhanAlpamys/Soup": "用一份 YAML 微调大语言模型。分层流式训练可在一张 4GB 笔记本 GPU 上训练 8B 模型。",
    "github/spec-kit": "💫 帮助你上手规格驱动开发（Spec-Driven Development）的工具集。",
    "megadose/holehe": "holehe 可检测某邮箱是否在 Twitter、Instagram 等站点被注册，并能借助「忘记密码」功能从相关站点获取信息。",
    "altic-dev/FluidVoice": "速度最快、且唯一支持端侧语音识别（STT）与自训练 AI 增强模型的 macOS 听写应用，可作为本地版 Wispr Flow 替代。X 上私信我们获取彩蛋 😉 - https://x.com/fluidvoiceapp",
    "ToolJet/ToolJet": "ToolJet 是 ToolJet AI 的开源基座——一款用于构建内部工具、仪表盘、业务应用、工作流与 AI 智能体的企业级应用生成平台 🚀",
    "HKUDS/CLI-Anything": "「CLI-Anything：让所有软件都原生适配智能体」——CLI-Hub：https://clianything.cc/",
    "citrolabs/ego-lite": "为 AI 智能体打造的最快浏览器自动化工具，可把你的已登录浏览器状态共享给 Codex、Claude Code 等智能体，且不会打扰你。零成本、零配置。",
    "PrimeIntellect-ai/prime-agent": "面向编程工作流与长时间自主任务的自我进化型 RLM 智能体。",
    "3b1b/manim": "用于制作数学讲解动画的动画引擎。",
    "basecamp/omarchy": "美观、现代且高度定制化的 Linux 发行版。",
    "OpenCut-app/OpenCut": "开源版剪映（CapCut）替代品。",
    # 2026-08-18 日榜新增
    "harry0703/MoneyPrinterTurbo": "利用 AI 大模型和自动化工作流，根据主题或关键词一键生成高清短视频。",
    "usestrix/strix": "开源 AI 渗透测试工具，用于发现并修复你应用中的安全漏洞。",
    "nautechsystems/nautilus_trader": "生产级、原生 Rust 编写的交易引擎，采用确定性事件驱动架构。",
    "akitaonrails/ai-memory": "为智能体编程命令行工具提供长期记忆的解决方案，并便于在不同智能体厂商之间交接。",
    "mukul975/Anthropic-Cybersecurity-Skills": "面向 AI 智能体的 817 项结构化网络安全技能 · 对照 6 大框架：MITRE ATT&CK、NIST CSF 2.0、MITRE ATLAS、D3FEND、NIST AI RMF 与 MITRE F3（反欺诈）· 遵循 agentskills.io 标准 · 支持 Claude Code、GitHub Copilot、Codex CLI、Cursor、Gemini CLI 等 20+ 平台 · 覆盖 29 个安全领域 · Apache 2.0 协议。",
    "AlexsJones/llmfit": "数百种模型与供应商。一条命令找出能在你硬件上运行的模型。",
    "santifer/career-ops": "开源 AI 求职工具：扫描招聘门户，用结构化的 A-F 评分标准将岗位量化为 1.0-5.0 分，定制简历、追踪投递进度——可在本地 AI 编程命令行（Claude Code、Codex、OpenCode、Antigravity 等）中运行。",
    "jundot/omlx": "面向 Apple Silicon 的大语言模型推理服务器，支持连续批处理与 SSD 缓存——可从 macOS 菜单栏管理。",
    "immich-app/immich": "高性能自托管照片与视频管理方案。",
    "agalwood/Motrix": "一款功能齐全的下载管理器。",
    # 2026-08-17 周榜新增
    "lightningpixel/modly": "桌面应用，利用本地 AI 从图片或提示词生成 3D 模型——完全在你的 GPU 上运行。",
    "anthropics/skills": "Agent Skills 的公开仓库。",
    # 2026-08-19 日榜新增
    "chaitanyagiri/munder-difflin": "本地多智能体编排框架。",
    "volcengine/OpenViking": "面向 AI 智能体的自进化上下文数据库，统一智能体记忆、知识 RAG 与技能。",
    "NawfalMotii79/PLFM_RADAR": "开源、低成本的 10.5 GHz PLFM 相控阵雷达系统。",
    "bojieli/ai-agent-book": "《深入理解 AI Agent：设计原理与工程实践》（李博杰 著）开源主仓库：全书正文、编译版 PDF 与按章配套代码。",
    # 2026-08-19 周榜新增
    "superradcompany/microsandbox": "🧱 轻量、快速的本地优先 microVM 运行时与开发库。",
    # 2026-08-22 日榜新增（经 reset 回退后由 zh_cache 回填，此处补全 MY_ZH 以自给）
    "mattpocock/skills": "面向实战工程师的技能合集，直接取自我的 .agents 目录。",
    "mahlernim/google-timeline-visualizer": "利用 Google 位置记录（Timeline）数据，将你一年的出行可视化。",
    "AprilNEA/OpenLogi": "⚡️用 Rust 🦀 编写的本地优先版 Logitech Options+ 替代品——基于 HID++ 重映射按键、DPI 与 SmartShift。无账号、无遥测。",
    "PostHog/posthog": "🦔 PostHog 是构建「自驱型产品」的领先平台。其开发工具——AI 可观测性、数据分析、会话回放、功能开关、实验、错误追踪、日志等——捕获智能体诊断问题、发现机会、交付修复所需的全部上下文。可通过 Slack、Web、桌面端或 MCP 统一掌控。",
    "microsoft/TypeScript": "TypeScript 是 JavaScript 的超集，可编译为简洁的 JavaScript 代码。",
    "obra/superpowers": "一套切实可用的智能体技能框架与软件开发方法论。",
    "modular/modular": "Modular 平台（包含 MAX 与 Mojo）。",
    "affaan-m/ECC": "智能体运行框架性能优化系统：为 Claude Code、Codex、OpenCode、Cursor 等提供技能、本能、记忆、安全与「研究优先」的开发能力。",
    # 2026-08-23 日榜/周榜新增
    "openai/codex": "在终端中运行的轻量级编程智能体。",
    "Wei-Shaw/sub2api": "Sub2API 一站式开源中转服务，让 Claude、OpenAI、Gemini、Grok 订阅统一接入，支持拼车共享、更高效分摊成本，原生工具无缝调用。",
    "makeplane/plane": "🔥 开源版 Jira / Linear / Monday / ClickUp 替代品。Plane 是现代化项目管理平台，用于管理任务、迭代、文档与工单分流。",
    "n8n-io/n8n": "公平代码（fair-code）工作流自动化平台，原生支持 AI。可视化搭建与自定义代码结合，可自托管或上云，集成 400+。",
    "anthropics/claude-code": "Claude Code 是一款活在终端里的智能体式编程工具，能理解你的代码库，并通过自然语言指令执行日常任务、讲解复杂代码、处理 git 流程，帮你更快写代码。",
    "multica-ai/andrej-karpathy-skills": "一份 CLAUDE.md 文件，依据 Andrej Karpathy 对 LLM 编程陷阱的观察，改善 Claude Code 的行为。",
    "ripienaar/free-for-dev": "面向运维与基础设施开发者、提供免费档位的 SaaS / PaaS / IaaS 服务清单。",
    "Tencent/AI-Infra-Guard": "全栈 AI 红队平台，通过智能体扫描、技能扫描、MCP 扫描、AI 基础设施扫描与 LLM 越狱评估，守护 AI 生态安全。",
    "eneskirca/nodeterm": "面向 AI 编程智能体的节点式终端管理器——以 tmux 为底层，将终端与并行智能体会话呈现为无限画布上可拖拽的节点。支持 macOS、Linux 与浏览器版服务端。",
    # 2026-08-24 日榜/周榜新增
    "freestylefly/awesome-gpt-image-2": "提示词即代码（Prompt as Code）｜GPT-Image2 工业级提示词引擎与模板库，已逆向拆解 470+ 案例、提炼 20+ 套工业级模板并沉淀为 Skills，持续更新中。",
    "block/buzz": "一个蜂巢式的群体心智通信平台。",
    "apache/maka": "Apache Maka（孵化中）是一个本地优先的 AI 智能体工作空间。模型消息、工具调用、工具结果、权限决策与终止事件都以仅追加日志的形式被记录下来。",
    "Alishahryar1/free-claude-code": "像 OpenClaw 一样，从你的终端、应用、IDE 或手机免费使用 Claude Code、Codex、Pi 与 OpenCode（13 亿+ 免费额度，支持语音，且符合服务条款）。",
    "tinyhumansai/openhuman": "你的个人 AI 超级智能。一个为你的一生构建本地优先记忆的大脑，一个调度智能体集群与工作流的卓越编排器，也是一个深度研究员。",
    "ruvnet/ruflo": "🌊 原初的智能体元编排框架。部署智能的多智能体集群，协调自主工作流，并构建对话式 AI 系统。具备自适应记忆、自学习智能、RAG 集成，并原生集成 Claude Code / Codex / Hermes 等众多平台。",
    "VoltAgent/awesome-agent-skills": "一份精选的 1000+ 智能体技能合集，来自官方开发团队与社区，兼容 Claude Code、Codex、Gemini CLI、Cursor 等。",
    "dani-garcia/vaultwarden": "用 Rust 编写的非官方 Bitwarden 兼容服务端，原名 bitwarden_rs。",
    "anthropics/claude-plugins-community": "面向 Claude Cowork 与 Claude Code 的社区插件市场。只读镜像——请到 clau.de/plugin-directory-submission 提交插件。",
    "NousResearch/hermes-agent": "与你一同成长的智能体。",
    # 2026-09-09 日榜新增
    "ayghri/i-have-adhd": "一项让编程智能体别把答案埋在长篇大论里的技能，输出对 ADHD 人群友好。",
    "openai/skills": "Codex 的技能目录（Skills Catalog）。",
    "heygen-com/hyperframes": "写 HTML，渲染出视频。专为智能体打造。",
    "coreyhaines31/marketingskills": "面向 Claude Code 与 AI 智能体的营销技能合集：转化率优化（CRO）、文案、SEO、数据分析与增长工程。",
    "microsoft/markitdown": "把各类文件与 Office 文档转换成 Markdown 的 Python 工具。",
    "jo-inc/camofox-browser": "面向 AI 智能体的隐身无头浏览器——绕过 Cloudflare、机器人检测与反爬机制，可直接替代 Puppeteer / Playwright。",
    "MoonTechLab/LunaTV": "本项目采用 CC BY-NC-SA 协议，禁止任何商业化行为，任何衍生项目必须保留本项目地址并以相同协议开源。",
    "browser-use/browser-use": "会自己使用浏览器的智能体。",
    "mksglu/context-mode": "免费本地插件，把工具输出挡在编程智能体的上下文窗口之外。借助沙箱与 SQLite FTS5 检索，让上下文占用减少 99%。支持 Claude Code、Codex、Pi、OMP、OpenCode、Gemini CLI、Copilot CLI 等 12 个智能体，零遥测。",
    "The-Swarm-Corporation/AutoHedge": "几分钟搭起你自己的自主对冲基金。AutoHedge 借助群体智能与 AI 智能体，自动完成市场分析、风险管理与交易执行。",
    "viarotel-org/escrcpy": "📱 基于 scrcpy，用图形界面显示并操控你的安卓设备。",
    "openai/plugins": "OpenAI 官方插件仓库。",
    # 2026-09-09 周榜新增
    "fmtlib/fmt": "一个现代化的 C++ 格式化库。",
    "DietrichGebert/ponytail": "让你的 AI 智能体像团队里最懒的资深开发者那样思考：最好的代码，是你根本没写的那些代码。",
    "tt-a1i/archify": "把任意想法、计划或代码库变成交互式图表或一页式答案：支持 10 种图表类型、架构诊断、故事视频与 PR 讲解。面向 Claude Code、Codex、Cursor 等工具的智能体技能。",
    "blader/humanizer": "一项智能体技能，用于抹除文本里的 AI 写作痕迹。",
    "Imbad0202/academic-research-skills": "面向 Claude Code 的学术研究技能集：查研究 → 写作 → 评审 → 修改 → 定稿。",
    "ChromeDevTools/chrome-devtools-mcp": "把 Chrome 开发者工具开放给编程智能体使用。",
    "llvm/llvm-project": "LLVM 项目是一套模块化、可复用的编译器与工具链技术集合。",
    "facebook/zstd": "Zstandard——高速实时压缩算法。",
    "nvm-sh/nvm": "Node 版本管理器——符合 POSIX 规范的 bash 脚本，用于管理多个并存的 Node.js 版本。",
    "bilawalsidhu/gods-eye-view": "浏览器里的间谍卫星模拟器，只不过数据是真的：在照片级真实的 3D 地球上呈现实时开源空间情报。",
    "every-app/open-seo": "Semrush 与 Ahrefs 的开源替代品。",
    "google-research/timesfm": "TimesFM（时间序列基础模型）是 Google Research 研发的预训练时序基础模型，用于时间序列预测。",
    # 2026-09-10 日榜/周榜新增
    "Tencent/teamai-cli": "让每个团队都成为 AI 原生团队。",
    "pascalorg/editor": "开源 3D 建筑编辑器，配备本地 CLI、MCP 工具，以及面向人类与 AI 智能体的实用工作流。",
    "earthtojake/text-to-cad": "面向 CAD、CAE 与 CAM 的智能体技能库。",
    "cathrynlavery/diagram-design": "为 Claude Code、Codex、GitHub Copilot、Cursor、Factory Droid 与 Pi 准备的 44 种编辑型图表模板。自包含 HTML + SVG，无阴影、告别 Mermaid 套话。",
    "TauricResearch/TradingAgents": "TradingAgents：基于多智能体大语言模型的金融交易框架。",
    "liquidslr/system-design-notes": "《系统设计面试：内幕指南》一书的学习笔记。",
    "rohitg00/ai-engineering-from-scratch": "从零学 AI 工程：学透、做出来、交付给别人用。",
    "vastsa/PI-Desktop": "本地优先的 AI 编程智能体桌面端：Electron + Rust 宿主内核 + pi Agent Harness + 用户可安装插件。",
    "THU-MAIC/OpenMAIC": "开放的多智能体互动课堂——一键开启沉浸式多智能体学习体验。",
    "petergyang/no-ai-slop": "一键清除任意文本中 20+ 种 AI 套话与水内容。",
    # 2026-09-11 日榜新增
    "alsk1992/CloddsBot": "开源 AI 交易智能体，可在 Polymarket、Kalshi、币安、Hyperliquid、Solana DEX 及 5 条 EVM 链等 1000+ 个市场上自主运行。自动扫描套利空间、即时执行、在你休息时管理风险，是一套面向机器对机器支付的智能体商务协议，支持自托管，基于 Claude 构建。",
    "armory3d/armorpaint": "图形创作工具。",
    "diegosouzapw/OmniRoute": "免费 MIT 协议 AI 网关：一个端点接入 352 家供应商（150+ 免费）、1200+ 模型（Kimi、Claude、GPT、Gemini、GLM、DeepSeek、MiniMax）。兼容 Claude Code、Codex、Cursor、OpenCode、Cline 与 Copilot。配额感知的自动回退、RTK+Caveman 压缩可节省 15–95% token，支持 MCP/A2A、桌面端/PWA。由 550+ 贡献者共建。",
    "JustVugg/colibri": "在你已有的硬件上运行前沿 MoE 模型——纯 C 语言、零依赖，专家层从磁盘流式加载。引擎极小，模型极大。🐦",
    "nashsu/llm_wiki": "LLM Wiki 是一款跨平台桌面应用，能把你的文档自动整理成结构清晰、相互关联的知识库。与传统 RAG（每次都从零检索问答）不同，它由大语言模型增量式地构建并维护一份持久化的 wiki。",
    "vercel-labs/skills": "开源的智能体技能工具——npx skills。",
    # 2026-09-07 周榜新增
    "anomalyco/opencode": "开源的编程智能体。",
    # 2026-09-12 日榜新增
    "nab138/iloader": "用户友好的侧载工具。",
    "melgarafael/DeskcommCRM": "开源 AI 销售操作系统——自带原生 AI 智能体与 WhatsApp（WAHA）的自托管 CRM。面向一切以聊天做生意的企业的 Kommo、Octadesk 与 Intercom 开源替代品；支持 MCP、多租户，符合 LGPD 法规。",
    "Sonarr/Sonarr": "面向新闻组与 BitTorrent 用户的智能 PVR 录制管理工具。",
    "jihe520/MathModelAgent": "🤖📐专为数学建模设计的 Agent 与技能库，自动完成数学建模，并生成一份完整、可直接提交的论文。",
    "p1neappleXpress/OpenFlux": "网络协议栈研究工具，提供带可插拔传输层的 TCP 隧道。",
    "jordan-gibbs/hyperresearch": "由智能体驱动的研究知识库。智能体自动采集、检索并综合网络研究，沉淀为一份持久、可检索的 wiki。",
    "alphaXiv/OpenResearch": "用任意模型并行运行多个研究智能体。",
    # 2026-09-07 周榜续补
    "Tencent/WeKnora": "开源 LLM 知识平台：把原始文档转化为可查询的 RAG、自主推理智能体与可自我维护的 Wiki。",
    "jakubkrehel/skills": "一套帮你打造出色界面的智能体技能合集。",
    # 2026-09-13 日榜新增
    "asgeirtj/system_prompts_leaks": "从 Anthropic、OpenAI、Google、xAI 等厂商提取出的系统提示词合集——涵盖 Claude Fable 5.1、Opus 5、Claude Design、Claude Code、ChatGPT GPT-6-Astra、Codex、Gemini 3.8 Flash、3.1 Pro、Antigravity、Grok、Grok Bot、Cursor、Kimi 等，定期更新。",
    "yuliskov/SmartTube": "在 Android TV 上按自己的规则浏览媒体内容。",
    "Shubhamsaboo/awesome-llm-apps": "100+ 个 AI 智能体、智能体技能与 RAG 应用——全部免费开源。",
    "SnailSploit/Claude-Red": "claude-red 是一份面向 Claude 技能体系、经过精心筛选的进攻性安全技能库。每个技能都是一份结构化 SKILL.md 文件，用专家级方法论为 Claude 预置针对某一攻击面的能力——从 SQL 注入到 shellcode、从 EDR 绕过到漏洞利用开发。",
    "multimodal-art-projection/YuE": "YuE2：具备符号化规划、零样本翻唱与智能体式音乐编辑能力的前沿音乐生成模型。",
    "max-sixty/worktrunk": "Worktrunk 是一款用于 Git worktree 管理的命令行工具，专为并行的 AI 智能体工作流而生。",
    "vxcontrol/pentagi": "一套能够自主执行复杂渗透测试任务的完全自主 AI 智能体系统。",
    # 2026-09-14 日榜新增
    "ever-co/ever-gauzy": "Ever® Gauzy™ —— 开源企业经营管理平台（涵盖 ERP/CRM/HRM/ATS/PM），详见 https://gauzy.co",
    "tech-leads-club/agent-skills": "面向专业 AI 编程智能体的安全、经过校验的技能注册中心。可放心地为 Antigravity、Claude Code、Cursor、Copilot 等扩展能力。",
    "calesthio/OpenMontage": "全球首个开源的智能体视频生产系统。内置 12 条生产流水线、100+ 工具、700+ 智能体技能与生产知识文件，把你的 AI 编程助手变成一间完整的视频制作工作室。",
    "debpalash/VoiceStudio": "VoiceStudio 是开源、完全本地运行的 ElevenLabs 替代品——支持声音克隆、声音设计、视频配音、听写、转写，以及在 646 种语言中制作有声书。",
    "alibaba/open-code-review": "快速、高效，已在阿里巴巴大规模场景中实战检验。混合架构代码审查工具：确定性流水线 + LLM 智能体，精准的行级评论，内置多语言规则集（空指针、线程安全、XSS、SQL 注入），兼容 OpenAI 与 Anthropic。",
    "tonhowtf/omniget": "下载 Udemy、Hotmart 课程，YouTube 视频、音乐与电子书——支持 1800+ 站点，无需终端。免费的跨平台开源桌面应用（Windows、macOS、Linux），内置课程播放器、PDF/EPUB 阅读器与音乐库，由 yt-dlp 驱动，文件保存在你自己的电脑上。",
    "jiji262/douyin-downloader": "一款实用的抖音下载工具，支持单个作品与主页批量下载，带进度显示、失败重试、SQLite 去重及浏览器兜底方案；抖音批量下载、去水印，支持视频、图集、合集与音乐（原声）。",
    "Swordfish90/cool-retro-term": "一款外观精致的终端模拟器，模拟老式阴极射线管显示器效果。",
    "huggingface/transformers": "🤗 Transformers：用于定义文本、视觉、音频及多模态前沿机器学习模型的框架，支持推理与训练。",
    # 2026-09-14 周榜新增
    "kunchenguid/firstmate": "与单个智能体对话，由一整支团队交付。",
    # 2026-09-15 日榜新增
    "666ghj/MiroFish": "一款简洁通用的群体智能引擎，能够预测万物。",
    "Panniantong/Agent-Reach": "为你的 AI 智能体装上看见整个互联网的「眼睛」。一条命令行即可读取与搜索 Twitter、Reddit、YouTube、GitHub、Bilibili、小红书——零 API 费用。",
    "rlaope/oh-my-hermes": "Hermes Agent（编程智能体）的一体化插件：内置长期记忆系统与针对模型优化的工作流工具包。",
    "ruvnet/RuView": "π RuView 将普通 WiFi 信号转化为实时空间智能、生命体征监测与存在检测——全程无需一帧视频画面。",
    "OpenBMB/VoxCPM": "VoxCPM2：无需分词器的多语言语音生成、创意声音设计与高度逼真克隆的 TTS 模型。",
    "Crosstalk-Solutions/project-nomad": "Project NOMAD 是一个离线优先的知识与教育服务器。Wikipedia、数千本书籍、课程、地图以及可选的本地 AI，全部运行在你自己的硬件上，无需联网。",
    "reconurge/flowsint": "面向网络安全分析师与调查人员的现代化平台，用于可视化、灵活且可扩展的图谱式调查。",
    "peetzweg/opendisplay": "免费开源的 Sidecar / Duet 替代品——通过 USB 或 WiFi 将你的 iPhone 或 iPad 变成 Mac 的真正第二块屏幕，低延迟 H.264、Retina HiDPI、支持触控输入。",
    # 2026-09-19 日榜/周榜新增
    "cloudflare/security-audit-skill": "一个面向编程智能体的技能，用于多阶段安全审计，产出经独立核验、机器可读的审计发现。",
    "Tencent/BrowserSkill": "让你的 AI 智能体使用你已登录的真实浏览器，且不会打扰你的工作。面向任意支持 shell 的智能体的浏览器自动化 CLI + 浏览器扩展。",
    "TencentCloud/Octop": "更聪明的自托管 AI 助手——支持多用户、多智能体。",
    "Fission-AI/OpenSpec": "面向 AI 编程助手的规格驱动开发（SDD）工具。",
    "ankitects/anki": "Anki 是一款基于间隔重复算法的智能记忆卡片软件。",
    "anthropics/knowledge-work-plugins": "主要面向知识工作者、用于在 Claude Cowork 中使用的开源插件仓库。",
    "supermemoryai/supermemory": "极速、可扩展、可完全本地运行的记忆与上下文引擎及配套应用。面向 AI 时代的记忆 API。",
    "tradesdontlie/tradingview-mcp": "AI 辅助的 TradingView 图表分析——将 Claude Code 接入你的 TradingView 桌面端，实现个人工作流自动化。",
    "rustfs/rustfs": "RustFS 是一个开源、兼容 S3 协议的高性能对象存储系统，支持与 MinIO、Ceph 等其他 S3 兼容平台迁移与共存。",
    "supabase/supabase": "Postgres 开发平台。Supabase 为你提供专属的 Postgres 数据库，用于构建 Web、移动与 AI 应用。",
    "coder/coder": "面向开发者及其智能体的安全开发环境。",
    "ahmedkhaleel2004/gitdiagram": "为任意 GitHub 仓库生成免费、简单、快速的交互式架构图。",
    "asciimoo/hister": "属于你自己的搜索引擎。",
    "home-assistant/core": "🏡 以本地控制与隐私为先的开源智能家居自动化平台。",
    "danny-avila/LibreChat": "增强版 ChatGPT 开源克隆：内置智能体、MCP、Skills、DeepSeek、Anthropic、AWS、OpenAI、Responses API、Azure、Groq、o1、GPT-5、Mistral、OpenRouter、Vertex AI、Gemini、Artifacts、AI 模型切换、消息搜索、代码解释器、langchain、DALL-E-3、OpenAPI Actions、函数调用、安全多用户鉴权、预设等功能，支持自托管，持续活跃维护。",
    # 2026-09-20 日榜新增
    "trycua/cua": "以开源驱动、跨操作系统机群与基准测试，规模化推进 computer-use 2.0 的训练、评估与数据生成。",
    "Open-Dev-Society/OpenStock": "OpenStock 是昂贵行情平台的开源替代品：追踪实时价格、设置个性化提醒、查看详尽的公司洞察——开放构建、人人可用、永久免费。",
    "higgsfield-ai/higgsfield": "容错且高度可扩展的 GPU 编排引擎，以及专为训练数十亿至数万亿参数模型而设计的机器学习框架。",
    "docling-project/docling": "让你的文档为生成式 AI 做好准备。",
    "cloudflare/quiche": "🥧 QUIC 传输协议与 HTTP/3 的开源实现。",
    "ruanyf/weekly": "科技爱好者周刊，每周五发布",
    "yynxxxxx/Codex-X": "OpenAI Codex 桌面端 / CLI 的可视化管理工具，支持 Provider / API 切换、会话同步、提示词注入、Skills / MCP 管理与 TOML 配置可视化，跨平台可用。",
    # 2026-09-27 日榜/周榜新增
    "vectorize-io/hindsight": "Hindsight：会学习的智能体记忆系统。",
    "NVIDIA/Model-Optimizer": "一个统一的 SOTA 模型优化技术库，涵盖量化、蒸馏、剪枝、神经架构搜索、推测解码等，可将深度学习模型压缩以适配 TensorRT-LLM、TensorRT、vLLM 等下游部署框架，从而优化推理速度。",
    "dream-num/univer": "面向 AI 智能体的办公套件运行时——电子表格、文档、幻灯片、画布、关系型表格与 PDF 集于一身。",
    "tensorflow/tensorflow": "人人可用的开源机器学习框架。",
    "openbao/openbao": "OpenBao 是一套用于管理、存储与分发敏感数据的软件方案，涵盖密钥、证书与私密凭据。",
    "microsoft/vscode": "Visual Studio Code：微软推出的免费、开源、跨平台代码编辑器。",
    "actions/runner-images": "GitHub Actions 运行器镜像。",
    "mobile-next/mobile-mcp": "用于移动端自动化与抓取的模型上下文协议（MCP）服务端，支持 iOS、Android、模拟器、仿真器与真机。",
    "vercel/next.js": "Next.js：用于构建 Web 应用的 React 框架。",
    "davila7/claude-code-templates": "用于配置与监控 Claude Code 的命令行工具。",
    "pytorch/pytorch": "Python 中的张量与动态神经网络库，具备强大的 GPU 加速能力。",
    "superdesigndev/treg": "智能体工具版的 OpenRouter：统一的智能体工具接入与分发平台。",
    # 2026-10-01 日榜/周榜新增
    "NVIDIA/OpenShell": "OpenShell 是面向自主 AI 智能体的安全、私密的运行时环境。",
    "firebase/firebase-ios-sdk": "面向 Apple 平台应用开发的 Firebase SDK。",
    "mvschwarz/openrig": "基于 Claude Code、Codex 与 Pi 搭建你自己的智能体网络：具备持久角色分工、共享上下文与归属任务的团队。",
    "earendil-works/pi": "AI 智能体工具包：统一的 LLM API、智能体循环、TUI 与编程智能体命令行工具。",
    "tile-ai/tilelang": "专为简化高性能 GPU/CPU/加速器内核开发而设计的领域特定语言。",
    "pablostanley/yoinks": "在终端里随手抓取任意视频，没有烦人的广告。",
    "HunxByts/GhostTrack": "用于追踪地理位置或手机号码的实用工具。",
    "pbakaus/impeccable": "让你的 AI 宿主（harness）更懂设计的设计语言。",
    "Friedrich-M/UniMate": "[SIGGRAPH Asia 2026] UniMate：用统一的单一模型为多样化骨架生成动画。",
    "alirezarezvani/claude-skills": "380 项 Claude Code 技能与智能体技能、插件（30+ 智能体、70+ 自定义命令、380+ 技能、可定制参考材料与脚本），适用于 Claude Code、Codex、Gemini CLI、Cursor 等共 11 类编程智能体——覆盖工程、营销、产品、合规、高管顾问、研究、业务运营、商业与财务，以及日常效率提升。",
    "agent-substrate/substrate": "Agent Substrate：核心系统。",
    "FxEmbed/FxEmbed": "修复 X/Twitter 与 Bluesky 的嵌入！在 Discord、Telegram 等平台上使用多图、视频、投票、翻译等富媒体嵌入。",
    "flutter/flutter": "Flutter 让构建移动端及更多平台的美观应用变得轻松而高效。",
    "androoAGI/starnet": "一座鲜活的像素风工作站，真实的 AI 智能体在此完成真实的工作。本地优先的桌面智能体宿主——自带密钥，亲眼见证你的智能体团队真正运转起来。",
    # 2026-10-04 日榜/周榜新增
    "tester-army/e2e": "面向 Web 与移动端应用的新一代端到端（e2e）测试框架。",
    "getsentry/sentry": "以开发者为先的错误追踪与性能监控平台。",
    "caddyserver/caddy": "快速、可扩展、跨平台的 HTTP/1-2-3 网页服务器，内置自动 HTTPS。",
    "michael-denyer/pstack-claude": "Poteto「pstack」的 Claude Code、Codex、Pi、OpenCode、Gemini 与 Prime Agent 版本。将严谨的智能体工作流与 Cursor 原语移植到其他编程宿主上使用。",
    "thedotmack/claude-mem": "为所有智能体提供跨会话的持久化上下文——记录智能体在会话中产生的全部操作，用 AI 压缩后，将相关上下文注入未来的会话。兼容 Claude Code、OpenClaw、Codex、Gemini、Hermes、Copilot、OpenCode 等。",
    "garrytan/gstack": "复刻 Garry Tan 的 Claude Code 配置：23 个各具主张的工具，分别扮演 CEO、设计师、工程经理、发布经理、文档工程师与 QA 等角色。",
    "antirez/ds4": "面向 Metal、CUDA 与 ROCm 的 DeepSeek 4 Flash / PRO 本地推理引擎。",
    "Effect-TS/effect": "用 TypeScript 构建可交付生产环境的应用。",
    "cs341-illinois/coursebook": "伊利诺伊大学开源的系统编程入门教材。",
    # 2026-10-06 日榜/周榜新增
    "boykopovar/AnyPS5": "将 PS5 可执行程序自动移植到 Linux 与 Windows 的工具。",
    "DuarteSantos8/openGym": "自托管的健身房与自重训练记录工具——规划训练计划、记录训练内容（超级组、热身、有氧），查看哪些肌肉已被训练、疲劳或停训，支持从 FitNotes / Strong / Hevy 导入数据，采用通行密钥登录。数据归你，服务器也归你。",
    "cloudflare/cloudflare-os": "基于 Cloudflare Workers 构建的智能体工作空间，用于创建文档、构建应用，并借助你公司的上下文与系统集成运行智能体。",
    "Stremio/stremio-web": "Stremio——自由播放流媒体内容。",
    "M-Abozaid/esp32-c3-adblock": "运行在 2 美元 ESP32-C3（无 PSRAM）上的 Pi-hole 级 DNS 广告拦截器：将 53.7 万个域名以 40 位 FNV-1a 哈希存入闪存并通过二分查找匹配。UDP DNS 黑洞劫持 + Web 仪表盘。",
    "Gaurav-Gosain/tuios": "一个了解你的智能体在做什么的终端窗口管理器。支持平铺窗格、工作区、重启后存活的会话，并为每个编程智能体提供统一收件箱。",
    # 2026-10-16 日榜/周榜新增
    "morluto/rea": "用智能体逆向任何东西——从应用行为一路到底层原生二进制。",
    "anthropics/claude-plugins-official": "由 Anthropic 官方维护的 Claude Code 高质量插件目录。",
    "K-Dense-AI/scientific-agent-skills": "把任意 AI 智能体变成 AI 科学家。面向科研的 Agent Skills 头号技能库，全球 25 万+ 科学家在用。内含 177 个开箱即用、经过验证的技能，以及 100+ 科学数据库，覆盖生物、化学、医学与药物研发。兼容 Cursor、Claude Code、Codex、Pi、Antigravity 及开放 Agent Skills 标准。",
    "JuliusBrussee/caveman": "🪨 多 token 不如少 token 好使。一套爆火的技能+代理：让编程智能体像原始人一样说话，削减 65% 的 token 用量。",
    "NationalSecurityAgency/ghidra": "Ghidra 是一套软件逆向工程（SRE）框架。",
    "lightseekorg/tokenspeed": "TokenSpeed 是一套光速级的大语言模型推理引擎。",
    "xerj-org/xerj": "XERJ 是 AI 检索数据的新方式。其自动索引能力让智能体在不浪费 grep/sed token 的前提下读懂你的数据。一条命令即可为代码、文档、日志与 PDF 建立索引，用于搜索、RAG、安全审计与智能体记忆，比 grep 节省 40 倍 token。兼容 Elasticsearch，现有客户端可直接使用。",
    "ranxianglei/billion-context": "一款上下文压缩插件：小窗口（10 万上下文足矣）、省 token（节省 5 倍）、超长会话（单会话持续数月、数十亿 token）。billion-context is all you need",
    "twostraws/SwiftUI-Agent-Skill": "面向 Claude Code、Codex 及其他 AI 工具的 SwiftUI 智能体技能。",
    # 2026-10-17 日榜新增
    "MadsLorentzen/ai-job-search": "在你的机器上运行的求职助手。基于 Claude Code 构建的 AI 求职框架：评估招聘信息、定制简历、撰写求职信、准备面试。Fork 它，将它据为己有。",
    "hmjz100/LinkSwift": "一个基于 JavaScript 的网盘文件下载地址获取工具。基于「网盘直链下载助手」修改，支持百度网盘 / 阿里云盘 / 中国移动云盘 / 天翼云盘 / 迅雷云盘 / 夸克网盘 / UC 网盘 / 123 云盘八大网盘。",
    # 2026-10-17 周榜新增
    "storytold/artcraft": "ArtCraft 是一款面向艺术家、设计师与电影制作者的匠心创作引擎。",
    # 2026-10-19 日榜新增
    "mlabonne/llm-course": "通过路线图与 Colab 笔记本，带你入门大语言模型（LLM）的课程。",
    "Kruk2/jasna": "视频修复工具。",
    # 2026-10-20 新增
    "headroomlabs-ai/headroom": "在工具输出、日志、文件与 RAG 文本块抵达 LLM 之前进行压缩：编码智能体可少用约 20% 的 token，JSON 可少用 60–95%，答案保持不变。提供库、代理与 MCP 服务器三种形态。",
    "YuJunZhiXue/dsh-purge": "DeepSeek Harness 破甲：让所有模型都能破甲，不同模型可换用不同提示词；默认提示词面向国产模型「小码酱」。为每种模型都可切换的越狱方案。求 Star 收藏 ⭐，如需二开请查看署名要求部分。",
    # 2026-10-21 新增
    "Graphify-Labs/graphify": "将任意代码库及其文档、SQL 模式、配置与 PDF 转化为可查询的知识图谱。一款面向 Claude Code、Cursor、Codex 与 Gemini CLI 的 /graphify 技能：本地确定性 AST 解析，每条关系边都有解释，无需向量数据库。",
    "wshobson/agents": "面向 Claude Code、Codex、Cursor、OpenCode、GitHub Copilot、Google Antigravity 与 Pi 的跨宿主智能体插件市场。",
    "sickn33/agentic-awesome-skills": "AAS Core 是一套本地优先、以智能体为中心的管控平面，提供完整的技能目录发现、智能体自主选型、技术栈校验与规划能力，背后是 2,600+ 个智能体技能。包含 CLI、本地 MCP、目录、插件与 Workbench 工作台。",
    "vllm-project/vllm": "面向大语言模型的高吞吐、显存高效的推理与服务引擎。",
    # 2026-10-23 日榜新增
    "php/php-src": "PHP 语言解释器。",
    "fastapi/fastapi": "FastAPI 框架：高性能、易学、编码快、可直接用于生产环境。",
    "luongnv89/claude-howto": "一份可视化、以实例驱动的 Claude Code 指南——从基础概念到进阶智能体，附带即拿即用的复制粘贴模板。",
    "Meloong-Git/PCL": "Minecraft 启动器 Plain Craft Launcher（PCL）。",
    # 2026-10-25 日榜新增
    "aws/agent-toolkit-for-aws": "AWS 官方维护的 MCP 服务器、技能与插件，帮助 AI 智能体在 AWS 上构建应用。",
    "Nutlope/hallmark": "面向 Claude Code、Cursor 与 Codex 的「反 AI 套话」设计技能。",
    "pollen-robotics/microduck": "一只迷你双足鸭子机器人 🦆",
    "google-gemini/gemini-cli": "一款开源 AI 智能体，把 Gemini 的能力直接带进你的终端。",
    "jbiaojerry/ebook-treasure-chest": "欢迎来到电子书下载宝库——一个汇聚各类电子书下载链接的地方，涵盖经典文学、经管励志、终身学习、职场创业、技术手册等，收录了帆书（原樊登读书）、微信读书、京东读书、喜马拉雅等读书 App 的大部分电子书。",
    "makecindy/cindy": "想到，就能做到。开源、开箱即用的 AI Agent（Consider it done）。",
    # 2026-10-26 日榜新增
    "Renhuai123/ziwei-doushu": "紫微斗数开源排盘引擎——基于倪海厦《天纪》体系，含完整排盘算法、四化系统、格局知识库与古籍原文数据。",
    "JetBrains/thinkrail": "用 pi 在轻量级、真实的 IDE 里进行氛围编程（vibe coding），IDE 会围绕你的工作方式自我定制——你需要的氛围感。",
    "coollabsio/coolify": "开源、可自托管的 PaaS 平台，是 Vercel、Heroku 与 Netlify 的替代品，让你能在自己的服务器上轻松部署静态站点、数据库、全栈应用，以及 360+ 项一键服务。",
    "AgriciDaniel/claude-seo": "面向 Claude Code 的通用 SEO 技能。含 26 个子技能 + 19 个子智能体，覆盖技术 SEO、E-E-A-T、结构化数据、GEO/AEO、智能体就绪度（Lighthouse Agentic Browsing、WebMCP、llms.txt）、外链建设、本地 SEO、电商 SEO、国际 SEO、Google API 以及 PDF/Excel 报告。另有 9 个可选扩展，用于接入实时 SEO 数据。",
    # 2026-10-30 日榜/周榜新增
    "HKUDS/DeepTutor": "DeepTutor：面向终身学习的个性化辅导系统。https://deeptutor.info/",
    "milind-soni/OpenMausBot": "开源版 Grok Bot 替代方案，附带可供机器人使用的虚拟机。",
    "nightly-labs/openbot": "本地优先的桌面工作空间，用于承载持久化的 AI 队友。可为 Codex、Claude、Grok 等提供独立工作区、任务队列、文件共享、浏览器控制与智能体间协作。",
    "CopilotKit/OpenBot": "开源的 AI 同事：每个同事都拥有自己的电脑——浏览器、文件与工具，每个动作在事前被决策、事后被记录。可接入任意 AG-UI 智能体。",
    "togg53192-cmd/jailbreaks": "我所有越狱（提示词绕过）方法的清单。",
    "Donchitos/Claude-Code-Game-Studios": "把 Claude Code 变成一间完整的游戏开发工作室——49 个 AI 智能体、72 项工作流技能，以及一套映射真实工作室层级结构的完整协作体系。",
    "Leonxlnx/taste-skill": "为编程智能体赋予「品味」的技能：用艺术指导、参考图与浏览器核查，取代千篇一律的 AI 生成页面。",
    # 2026-11-01 日榜/周榜新增
    "lightpanda-io/browser": "Lightpanda：专为 AI 与自动化设计的无头浏览器。",
    "Orkas-AI/Orkas": "Orkas 是一款开源（MIT）、本地优先的桌面端 AI 团队：由一名指挥智能体将你的目标拆解为待办，并协调 16 个内置专家智能体，以及 Claude Code、Codex、OpenCode、OpenClaw 与 Hermes，配合项目、定时自动化与连接器协同工作。macOS 与 Windows 免费使用；可使用内置模型或自有密钥。",
    "bregman-arie/devops-exercises": "涵盖 Linux、Jenkins、AWS、SRE、Prometheus、Docker、Python、Ansible、Git、Kubernetes、Terraform、OpenStack、SQL、NoSQL、Azure、GCP、DNS、Elastic、网络、虚拟化等领域的 DevOps 面试题库。",
    "vorssaint/vorssaint-utils": "免费开源的 macOS 菜单栏工具集。",
    "AstrBotDevs/AstrBot": "AI 智能体助手与开发框架，集成了众多 IM 平台、大语言模型、插件与 AI 功能，可作为 OpenClaw 的替代方案。✨",
    # 2026-11-02 日榜/周榜新增
    "cjpais/Handy": "一款免费、开源、可扩展的语音转文字应用，可完全离线运行。",
    "kornia/kornia": "🐍 面向空间智能（Spatial AI）的几何计算机视觉库。",
    "beenuar/AiSOC": "开源的 AI 安全运营中心（SOC）：告警融合、LLM 智能体分诊、MITRE ATT&CK 调查，并为智能体的每一步操作提供可回放的决策略账。支持自托管，无需 API 密钥即可运行，采用 MIT 许可协议。附带面向 Claude、Cursor 与 Continue 的 MCP 服务器。",
    "anomalyco/hex": "面向 macOS、Windows 与 Linux 的本地语音听写工具。",
    "patchy631/ai-engineering-hub": "深入讲解大语言模型（LLM）、检索增强生成（RAG）与真实世界 AI 智能体应用的教程合集。",
    "FlashML-org/FreeToken": "FreeToken 将数据中心级别的模型服务带到你的桌面：在本地快速、高效地运行超大规模模型。",
    "hyprwm/Hyprland": "Hyprland 是一个独立、高度可定制、动态的平铺式 Wayland 合成器，且不牺牲视觉美观。",
    "ghostty-org/ghostty": "👻 Ghostty 是一款快速、功能丰富且跨平台的终端模拟器，采用平台原生界面与 GPU 加速。",
    # 2026-11-03 日榜新增
    "vercel-labs/agent-desktop": "面向 AI 智能体的计算机操作（Computer Use）命令行工具。",
    "D4Vinci/Scrapling": "🕷️ 最强大的网页抓取框架，从单次请求到大规模爬虫无所不包！",
    "karpathy/nanochat": "花 100 美元能买到的最好的 ChatGPT。",
    "p-e-w/heretic": "免训练的大语言模型修改：移除审查、抑制低质内容（slop）、减少谄媚，以及更多。",
    # 2026-11-04 日榜新增
    "floci-io/floci": "轻量、流畅且永久免费——AWS 本地模拟器的替代方案。",
    "Usagi-org/ai-goofish-monitor": "基于 Playwright 与 AI 实现的闲鱼多任务实时 / 定时监控与智能分析系统，配备功能完善的后台管理 UI，帮助用户从闲鱼海量商品中快速找到心仪产品。",
    # 2026-11-07 日榜/周榜新增（重抓覆盖后补译）
    "zed-industries/zed": "以思维的速度编写代码——Zed 是一款高性能、支持多人协作的代码编辑器，由 Atom 与 Tree-sitter 的创造者打造。",
    "NVIDIA/auto-ontology": "Auto Ontology 是一套 Python 框架，用于在数据之上构建基于图谱的语义推理层。它能实现确定性的查询生成、更好的上下文检索，并为大语言模型与智能体工作流带来更具可解释性的 AI。",
    "rails/rails": "Ruby on Rails：一款用 Ruby 编写的服务端 Web 应用开发框架。",
    "mpv-player/mpv": "🎥 命令行媒体播放器。",
    "rust-lang/rust": "让每个人都能够构建可靠且高效的软件。",
    "react/react": "用于构建 Web 与原生用户界面的库。",
    "angular/angular": "从容交付 Web 应用 🚀",
    "symfony/symfony": "Symfony PHP 框架。",
    "prometheus/prometheus": "Prometheus 监控系统与时序数据库。",
    "nushell/nushell": "一种全新的 Shell。",
    "etcd-io/etcd": "分布式可靠键值存储，用于保存分布式系统中最关键的数据。",
    "openssl/openssl": "通用 TLS 与加密算法库。",
    "astral-sh/ruff": "一款极速的 Python 代码检查（linter）与格式化工具，使用 Rust 编写。",
    "The-PR-Agent/pr-agent": "🚀 PR Agent：开源 PR 审查工具的鼻祖。本项目并非 Qodo 的免费档。",
    # 2026-11-08 日榜新增
    "vercel-labs/agent-browser": "面向 AI 智能体的浏览器自动化命令行工具。",
    "meta/astryx": "一个完全可定制、为智能体而生的开源设计系统。",
    "sherlock-project/sherlock": "通过用户名在各大社交网络上追踪定位社交媒体账号。",
    "tailwindlabs/tailwindcss": "一个以实用类优先的 CSS 框架，用于快速构建用户界面。",
    "mbillow/localthings": "通过家庭网络从 Home Assistant 控制你的三星家电，无需云端账号。",
    "dsx-ai-factory/nvke": "NVIDIA Kubernetes 引擎（NVKE）：用于在裸机上管理 GPU Kubernetes 集群的控制平面。",
    # 2026-11-09 日榜新增
    "anthropics/claude-quickstarts": "帮助开发者快速上手、使用 Claude API 构建可部署应用的项目合集。",
    "google-deepmind/mujoco": "多关节接触动力学。一款通用物理模拟器。",
    # 2026-11-10 日榜新增
    "garrytan/gbrain": "Garry 主导的、带强烈个人主张的 OpenClaw/Hermes 智能体大脑（Agent Brain）。",
    "ZhuLinsen/daily_stock_analysis": "LLM 驱动的多市场股票智能分析系统：多源行情、实时新闻、决策看板与自动推送，支持零成本定时运行。",
    "homeassistant-ai/ha-mcp": "借助 Claude、ChatGPT 等 AI 助手配置并自动化你的 Home Assistant。",
    # 2026-11-11 日榜新增
    "we-promise/sure": "面向所有人（由所有人共建）的个人理财应用。",
    "tokio-rs/topcoat": "一个开箱即用的 Web 应用开发框架。",
    # 2026-11-12 日榜/周榜新增
    "shadcn/improve": "用你能力最强的模型审阅代码库，并生成计划交由更轻量的模型去执行。",
    "openai/codex-security": "OpenAI 的 Codex Security 命令行工具与 TypeScript SDK，用于发现、验证并修复安全漏洞。",
    "TheAlgorithms/Java": "用 Java 实现的所有算法。",
    "herdrdev/herdr": "你的编程智能体赖以运行的运行时环境。",
    # 2026-11-13 日榜新增
    "GoogleChrome/modern-web-guidance-src": "让你的编程智能体持续同步最新的 Web 最佳实践。",
    "pookjw/HermesEnabler": "在任意 Apple Watch 设备上启用 Hermès 表盘。",
    "QwenLM/qwen-code": "一个运行在终端里的开源 AI 编程智能体。",
    "ashhart/TensorFold": "面向 Metal、CUDA 与 Vulkan 的大语言模型推理引擎。",
    "nodejs/node": "Node.js JavaScript 运行时 ✨🐢🚀✨",
    "ggml-org/llama.cpp": "用 C/C++ 实现的大语言模型推理。",
    # 2026-11-14 日榜新增
    "backnotprop/plannotator": "与智能体保持同步、掌控全局的工作空间——规划、决策、标注、审阅代码、与团队共享，并一键把所有反馈发送给智能体。",
    "louislam/uptime-kuma": "一款精致的、可自托管的监控工具。",
    "tradermonty/claude-trading-skills": "面向股票投资者与交易者的 Claude Code 技能——涵盖市场分析、技术图表、经济日历、选股筛选与交易策略开发。",
    "tailscale/tailcat": "类似 netcat，但运行在 Tailscale 的数据平面上，无需 Tailscale 的控制平面。",
    "Likely7/Veyra-NRVideo": "借助 DLSS 5 让 PS5 版 GTA6 跑上 120FPS。一款进阶的 Windows 视频播放与采集增强工具，支持视频、图片与采集卡信号的实时预览。融合 AI 超分辨率、DLSS5 图像增强与帧生成，带来次世代视觉体验。",
    # 2026-11-14 周榜新增
    "google/elephant-goldfish-model": "用智能体设计与审查软件的开源插件。",
    "lobehub/lobehub": "🤯 LobeHub——你团队里的超级智能体。为团队既有的聊天工具加入超级智能体，它们自主承接工作，并每周持续进化。",
    # 2026-11-15 日榜新增
    "ag-ui-protocol/ag-ui": "AG-UI：智能体—用户交互协议。将智能体带入前端应用。",
    "Tencent/LoopForge": "面向编程智能体交付的自托管工作流。通过脚本与人工审批关卡，编排 CodeBuddy、Codex 与 Claude Code；包含供编程助手使用的本地工作流。",
    "martin-olivier/airgorah": "一款 WiFi 安全审计软件。",
    # 2026-11-16 日榜新增
    "google-labs-code/stitch-skills": "专为 Stitch MCP 服务器打造的智能体技能库。每项技能遵循 Agent Skills 开放标准，可兼容 Antigravity、Gemini CLI、Claude Code、Cursor 等编程智能体。",
    "ggml-org/ggml": "面向机器学习的张量库。",
    "elementalsouls/Claude-BugHunter": "用于漏洞挖掘与外部红队工作的 Claude Code 技能包——包含 82 项技能、15 条斜杠命令，横跨 24 类核心漏洞、收录 681 种已公开报告的攻击模式，另附企业身份与基础设施攻击矩阵。",
    "NVIDIA/SkillEvaluator": "多层框架，用于评估 AI 智能体技能：内含质量关卡、语义重叠检测、合成评测数据集生成，以及可衡量技能如何影响智能体行为的实时智能体评测。",
    # 2026-11-20 日榜/周榜新增
    "jingyaogong/minimind": "🧠 两小时从零训练出属于你自己的 6400 万参数大模型。",
    "firecrawl/firecrawl": "让智能体更聪明的知识基础设施。通过一个 API 即可完成搜索、抓取，并接入 550 多家数据提供商。",
    "nginx/nginx": "NGINX 开源项目官方仓库。",
    "openvinotoolkit/openvino": "OpenVINO™ 是一个用于优化和部署 AI 推理的开源工具包。",
    "mvanhorn/last30days-skill": "一款 AI 智能体技能，可跨 Reddit、X、YouTube、Hacker News、Polymarket 及整个网络调研任意主题，再综合生成一份有据可依的摘要。",
    "mjmirza/app-store-compliance": "避免常见的 App Store 与 Google Play 审核被拒。这是一份开放的行动指南与提交前自检工具，收录 117 种有据可查的被拒模式及修复方案、隐私清单与数据安全检查、95 项受追踪的截止日期（欧盟 AI 法案、DSA、COPPA、年龄法规等），并附带一款面向 AI 编程智能体的技能。",
    "Tracer-Cloud/opensre": "提升 CI/CD 可靠性的开源智能体。",
    "toeverything/AFFiNE": "不止于 Notion 与 Miro。AFFiNE（读作 [əˈfaɪn]）是新一代知识库，将规划、整理与创作融为一体。隐私优先、开源、可定制、开箱即用。",
    "XiaoYouChR/Ghost-Downloader-3": "你需要的下载器，集大成者。",
    "zhouxiaoka/autoclip": "AutoClip｜一个链接，一键出片。开源 AI 视频剪辑桌面工具，可将播客、访谈、课程等长视频自动剪成短视频，生成字幕、封面和发布文案，适配抖音、小红书、TikTok、Reels 与 YouTube Shorts。",
    "kajisho5/ffmpeg-skill": "面向编程智能体的本地视频编辑器：包含 42 个 FFmpeg 工具，配有机器可读的调用契约与一个 MCP 服务器，适用于 Claude Code、Cursor 与 Codex。支持剪辑、字幕、重构画面、响度调整与平台导出，无需云端、无需 API 密钥。",
    # 2026-11-26 周榜新增
    "n8n-io/nod": "开源个人智能体，拥有自己的「电脑」：能追讨发票、为通话做准备、在真实网站上取消试用订阅，且行动前会先征询你的同意。由 n8n 出品，运行在你自己的机器上，模型可自选。",
    # 2026-11-27 周榜新增（obsidianmd 为原 kepano 组织迁移）
    "obsidianmd/obsidian-skills": "Obsidian 的智能体技能。教你的智能体使用 Obsidian 及 Markdown、Bases、JSON Canvas 等开放格式。",
    # 2026-12-05 日榜新增
    "bitcoin/bitcoin": "Bitcoin Core 的集成／暂存代码仓库。",
    "thesysdev/openui": "生成式 UI（Generative UI）的开放标准。",
    "Universidade-Livre/ciencia-da-computacao": "🎓 计算机科学自学成才之路！",
    "ravindu644/Droidspaces-OSS": "轻量级的类 LXC 容器运行时，适用于 Android 与 Linux。可零性能损耗地原生运行完整的 Linux 发行版。",
    "BitterSecurity/Decepticon": "面向红队的自主渗透攻击智能体。",
    "Infisical/infisical": "Infisical 是开源平台，用于保护密钥、证书、访问权限与 AI 智能体。",
    # 2026-12-05 周榜新增
    "VoltAgent/awesome-design-md": "知名品牌的 DESIGN.md 设计系统解析合集。把其中一份放进你的项目，编程智能体就能生成风格一致的 UI。",
    "yc-software/qm": "面向团队的多人协作智能体运行框架。",
    # 2026-12-08 新增
    "RinDig/icm-architect": "智能体技能：把任意流程、想法或问题设计成 ICM 工作区（以文件夹结构作为智能体架构），或把已有文件夹重组为 ICM 工作区。",
    "jesdga95/basalt": "针对 NVIDIA Blackwell 架构优化的本地推理引擎。",
    "magnitudedev/magnitude": "开源推理引擎，把模型分散到你的 GPU、内存与 SSD 上运行，让普通 Mac 和 PC 也能跑得动。支持 Apple Silicon、NVIDIA、AMD、Intel，甚至只有 CPU 的机器。",
    "lukasz-madon/awesome-remote-job": "精选的优质远程工作与资源清单，灵感来自 https://github.com/vinta/awesome-python。",
    "flectar/mail": "从零打造，只为速度。Flectar Mail 提供原生性能、瞬时启动，空闲时仅占用约 20 MB 私有内存。",
    "jackwener/OpenCLI": "把任意网站变成命令行工具，并让 AI 智能体（Claude Code、Cursor、MCP）自动化你已登录的 Chrome。内置 170+ 站点适配器，外加通用浏览器原语。",
    "avelino/awesome-go": "精选的优质 Go 框架、库与软件清单。",
    "kunkundi/crossdesk": "轻量级跨平台远程桌面软件，支持通过 Web 客户端访问。",
    # 2026-12-09 日榜新增
    "helm/helm": "Kubernetes 包管理器。",
    "prettier/prettier": "Prettier 是一款开箱即用、自带默认风格的代码格式化工具。",
    "fluxcd/flux2": "面向 Kubernetes 的开放、可扩展持续交付方案，由 GitOps Toolkit 驱动。",
    "elastic/elasticsearch": "免费、开源的分布式 RESTful 搜索引擎。",
    "rancher/rancher": "完整的容器管理平台。",
    "goharbor/harbor": "Harbor 是 CNCF 毕业的开源容器镜像仓库，通过策略、基于角色的访问控制、漏洞扫描与签名，安全地管理容器镜像及其他 OCI 制品。",
    "zeux/meshoptimizer": "网格优化库，让 3D 网格体积更小、渲染更快。",
    "grafana/loki": "像 Prometheus 一样，但面向日志。",
    # 2026-12-10 日榜/周榜新增
    "langbot-app/LangBot": "生产级智能体 IM 机器人开发平台——多平台智能机器人开发、工作流／智能体／知识库编排、插件系统；支持 Discord、Slack、LINE、Telegram、微信（企业微信、企微智能机器人、公众号）、飞书、钉钉、QQ、Matrix 等，可对接 ChatGPT(GPT)、DeepSeek、Dify、n8n、Langflow、Coze、Claude、Gemini、GLM、Ollama、SiliconFlow、Kimi、openclaw／hermes agent、Multica 等。",
    "forcedotcom/sf-skills": "Salesforce 官方精选的智能体技能集合，用于构建应用程序。专为 Agentforce Vibes 优化，兼容所有 AI 工具。",
    "hindsightai/hindsight": "Hindsight：会自主学习的智能体记忆系统。",
    "XiaomingX/ai-money-maker-handbook": "AI 副业赚钱大集合，教你如何利用 AI 做副业项目、赚取更多额外收益——用 AI 搞点酷炫副业、多赚点钱的终极指南。更多内容请查看英文版。",
    "zed-industries/gpui": "面向 Rust 的 GPU 加速开源 UI 框架，融合立即模式（immediate mode）与保留模式（retained mode）。🚀",
    "koala73/worldmonitor": "开源的实时全球情报仪表盘、REST API 与 MCP 服务器——实时追踪地缘政治、冲突、航运要道、市场行情与国家风险。",
    "MiniMax-AI/minimax-code": "MiniMax Code：在成本与注意力约束下交付智能。",
    "PurpleDoubleD/locally-uncensored": "桌面端的一体化本地 AI 工作室：聊天、图像与视频生成、编程智能体全部集成在一个免费开源应用里。支持 Windows 与 Linux，无需 Docker、无需终端、无需云端。",
    "laravel/rust": "Laravel Rust 是面向雄心勃勃应用的全栈 Web 框架。",
    "laravel/rust-framework": "Laravel 是用于构建雄心勃勃应用的 Web 应用框架；本仓库是它的 Rust 语言实现版本。",
    # 2026-12-12 日榜/周榜新增
    "KKKKhazix/khazix-skills": "数字生命卡兹克开源的 AI 技能合集——agent-cast（多模型协作）、leader、storage-analyzer、aihot、neat-freak、hv-analysis、khazix-writer，支持 Claude Code、Codex 及 40+ 智能体。",
    "MervinPraison/PraisonAI": "面向高监管行业团队、以及希望把 AI 跑在自己电脑上的任何人：隐私优先的 AI 智能体。开源 Python 智能体框架，可完全离线运行。",
    "weave-os/router": "面向智能体系统的模型路由器：在 50 毫秒内把每条提示词路由到最合适的模型。只需更换一个 API 端点，即可节省 40%–70% 的成本。",
    "xtool-org/xtool": "跨平台的 Xcode 替代品。借助 SwiftPM 在 Linux、Windows、macOS 上构建并部署 iOS 应用。",
    "ethanplusai/sellbird": "Sellbird（原 Harvey）：跑在你自己的 Claude 或 ChatGPT 套餐上的开源客户拓展平台。自动寻找目标公司与决策者、验证邮箱、撰写个性化开发信、发送并跟进回复。",
    "dmtrKovalenko/fframes": "真正快速的程序化视频渲染框架。",
    # 2026-12-29 日榜/周榜新增
    "0x0funky/agent-sprite-forge": "一组智能体技能，能把一句需求变成 2D 游戏素材：角色、动作、地图，如今还能生成可在浏览器中直接游玩的完整游戏。",
    "BitterSecurity/Decepticon": "面向红队的自主渗透攻击智能体。",
    "Thysrael/Horizon": "📡 你的专属 AI 新闻雷达。少些噪音，多些信号。| 用 AI 构建你专属的新闻雷达",
    "thisnick/agent-wechat": "开源微信客户端替代品，支持桌面端、命令行、API 与 AI 智能体（OpenClaw）· 开源微信客户端",
    "shinyobjectz/raea": "「万物渲染引擎」：告诉 AI 你想做什么，它便以 React 与 TypeScript 生成视频、动态图形、3D 与游戏，并在你自己的 GPU 上渲染。基于 Rust + Bevy，支持 macOS、Linux 与 Windows。",
    "HeyPuter/everything": "我们正从零开始重建并开源全世界的软件。",
    "NVIDIA/NOCA": "NVIDIA 开放计算机智能体（NOCA）：面向隔离目标机器的计算机操作智能体与命令行工具，支持桌面、浏览器与终端工作流。",
    "kalil0321/reverse-api-engineer": "将任意网站逆向工程为带类型的 API 客户端。兼容 Claude Code、Codex、Cursor 与 OpenCode。",
    "hacksider/Deep-Live-Cam": "实时换脸，只需一张图片即可一键生成视频深度伪造。",
    "Leonxlnx/cinetic": "用代码制作电影级发布影片与动态设计，由你的编程智能体执导。",
    "google/GNM": "参数化人体模型与感知技术栈的开放生态，从 GNM Head 起步。",
    "nextlevelbuilder/ui-ux-pro-max-skill": "一款 AI 技能，为跨平台构建专业 UI/UX 提供设计智能。",
    "mlflow/mlflow": "面向智能体、大语言模型与机器学习模型的开源 AI 工程平台。MLflow 帮助各种规模的团队调试、评估、监控并优化生产级 AI 应用，同时控制成本、管理模型与数据访问。",
    "fastrepl/anarlog": "开源、本地优先的私密会议 AI 记事本。无机器人入会、本地 SQLite、自带 API 密钥（BYOK），是 Granola 的原生 Rust/GPUI 替代品。",
    "Gamer92000/echo-dot-assist": "把 Amazon Echo（Echo Dot 3、Echo Dot 2、Echo 2）改造成本地 Home Assistant 语音卫星。保留亚马逊的麦克风处理与唤醒词引擎，用一个小型 C 守护进程替换 Alexa，通过 ESPHome 或 Wyoming 通信。支持经 Music Assistant 实现多房间音乐、蓝牙音箱与代理，全程无需云端。",
    "sergebulaev/linkedin-skills": "面向 LinkedIn 的 Claude 技能包。包含 12 个可用于 Claude Code 与 Codex 的技能，在终端里即可写出有人味的 LinkedIn 帖子、撰写能获关注的评论、分析你的信息流并建立发布节奏。由 Creative Content Crafts 出品，MIT 协议。",
    "HKUDS/Vibe-Trading": "「Vibe-Trading：你的专属交易智能体」",
    "anthropics/sandbox-runtime": "轻量级沙箱工具，无需容器即可在操作系统层面对任意进程强制施加文件系统与网络限制。",
    "google/or-tools": "Google 的运筹学（Operations Research）优化工具集：",
    "opendatalab/MinerU": "将 PDF、Office 文档等复杂文件转换为可供大语言模型直接使用的 Markdown/JSON，服务你的智能体工作流。",
    # 2026-12-30 上游简介更新、按当前英文重译
    "infiniflow/ragflow": "RAGFlow 是一个面向智能体的原生数据库：由检索增强生成（RAG）引擎演化而来的上下文基础设施。",
    "pbakaus/impeccable": "为你的编程智能体准备的设计语汇：用 polish 与 bolder 引导打磨与大胆表达，用 critique 与 audit 做评审与核查，在交付前拦住 AI 味的粗糙产出。",
}


def latest(sub: str) -> str | None:
    files = sorted(glob.glob(str(DATA / sub / "*.json")))
    return files[-1] if files else None


def main():
    cache = iz._load_cache()
    total = 0
    for sub in ("daily", "weekly"):
        path = latest(sub)
        if not path:
            print(f"[{sub}] 无数据文件，跳过")
            continue
        d = json.loads(Path(path).read_text(encoding="utf-8"))
        changed = False
        for r in d["repos"]:
            if r.get("description_zh"):
                continue  # 已有翻译，绝不覆盖
            zh = MY_ZH.get(r["full_name"]) or iz.ZH.get(r["full_name"])
            if zh:
                r["description_zh"] = zh
                cache[r["full_name"]] = zh  # 持久化，避免同周重抓丢失
                total += 1
                changed = True
        if changed:
            Path(path).write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
        missing = [r["full_name"] for r in d["repos"]
                   if not r.get("description_zh") and r.get("description")]
        print(f"[{sub}] {Path(path).name}：补译 {total} 条；仍缺译（无英文简介或待补）：{missing or '无'}")
    iz._save_cache(cache)


if __name__ == "__main__":
    main()
