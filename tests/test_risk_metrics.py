import pytest
import numpy as np
from src import risk_metrics


def test_annualized_volatility():
    # 固定報酬率 → 樣本標準差為 0 → 波動率 0
    assert risk_metrics.annualized_volatility([0.01, 0.01, 0.01]) == 0.0

    # 已知序列手算對照
    returns = [0.01, -0.02, 0.03, -0.01]
    expected = float(np.std(returns, ddof=1) * np.sqrt(252))
    assert risk_metrics.annualized_volatility(returns) == pytest.approx(expected)

    # 空序列
    assert risk_metrics.annualized_volatility([]) == 0.0


def test_sharpe_ratio():
    returns = [0.01, -0.02, 0.03, -0.01, 0.02]
    r = np.array(returns)
    expected = r.mean() / r.std(ddof=1) * np.sqrt(252)
    assert risk_metrics.sharpe_ratio(returns) == pytest.approx(expected)

    # 零波動 → 0
    assert risk_metrics.sharpe_ratio([0.01, 0.01, 0.01]) == 0.0
    # 樣本不足 → 0
    assert risk_metrics.sharpe_ratio([0.01]) == 0.0


def test_sortino_ratio():
    returns = [0.02, -0.01, 0.03, -0.02, 0.01]
    expected_mean = np.mean(returns)
    downside = np.array([x for x in returns if x < 0])
    downside_std = np.sqrt((downside ** 2).mean())
    expected = expected_mean / downside_std * np.sqrt(252)
    assert risk_metrics.sortino_ratio(returns) == pytest.approx(expected)

    # 全為非負報酬 → 無下檔 → 0
    assert risk_metrics.sortino_ratio([0.01, 0.02, 0.0]) == 0.0

    # Sortino 分母只看下檔，通常 >= Sharpe（同一帶下檔的序列）
    mixed = [0.05, -0.01, 0.04, -0.01]
    assert risk_metrics.sortino_ratio(mixed) >= risk_metrics.sharpe_ratio(mixed)


def test_max_drawdown():
    # 先漲後跌：權益 1.1 → 0.99（自高點跌 (1.1-0.99)/1.1）
    returns = [0.10, -0.10]
    expected = (1.10 - 0.99) / 1.10 * 100
    assert risk_metrics.max_drawdown(returns) == pytest.approx(expected)

    # 全程上漲 → 無回撤
    assert risk_metrics.max_drawdown([0.01, 0.02, 0.03]) == pytest.approx(0.0)

    # 空序列
    assert risk_metrics.max_drawdown([]) == 0.0

    # 回撤永遠是非負百分比
    assert risk_metrics.max_drawdown([-0.05, 0.02, -0.03, 0.01]) >= 0.0
