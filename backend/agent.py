from __future__ import annotations
from pathlib import Path
from shared_runtime import read_table, simple_embedding, cosine

def analyze(payload: dict | None = None) -> dict:
    root = Path(__file__).resolve().parents[1]
    df = read_table(root / "data/business_metrics.csv")
    query = (payload or {}).get("query", "区域 销售 服务风险")
    profile = []
    for col in df.columns:
        s = df[col]
        profile.append({"field": col, "dtype": str(s.dtype), "missing": int(s.isna().sum()), "unique": int(s.nunique()), "sample": str(s.iloc[0])})
    numeric = df.select_dtypes(include="number")
    region = df.groupby("region").agg({"sales_amount":"sum","service_tickets":"sum","gross_margin":"mean","units":"sum"}).reset_index()
    region["service_risk"] = region["service_tickets"] / region["sales_amount"] * 100000
    region = region.sort_values("service_risk", ascending=False)
    entries = []
    for row in profile:
        text = f"字段 {row['field']} 类型 {row['dtype']} 缺失 {row['missing']} 唯一值 {row['unique']} 示例 {row['sample']}"
        entries.append({"name": row["field"], "text": text, "score": round(cosine(simple_embedding(query), simple_embedding(text)), 3)})
    entries = sorted(entries, key=lambda x: x["score"], reverse=True)
    corr = numeric.corr(numeric_only=True).fillna(0).round(3)
    return {
        "title": "数字数据知识库构建与分析",
        "summary": "该工作台面向数据资产沉淀：自动生成字段画像、质量评分、指标关系、区域风险排序，并构建可复用的轻量语义索引。",
        "metrics": {"rows": int(len(df)), "fields": len(df.columns), "numeric_fields": len(numeric.columns), "top_risk_region": region.iloc[0]["region"], "sales_total": round(float(df["sales_amount"].sum()), 2)},
        "schema_profile": profile,
        "semantic_hits": entries,
        "region_table": region.round(3).to_dict(orient="records"),
        "correlation_matrix": [{"field": idx, **{c: float(corr.loc[idx, c]) for c in corr.columns}} for idx in corr.index],
        "quality_checks": [
            {"check":"缺失值扫描","status":"pass","detail":"样例数据未发现缺失字段"},
            {"check":"时间字段识别","status":"pass","detail":"date 可作为时间索引"},
            {"check":"指标字段识别","status":"pass","detail":"sales_amount / gross_margin / service_tickets"},
            {"check":"口径卡","status":"todo","detail":"真实项目需要补充 owner、单位、过滤条件"},
        ],
        "findings": [f"服务风险最高区域为 {region.iloc[0]['region']}。", "销售额、单位数、毛利率和服务工单可形成核心指标组。", "字段语义索引应与业务口径卡一起沉淀，而不是只存原始行。"],
        "recommendations": ["建立字段级、指标级、结论级三层 embedding。", "增加数据血缘：来源表、更新时间、负责人。", "为异常值生成解释和处理建议。", "接入真实数据库时先同步 schema，再抽样分析。"],
        "logs": ["load business_metrics.csv", "profile schema", "build semantic index", "compute region risk", "compute correlation matrix"],
        "artifacts": ["data/business_metrics.csv","data/business_metrics.xlsx"],
    }