# 数字数据知识库构建与分析智能体

## 1. 工程定位

导入 Excel/CSV，自动识别字段语义、生成数据字典、构建轻量 embedding 知识库并支持后续引用。

这是一个完整的工作流智能体工程，而不是单页 demo。工程默认使用离线规则引擎，保证没有接入大模型时也能展示完整过程；后续可以在本仓库 `shared_runtime.py` 中接入自己的 OpenAI-compatible 大模型。

## 2. 工作台设计

当前前端是 **数据目录与语义索引台**，按照本智能体的业务对象单独设计，不与其他项目共用同一套版式。

主要功能模块：

- 字段画像网格
- 语义查询
- 区域指标表
- 相关性矩阵
- 质量检查
- 指标口径建议
- 索引构建日志

整体视觉为白色、浅灰、低饱和色辅助提示，适合长时间查看和工程调试。

## 3. 目录结构

```text
03_数字数据知识库构建与分析智能体/
  app.py                 # 当前项目独立 FastAPI 应用
  run.py                 # 当前项目独立启动脚本，端口 9003
  shared_runtime.py      # 表格读取、轻量向量和大模型接入口
  requirements.txt       # Python 依赖清单
  backend/
    agent.py             # 工作流智能体核心逻辑
  frontend/
    index.html           # 当前项目专属工作台界面
  data/
    ...                  # 样例数据
  docs/
    工程说明.md           # 工程说明和扩展建议
```

## 4. 样例数据

- `data/business_metrics.csv`
- `data/business_metrics.xlsx`

这些数据用于展示工作流和界面功能。真实工程中可以替换为业务系统、数据库、行情源、文档库或设备日志。

## 5. 工作流步骤

1. 导入 CSV/Excel
2. 生成字段画像和质量检查
3. 识别数值指标
4. 计算区域服务风险和相关性矩阵
5. 构建轻量语义索引并输出命中字段

## 6. API

### 健康检查

```http
GET http://127.0.0.1:9003/api/health
```

### 执行分析

```http
POST http://127.0.0.1:9003/api/analyze
Content-Type: application/json

{"query": "请基于样例数据完成分析"}
```

## 7. 启动方式

安装依赖并启动：

```powershell
python -m pip install -r requirements.txt
python run.py
```

访问：

<http://127.0.0.1:9003>

## 8. 大模型接入

当前逻辑不强依赖大模型。接入位置：

```python
shared_runtime.py
class LLMClient:
    def complete(self, system: str, user: str) -> str:
        ...
```

建议使用环境变量：

- `LLM_PROVIDER`
- `LLM_BASE_URL`
- `LLM_API_KEY`
- `LLM_MODEL`

## 9. 测试方法

```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:9003/api/health"
Invoke-RestMethod -Uri "http://127.0.0.1:9003/api/analyze" -Method Post -ContentType "application/json" -Body '{"query":"测试"}'
```

## 10. 后续扩展路线

- 接入数据库 schema 同步
- 为字段和指标建立口径卡
- 使用真实 embedding 模型和向量库
- 增加数据血缘、权限和更新频率管理

## 11. 风险边界

样例数据为演示数据，真实业务分析必须确认指标定义和数据权限。
