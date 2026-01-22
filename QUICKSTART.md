# NanoBanana Tech - 快速使用指南

## 问题修复

### 1. 文件名问题
如果遇到 "File not found" 错误，但文件确实存在：
- 可能是文件名包含特殊字符（如 en-dash `–` 而非普通 `-`）
- 解决方法：在 PowerShell 中使用 Tab 补全，或重命名文件去掉特殊字符

### 2. PowerShell 执行脚本
PowerShell 需要用 `.\` 前缀：
```powershell
.\generate.bat "文件名.md"
.\quick.bat "plan.json"
```

## 快速命令

### 方式 1：从论文/想法生成（完整流程）
```powershell
cd E:\Gs_projects\nano-tech\nanobanana-tech
.\generate.bat "论文.md"
```

### 方式 2：从规划 JSON 直接渲染（最快）
```powershell
.\quick.bat "plan.json"
```

### 方式 3：只生成部分图
```powershell
.\generate.bat "plan.json" --only Fig1,Fig3
```

## 目录说明

```
nanobanana-tech/
├── input/          ← 放你的论文/想法/规划文件
├── output/         ← 生成的图片
├── generate.bat    ← 完整流程（plan + render）
└── quick.bat       ← 快速渲染（仅 render）
```

## 新的两阶段提示词系统

基于 `doc/BetterWay2GeneratePics.md`，系统现在采用：

### Step 1: 视觉架构师（Planner）
- 分析论文逻辑
- 选择布局原型（linear_pipeline, cyclic_iterative, hierarchical_stack, parallel_dual_stream, central_hub）
- 生成结构化 JSON，包含 zones 和 connections

### Step 2: 渲染器（Prompt Builder）
- 将 JSON schema 转换为 Nano Banana Pro 可理解的详细指令
- 添加专业配色（Azure Blue #E3F2FD, Coral Orange #FF7043, Mint Green #A5D6A7）
- 强制文字水平、清晰、无变形

## 生成的图片特点

- **风格**: Visio/Illustrator 学术风格，扁平矢量图
- **背景**: 纯白，无阴影
- **配色**: 专业柔和色（Azure Blue, Coral Orange, Mint Green, Soft Purple）
- **文字**: 水平、清晰、Sans-Serif 字体
- **尺寸**: 
  - 横向 pipeline: 2560x1440
  - 其他: 2048x2048

## 常见问题

### Q: 生成的图片文字不清晰怎么办？
A: 系统已内置文字风险检查，会在 render 时显示黄色警告。建议：
1. 使用编号标签（①②③）+ 详细图注
2. 后处理用 Pillow 叠加清晰文字

### Q: 如何删除旧图片重新生成？
A: 使用 `--overwrite` 参数：
```powershell
.\generate.bat "plan.json" --overwrite
```

### Q: 如何查看生成记录？
A: 查看 `output/<paper_slug>/manifest.json`，包含每张图的 prompt、模型、时间戳、状态等信息
