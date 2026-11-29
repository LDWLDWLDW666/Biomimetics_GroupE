# E 組整合程式架構

這份文件說明 E 組整合程式目前的初步骨架，方便組員檢視預計的模組分工。此階段只建立目錄與模組占位，尚未實作策略、資料轉換、評估或實驗執行流程。

## 目錄結構

| 路徑 | 預定用途 | 目前狀態 |
| --- | --- | --- |
| `integration/adapters.py` | 預留 A、B、C、D 模組的資料格式轉換 | 空殼，尚未定義介面 |
| `integration/strategies.py` | 預留 A（固定焦距）、B（立即對焦）、C（穩定度＋遲滯）策略 | 空殼，尚未實作控制流程 |
| `evaluation/metrics.py` | 預留五項評估指標 | 僅列出規劃項目，尚未計算 |
| `evaluation/summary.py` | 預留實驗結果彙整 | 空殼 |
| `config/settings.py` | 預留實驗參數與隨機種子設定 | 空殼，尚未指定參數值 |
| `demo/visualization.py` | 預留模糊影像與對焦曲線展示 | 空殼 |
| `main.py` | 整體實驗執行入口 | 可執行，但目前不會執行實驗 |
| `tests/test_skeleton.py` | 檢查骨架路徑與模組匯入 | 基本結構檢查 |
| `data/scenarios/` | 預留情境資料 | 目前沒有新增情境資料 |
| `data/results/timeseries/` | 預留時間序列結果 | 目前沒有實驗結果 |
| `data/results/summary/` | 預留彙整結果 | 目前沒有實驗結果 |
| `data/results/plots/` | 預留圖表 | 目前沒有實驗結果 |

## 規劃中的評估指標

- Residual defocus（殘餘離焦）
- End-to-end latency（端到端延遲）
- Unnecessary switching（不必要切換）
- Valid data ratio（有效資料比例）
- Clear-time fraction（清晰時間比例）

## 資料隔離原則

Ground truth 僅供 evaluation 使用，不得傳入策略控制流程。策略可使用的輸入資料格式與 adapter 介面仍待確認；目前尚未建立相關函式介面。

## 實驗規模規劃

未來規劃為 4 種情境 × 3 種策略 × 2 種鏡片模型 × 30 個 random seeds，共 720 組實驗。目前尚未執行這些實驗，也沒有產生實驗數據。

## 執行與檢查

目前入口可用 Python 執行：

```bash
python main.py
```

此命令只呼叫尚未實作的入口占位，不會執行實驗。骨架檢查可執行：

```bash
python -m unittest discover -s tests -v
```

根目錄的 `README.md` 目前說明 A 組情境與資料產生器；本文件專門說明 E 組整合骨架。
