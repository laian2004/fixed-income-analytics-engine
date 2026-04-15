# Fixed Income Analytics Engine

一个面向金融数学与固定收益研究的定价与风险分析引擎，覆盖债券现金流、净价 / 全价、YTM、久期、凸性、DV01、零息曲线 Bootstrap 和利率情景分析。

这个项目强调固定收益产品建模、定价与利率风险解释能力，而不是单纯的页面包装。第一版聚焦在经典债券分析框架，并提供测试、示例曲线和轻量演示入口。

## 技术栈

- Python
- NumPy / Pandas / SciPy
- Plotly
- Streamlit
- pytest

## 第一版功能

- 固定票息债券现金流引擎
- Clean Price / Dirty Price / Accrued Interest
- Yield to Maturity 反求
- Macaulay Duration / Modified Duration / Convexity
- DV01
- 简化零息曲线 Bootstrap
- 平行利率移动情景分析

## 项目结构

```text
fixed-income-analytics-engine/
├── app.py
├── data/
│   ├── README.md
│   └── sample_par_curve.csv
├── notebooks/
│   └── README.md
├── src/
│   └── fixed_income_analytics_engine/
│       ├── __init__.py
│       ├── analytics.py
│       ├── cashflows.py
│       ├── curve.py
│       ├── models.py
│       ├── pricing.py
│       └── sample_data.py
└── tests/
    ├── conftest.py
    ├── test_analytics.py
    ├── test_cashflows.py
    ├── test_curve.py
    └── test_pricing.py
```

## 快速开始

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest
streamlit run app.py
```

## 验证重点

- 票息债在平价收益率下是否接近平价
- Clean Price、Dirty Price 和 Accrued Interest 之间是否一致
- YTM 反求能否恢复输入收益率
- 久期 / 凸性 / DV01 的方向性是否正确
- Bootstrap 零息曲线在平坦收益率环境下是否稳定

## 后续迭代方向

- Key Rate Duration
- Forward / Spot Curve 展开
- Interest Rate Swap 基础定价
- Vasicek / Hull-White 简化利率模型
