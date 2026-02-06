# Cursor Memory Bank

在 Cursor 中使用的 Memory Bank 工作流样例项目。通过结构化记忆与分模式工作流，让 AI 在每次会话后仍能基于项目上下文持续协作。

---

## 核心理念

**AI 在每次会话后记忆会重置，Memory Bank 是 AI 理解项目的唯一持久途径。**

- 所有核心记忆文件位于 `memory-bank/` 目录，**必须先建立并维护 Memory Bank，再执行其他流程**。
- 规则与工作流定义在 `.cursor/rules/` 下，由各模式按需加载，实现分层、可扩展的协作方式。

---

## 目录结构

### Memory Bank（`memory-bank/`）

| 文件/目录 | 用途 |
|-----------|------|
| `tasks.md` | **任务唯一真相源**：进行中任务的步骤、检查清单、组件列表；完成后内容合并到归档，本文件清空以待下一任务 |
| `activeContext.md` | 当前焦点与上下文 |
| `progress.md` | 实施状态与构建/测试结果 |
| `projectbrief.md` | 项目简介 |
| `productContext.md` | 产品上下文 |
| `systemPatterns.md` | 系统模式与约定 |
| `techContext.md` | 技术栈与技术上下文 |
| `style-guide.md` | 风格与规范（可选） |
| `creative/creative-[feature_name].md` | 创意阶段设计决策（级别 3–4） |
| `reflection/reflection-[task_id].md` | 任务复盘文档 |
| `archive/archive-[task_id].md` | 任务归档文档 |

**约定：** 除非明确用于归档等特殊用途，核心 Memory Bank 文件只应在 `memory-bank/` 下创建或修改。

### 规则（`.cursor/rules/`）

- **`project-rules.mdc`**：项目级规则（始终生效，如：机巢 MQTT 相关参考 `/docs` 下的指南）。
- **`isolation_rules/`**：按模式与复杂度分层加载的规则：
  - **Core/**：跨模式共用（路径、平台、文件校验、创意阶段约束等）。
  - **Level1–Level4/**：按任务复杂度（1=快速修复 → 4=企业级）选择工作流、任务跟踪、复盘、归档等规则。
  - **visual-maps/**：各模式的流程图与检查点（VAN、PLAN、CREATIVE、BUILD、REFLECT、ARCHIVE）。
  - **Phases/CreativePhase/**：创意阶段专用（架构、UI/UX、算法等）。

### 命令（`.cursor/commands/`）

对应六种模式的入口命令说明，见下方「如何使用」。

---

## 六种模式与流程

整体顺序：**VAN（初始化）→ PLAN（规划）→ CREATIVE（设计，按需）→ BUILD（实现）→ REFLECT（复盘）→ ARCHIVE（归档）**。

| 模式 | 命令 | 作用 |
|------|------|------|
| **VAN** | `/van` | 初始化：平台检测、Memory Bank 校验、任务分析、**复杂度判定（1–4 级）**，并路由到 PLAN 或直接到 BUILD |
| **PLAN** | `/plan` | 根据 `tasks.md` 与复杂度制定实施计划；标记需要创意阶段的组件 |
| **CREATIVE** | `/creative` | 对规划中标记的组件做结构化设计（多方案、分析、决策、实施指南），产出 `creative/creative-*.md` |
| **BUILD** | `/build` | 按计划与创意决策实现；测试驱动，阶段成功标准通过后才进入下一阶段 |
| **REFLECT** | `/reflect` | 对已完成实施做复盘，写 `reflection/reflection-[task_id].md` |
| **ARCHIVE** | `/archive` | 生成 `archive/archive-[task_id].md`，更新 Memory Bank，清空/重置 `tasks.md` 与 `activeContext.md`，任务闭环 |

**复杂度与流程简图：**

- **级别 1**（快速修复）：VAN → BUILD → REFLECT → ARCHIVE
- **级别 2**（简单增强）：VAN → PLAN → BUILD → REFLECT → ARCHIVE
- **级别 3**（中等功能）：VAN → PLAN → CREATIVE → BUILD → REFLECT → ARCHIVE
- **级别 4**（复杂/企业）：VAN → PLAN → CREATIVE → BUILD → REFLECT → ARCHIVE（更严格的规划、复盘与归档）

级别 2–4 在 VAN 中会**强制先进入 PLAN**，不能直接在 VAN 里实现。

---

## 如何使用

### 初始化步骤（首次或新克隆项目时执行一次）

1. **项目规则初始化（执行一次）**  
   按 [`.cursor/commands/rules-init.md`](.cursor/commands/rules-init.md) 执行：扫描项目（配置、技术栈、目录结构、现有规范），在 `.cursor/rules/` 下自动生成或更新规则文件：
   - `project-architecture.mdc`：项目架构与目录结构
   - `{language}-rules.mdc` / `{language}-test-rules.mdc`：开发与测试规范（按检测到的语言）
   - `build-rules.mdc`：构建与部署规范
   - `develop-rules.mdc`：开发流程规范（TDD）  
   若已存在同名文件，会询问是否覆盖；生成后请按项目实际情况微调。

2. **从 VAN 开始日常任务**  
   在 Cursor 中输入：`/van` 或 `/van [任务描述]`  
   - 会检测平台、校验/创建 Memory Bank、分析任务并判定复杂度，然后提示你进入 `/plan` 或 `/build`。

3. **按提示切换模式**  
   - 复杂度 2–4：完成 VAN 后使用 **`/plan`** 做详细规划；若规划中标记了设计决策，再用 **`/creative`**。  
   - 规划（及可选创意）完成后使用 **`/build`** 实施。  
   - 实施完成后依次使用 **`/reflect`**、**`/archive`** 复盘并归档。  
   - 下一项任务可再次 **`/van`** 开始。

4. **维护 Memory Bank**  
   - 任务与检查清单以 **`memory-bank/tasks.md`** 为准，实施与复盘过程中及时更新。  
   - 当前焦点与上下文写在 **`activeContext.md`**，便于跨会话衔接。

5. **项目特定规则**  
   - 机巢 MQTT 相关设计与实现，需参考项目 **`/docs`** 目录下的 MQTT 指南（见 `.cursor/rules/project-rules.mdc`）。

---

## 规则与命令的对应关系

- 各模式的**具体步骤、检查点、模板**由 `.cursor/rules/isolation_rules/` 下的规则定义（含 main、Core、Level1–4、visual-maps、Phases 等）。
- 命令的**入口说明与规则加载顺序**见 `.cursor/commands/` 中对应文件：`van.md`、`plan.md`、`creative.md`、`build.md`、`reflect.md`、`archive.md`。

如需扩展或定制行为，可修改上述规则与命令文档；Memory Bank 路径与核心文件约定以 `memory-bank-paths.mdc` 为准。
