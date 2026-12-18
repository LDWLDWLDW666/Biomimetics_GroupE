# Biomimetics Group E

## 互動對焦展示

### [開啟互動對焦展示](https://ldwldwldw666.github.io/Biomimetics_GroupE/)

可直接切換四種情境、播放或拖曳時間，並排觀察 A／B／C 的模擬清晰度、焦度與狀態。若在本機使用，執行 `python -m demo.interactive` 後開啟 `data/results/interactive/index.html`。

展示使用自訂策略、鏡片參數與插畫，供討論使用。產生頁面需要 A 組的 `sim/` 套件、NumPy 與 Matplotlib。

E 組負責整合情境資料、策略與評估。目前已完成 A→E 情境資料生成、measured 欄位驗證，以及 measured 與 truth 的分開保存。

## 目前內容

- `main.py` 依序產生 `near_far`、`same_depth_scan`、`blink_loss`、`threshold_jitter`。
- `config/settings.py` 設定預設 seed 0、情境順序和輸出根目錄。
- `integration/adapters.py` 保留 measured 欄位並驗證左右眼有效旗標。
- `data/scenarios/measured/` 和 `data/scenarios/truth/` 各包含四種情境的 seed 0 CSV。
- `evaluation/`、`integration/strategies.py` 和 `demo/` 保留後續評估、策略及展示功能的位置。

Ground truth 僅供 evaluation 使用。策略只使用 measured，且不得利用 `truth.eye_event` 推導 blink 狀態。

## 執行需求

使用 Python 3.10 以上及 NumPy。執行生成與整合測試時，需要由 A 組提供的 `sim/` Python 套件，放在與 `main.py` 相同的目錄層級。本倉庫只保存 E 組內容。

```bash
python -m pip install numpy
python main.py
python main.py --seed 12 --output-root data/scenarios
python -m unittest discover -s tests -v
```

預設輸出檔名為 `<scenario>_s0.csv` 和 `<scenario>_s0_truth.csv`。取樣率沿用 A 組設定。

## 後續工作

B、C、D 的介面與參數確認後，再接入策略、鏡片模型和評估。規劃中的 4 種情境 × 3 種策略 × 2 種鏡片模型 × 30 個 seeds 共 720 組實驗尚未執行。現有 CSV 是情境輸入資料，尚無策略實驗結果。

更多模組說明見 [E 組整合架構](integration/README.md)。

## 示意成果展示

在專案根目錄安裝 NumPy、Matplotlib 後，執行下列命令。需要 A 組提供的 `sim/` 套件。

```bash
python -m pip install numpy matplotlib
python -m demo.prototype
```

開啟 `data/results/prototype/index.html` 可查看策略比較圖、近遠切換與門檻抖動曲線。`summary.csv` 包含指標數值。圖表使用自訂的策略及鏡片參數，供展示討論。正式實驗尚未執行。計算方式見 [E 組說明](integration/README.md)。

## 視覺化成果展示

以下圖表使用示意參數，供策略比較與展示討論。

### 三種策略的指標比較

![策略指標比較](data/results/prototype/comparison.png)

比較平均絕對離焦、延遲中位數及不必要切換次數。未到達清晰條件的事件數可查閱 [summary.csv](data/results/prototype/summary.csv)。

### 近遠切換時間曲線

![近遠切換曲線](data/results/prototype/near_far.png)

### 門檻抖動時間曲線

![門檻抖動曲線](data/results/prototype/threshold_jitter.png)

完整展示頁位於 [index.html](data/results/prototype/index.html)。圖中的目標、命令與鏡片響應皆為模擬資料。
