# E 組整合程式架構

這份文件說明 E 組整合程式目前的架構與第一階段 A→E 資料生成流程。第一階段可呼叫 A 組產生四種情境並分開保存 measured 與 truth；策略、評估和實驗分析仍未實作。

## 目錄結構

| 路徑 | 預定用途 | 目前狀態 |
| --- | --- | --- |
| `integration/adapters.py` | A 組 measured 資料邊界驗證 | `adapt_a_measured` 複製原欄位並驗證 `valid_L`、`valid_R` 為 0/1；不接收 truth、不推算新欄位 |
| `integration/strategies.py` | 預留 A（固定焦距）、B（立即對焦）、C（穩定度＋遲滯）策略 | 空殼，尚未實作控制流程 |
| `evaluation/metrics.py` | 預留五項評估指標 | 僅列出規劃項目，尚未計算 |
| `evaluation/summary.py` | 預留實驗結果彙整 | 空殼 |
| `config/settings.py` | A→E 資料生成的固定 seed、情境順序與輸出根目錄 | 已設定 seed 0、四種情境及 `data/scenarios/`；A 組取樣率與其他設定沿用 A 組預設 |
| `demo/visualization.py` | 預留模糊影像與對焦曲線展示 | 空殼 |
| `main.py` | A→E 四情境資料生成入口 | 可產生並保存四種情境的 measured/truth CSV；尚不執行策略或評估 |
| `tests/test_skeleton.py` | 檢查骨架路徑與模組匯入 | 基本結構檢查 |
| `data/scenarios/measured/` | A 組量測資料，供未來策略／控制模組使用 | 目前有四種情境的 seed 0 CSV |
| `data/scenarios/truth/` | A 組真值資料，供 evaluation 使用 | 目前有四種情境的 seed 0 CSV；不傳入 adapter 或策略 |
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

Ground truth 僅寫入 `data/scenarios/truth/` 供 evaluation 使用，不會傳給 `adapt_a_measured` 或策略控制流程。`adapt_a_measured(measured)` 保留 A 組原始欄位並驗證左右眼有效旗標；不平均左右眼角度、不建立 x/y、也不填入尚未計算的下游欄位。A 組 `eye_event` 不用來推導控制流程中的 blink 狀態。

## 實驗規模規劃

未來規劃為 4 種情境 × 3 種策略 × 2 種鏡片模型 × 30 個 random seeds，共 720 組實驗。目前只產生了 A 組情境輸入資料（seed 0）；策略與鏡片實驗尚未執行，沒有實驗結果。

## 執行與檢查

在專案根目錄執行以下命令會產生四種情境，預設 seed 為 0：

```bash
python main.py
```

輸出檔名格式為 `<scenario>_s<seed>.csv`，truth 檔名會再加 `_truth`，分別存入 `data/scenarios/measured/` 和 `data/scenarios/truth/`。可用 `--seed 12` 指定其他 seed，或用 `--output-root <路徑>` 指定輸出根目錄。這一步只產生 A 組輸入資料，沒有執行策略或實驗評估。測試可執行：

```bash
python -m unittest discover -s tests -v
```

A 組原始程式與 README 未修改。A 組驗收測試另以 `python -m unittest sim.tests.test_workpackage_a -v` 執行。

根目錄的 `README.md` 提供專案入口與示意成果執行方式；本文件說明 E 組整合細節。

## 示意成果展示

安裝 `numpy`、`matplotlib` 後，在專案根目錄執行：

```bash
python -m pip install numpy matplotlib
python -m demo.prototype
```

開啟 `data/results/prototype/index.html`。頁面包含三項指標比較、近遠切換與門檻抖動曲線。`summary.csv` 保存各情境與策略的數值。也可用 `--seed 12 --output-dir <路徑>` 指定輸出。

### 示意參數與計算方式

- A 固定在 MID，B 依當筆有效雙眼視線估計需求並選最近焦度，C 使用時間常數 200 ms 的指數平滑及 ±0.125 D 遲滯。
- 三段焦度為 0.5、1/0.7、1/0.35 D。鏡片採時間常數 25 ms 的一階響應。無有效雙眼資料時維持上一命令。
- 平均絕對離焦比較真值與模擬鏡片焦度。延遲取區段改變後首次進入 ±0.25 D 的時間，僅對到達事件取中位數，未到達次數列在 `unreached_events`。無到達事件時延遲為 NaN。
- 不必要切換計數為同一真值區段內的狀態改變次數。清晰比例以誤差不超過 0.25 D 的樣本比例計算。

這些參數與算法供展示討論，尚未接入 B／C／D 正式模組。延遲未要求持續維持清晰，正式驗收需另行確認。圖表標示模擬，尚未產生模糊影片或完成 720 組正式實驗。

### 互動對焦展示

執行 `python -m demo.interactive` 產生 `data/results/interactive/index.html`，再用瀏覽器開啟。頁面可切換情境、播放、調整速度和拖曳時間，並排顯示三種策略的模擬清晰度、鏡片焦度與狀態。下方曲線會標出目前時間。

展示使用自訂策略、鏡片參數和插畫。模糊程度依殘餘離焦示意，無實際光學影像校正。頁面包含預先生成的資料，可離線開啟。產生新頁面需要 A 組 `sim/`、NumPy 與 Matplotlib，可使用 `--seed` 和 `--output-dir` 指定設定。
