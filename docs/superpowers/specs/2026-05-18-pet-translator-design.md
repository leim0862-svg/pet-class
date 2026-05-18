# 宠物语音翻译器 - 设计文档

## 项目信息

| 项目 | 内容 |
|------|------|
| 项目名称 | 宠物语音翻译器 |
| 版本 | MVP 1.0 |
| 日期 | 2026-05-18 |
| 架构方案 | 方案 B（精简架构 + Android 并行） |

## 产品定位

面向猫狗主人的宠物声音分析工具。用户录制/上传宠物声音，系统分析声音类型、情绪、需求，生成解释和建议。

## 技术栈

| 层 | 技术 |
|----|------|
| Web 前端 | React 18 + Vite + Tailwind CSS + React Router v6 |
| Android | Kotlin + Jetpack Compose + Retrofit + Room |
| 后端 | Python 3.11+ + FastAPI + SQLAlchemy + Pydantic |
| 数据库 | SQLite |
| 音频处理 | librosa + soundfile |

## 架构设计

### 后端分层

```
API Layer → Service Layer → Domain Layer → Repository Layer → Infrastructure Layer
```

保留的设计模式：Strategy（分类器可替换）、Repository（数据访问封装）
简化的部分：音频校验用函数、分析流程直接写 Service、Factory 简化为配置判断

### 并行开发策略

```
                 ┌── React Web (Vite + Tailwind)
FastAPI 后端 ────┤
                 └── Android (Kotlin + Jetpack Compose)

Android 通过局域网 IP 连接 FastAPI
```

## 数据库设计

4 张表：pets、audio_records、analysis_results、feedbacks（详见需求文档第 11 章）

## API 设计

6 组接口：Pet CRUD、Analyze、Feedback、History、Audio、Health
前缀：`/api/v1`

## 前端设计

### React Web

- 路由：`/`（即时翻译）、`/pets`（档案）、`/pets/new`、`/history`、`/history/:id`
- 状态管理：useReducer + Context
- 自定义 Hooks：useAudioRecorder、useAnalyzeAudio、usePets

### Android

- MVVM 架构
- 录音格式：m4a (AAC)
- Room 缓存：PetsCache、AnalysisCache、PendingFeedback
- 设置页可配置后端局域网地址

## 实现顺序

1. 后端骨架 + 核心链路（数据库 + Repository + 分类器 + 分析服务 + API）
2. React Web 前端主链路
3. Android 端主链路
4. 辅助功能（宠物档案、反馈、历史）
5. 完善与增强（规则分类器、校验、缓存）

## 核心设计原则

- 结果表达保守（"可能"、"建议观察"）
- 解释优先于标签
- 反馈是长期价值核心
- 分类器模块可替换（Strategy 模式）
- 本地优先（SQLite + 本地文件存储）
