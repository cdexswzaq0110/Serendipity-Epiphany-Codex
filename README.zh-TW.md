<div align="center">

# Serendipity — Epiphany · Codex

[English](README.md) · **繁體中文**

**多模型協作開發 · 可驗證的執行閉環 · 可追溯的記憶恢復**

Python 3.11+ · 標準庫實作 · MIT License

[快速開始](#立即驗證) · [模型分工](#開發任務如何分工) · [執行流程](#真正執行與目標-agent) · [記憶恢復](#記憶能做什麼) · [文件導覽](#文件導覽)

</div>

> 本頁保留中文版。連結到的 `docs/` 與 skills 已改為英文；翻譯前的中文原文在 [commit `e39f37a`](https://github.com/cdexswzaq0110/Serendipity-Epiphany-Codex/tree/e39f37a5c4f22cb861898def0aaa7d8617aec102)。

Codex 開發工具：可獨立使用的執行 harness，以及以模型決策驅動的目標 Agent。Python 3.11+，只用標準庫。有 Agora 時由 Agora 執行並注入同步的 SE skills；`se.py` 是沒有 Agora 時的獨立模式。

這是從原 Serendipity — Epiphany 的工作流與記憶治理設計改編的獨立 Codex 版本，保留 MIT 授權。來源專案沒有被覆寫。參考取捨見 [現況分析](docs/INSPECTION.md) 與 [實作規格](docs/IMPLEMENTATION_PLAN.md)。

## 架構總覽

核心負責理解目標與整合成果；worker 依難度分工。只有依賴已完成、寫入範圍不衝突的工作會並行，最多同時 3 個 worker。

```mermaid
flowchart TB
    Goal["使用者目標<br/>完成條件 · 寫入範圍 · 資源限制"]
    Kernel["Astra Kernel<br/>規劃 · 拆解 · 調度 · 最終驗收"]
    Skills["按需載入的工程技能<br/>探索 · 設計 · 除錯 · 審查 · Git"]
    Queue["依賴與寫入範圍檢查<br/>依難度選模型"]

    subgraph Workers["獨立工作 · 最多 3 個並行"]
        direction LR
        Luna["Luna<br/>簡單且驗收明確"]
        Terra["Terra<br/>一般開發與測試"]
        Sol["Sol<br/>複雜或高風險實作"]
    end

    Runtime["Codex 執行層<br/>app-server 工作 task · 獨立 Git 副本"]
    Verify["固定驗收命令<br/>有限修復與模型升級"]
    Integrate["依序整合 patch<br/>整合檢查 · 記憶 epoch 檢查"]
    Output["可交付成果<br/>patch · 執行報告 · 用量 · 驗證紀錄"]

    Goal --> Kernel
    Skills -.-> Kernel
    Kernel --> Queue
    Queue --> Luna & Terra & Sol
    Luna & Terra & Sol --> Runtime
    Runtime --> Verify --> Integrate --> Output

    classDef kernel fill:#8957e5,stroke:#6e40c9,color:#fff
    classDef worker fill:#1f6feb,stroke:#1158c7,color:#fff
    classDef checked fill:#238636,stroke:#196c2e,color:#fff
    class Kernel kernel
    class Luna,Terra,Sol,Runtime worker
    class Verify,Integrate,Output checked
```

| 使用方式 | 誰決定下一步 | 如何判定完成 |
|---|---|---|
| `se.py run` — 執行 harness | 預先定義的任務與依賴 | 固定任務檢查與整合檢查 |
| `se.py agent` — 目標 Agent | Kernel 根據目標與觀察結果決定派工 | 仍須通過使用者指定的固定驗收 |

啟動前可用 `doctor --live` 查詢 app-server `model/list`。路由保留 requested model，並記錄 resolved model、來源與降級原因；`models_cache.json` 只作診斷提示。

---

## 立即驗證

在此專案根目錄開啟終端機：

```powershell
# Windows PowerShell / PowerShell 7；需要 Python 3.11+、Git、Codex CLI
python se.py doctor
python se.py plan --json examples/tasks.json
python se.py demo
python se.py test
python se.py doctor --live
python se.py safety-probe
```

`plan` 回傳模型與不衝突的執行批次；`demo` 在暫存資料庫實際演練污染與恢復；`test` 執行回歸測試。以上指令均不呼叫推論模型、不使用付費 API。`doctor --live` 只讀本機 app-server 的能力清單；`safety-probe` 只操作拋棄式測試檔。

2026-09-07 的歷史結果顯示模型清單沒有當時要求的 Astra。v0.4 起，`doctor --live` 會用即時清單產生 resolved profile 並說明降級；其他未就緒項目（例如 hooks 未受信任）仍會使整體診斷失敗。完整驗證及界線見 [EVALUATION.md](docs/EVALUATION.md)。

## 開發任務如何分工

| 工作 | 角色 | 模型 | 推理等級 |
|---|---|---|---|
| 核心調度、系統規劃、架構與最終整合 | kernel | 專案預設；live 時可解析降級 | 依 resolved profile |
| 複雜、高風險、高不確定性的工作 | sol | `gpt-5.6-sol` | high |
| 一般開發與測試 | terra | `gpt-5.6-terra` | medium |
| 簡單、低風險且驗收明確的工作 | luna | `gpt-5.6-luna` | low |

在 Codex 開啟此資料夾，使用 `$se-kernel` 並描述目標。核心先確認完成條件，再使用 Codex 原生子 Agent 派發獨立工作。每份工作包含目標、輸入、寫入範圍、依賴、驗證、停止條件；最多同時 3 個 worker。這些是目前任務的子 Agent，無需為每個小步驟建立使用者側欄任務。

原生配置在 `.codex/config.toml` 與 `.codex/agents/*.toml`。路由器從這些檔案讀模型，不重複維護另一份模型清單。`plan` 只規劃；v0.2 的 `run` 真正啟動 Codex app-server 工作 task，`agent` 則由模型觀察目標、自行決定派工並接收驗證結果。兩者都留下 thread/turn ID、宿主模型資料、用量和整合 patch，詳見 [執行操作](docs/EXECUTION.md)。

若要求的模型不存在，live 執行以 app-server 清單選擇其預設／可用模型，並留下 requested、resolved、來源與原因；不猜 alias。使用量耗盡、需求不足、寫入範圍重疊或依賴循環仍會明確停止。

## 真正執行與目標 Agent

```mermaid
flowchart TD
    Plan["計畫與任務契約<br/>固定驗收 · 依賴 · 寫入範圍"]
    Dispatch["真正派工<br/>在獨立 Git 副本執行"]
    Trace["記錄執行證據<br/>thread / turn · 宿主模型 · 用量"]
    Check{"任務檢查通過？"}
    Retry{"尚有嘗試額度？"}
    Repair["根據失敗證據修復<br/>第三次嘗試可升級一級"]
    Merge["依序整合已驗證的 patch"]
    Final{"整合檢查與<br/>記憶 epoch 有效？"}
    Patch["輸出 result.patch 與報告"]
    Apply["明確使用 --apply<br/>且目標 HEAD 與工作目錄未變動才套用"]
    Stop["停止並保留證據<br/>回報失敗或阻擋原因"]

    Plan --> Dispatch --> Trace --> Check
    Check -->|是| Merge --> Final
    Check -->|否| Retry
    Retry -->|是| Repair --> Dispatch
    Retry -->|否| Stop
    Final -->|是| Patch
    Final -->|否| Stop
    Patch -.-> Apply

    classDef step fill:#1f6feb,stroke:#1158c7,color:#fff
    classDef checked fill:#238636,stroke:#196c2e,color:#fff
    classDef bounded fill:#bf8700,stroke:#9e6a03,color:#fff
    class Plan,Dispatch,Trace,Merge step
    class Patch,Apply checked
    class Retry,Repair,Stop bounded
```

```powershell
# Windows PowerShell；目標須為乾淨且已提交的 Git 專案，以下命令會使用模型用量
python se.py run --project C:/work/my-project --json C:/work/task.json
python se.py agent --project C:/work/my-project --json C:/work/goal.json
```

每個 worker 使用獨立 Git 副本；有依賴的工作等候上游完成。預設先單次執行，再由外層固定 argv 驗收；只有驗收失敗才進入有限修復，最多三次且第三次可升級一級。成功不再多呼叫模型作「完成」判斷。這個預設來自 [PILOT_RESULTS](docs/PILOT_RESULTS.md)：小樣本中 closed-loop 比 single-pass 更慢、更貴且通過率更差。預設只產生已驗證 patch，加 `--apply` 才套回未變動的目標。

目標 Agent 每輪在報告保存可查詢的基線、記憶 epoch、已驗證任務、patch hash 與剩餘預算；相同派工累計失敗兩次後阻擋第三次重派。詳見 [執行操作](docs/EXECUTION.md)。

固定驗收命令在本機執行，必須由操作者信任。STOP、權限拒絕、失效的記憶 epoch 等阻擋不會被一般修復重試繞過；用量依宿主回報追蹤，並非硬性帳單上限。

十三個技能保持按需載入：SE bundle 的九個核心 skill，加上 Codex 專屬的 kernel、memory、recover、Git。規格與品質審查分開，Kernel 只拿短索引，需要時才讀細節。

相同真實任務的對照入口是 `python se.py benchmark --json examples/benchmark.json`。它使用固定 commit、固定驗收、相同模型／effort 比較流程，再固定流程／effort 比較模型；詳見 [評測設計](docs/BENCHMARK.md)。測試通過和評測結果必須分開解讀。

已完成一次真實目標 Agent 執行，以及兩項專案任務的模型／流程試跑。結果與發現的缺陷見 [v0.2 實測報告](docs/PILOT_RESULTS.md)；現有小樣本沒有證明整體效率勝過原版。

2026-09-22 的 v0.3 補強：新增 `recover` 事故處理入口、未確認外部效果的解封限制、隔離期間的可追蹤補償，以及跨 kernel/worker 的 epoch 檢查。設計、圖片五層防護的落實方式與驗證界線見 [v0.3 迭代紀錄](docs/ITERATION_V03.md)。本機最新能力查詢仍未列 Astra；保留指定核心模型並回報阻擋，不自動降級。

## 記憶能做什麼

```mermaid
flowchart TB
    subgraph Admission["日常使用：記憶是資料，不能成為政策"]
        direction TB
        Source["來源與修訂證據"] --> Candidate["候選記憶"]
        Candidate --> Review["操作者核對與核准"]
        Review --> Active["有效且已核准的版本"]
        Active --> Receipt["召回與 receipt 同交易提交"]
        Receipt --> Used["記錄使用關聯<br/>run → artifact / effect"]
    end

    subgraph Recovery["污染處理：隔離、追溯、人工核對、重新開始"]
        Incident["發現污染修訂"] --> Freeze["隔離記憶 · 凍結 scope<br/>更新 epoch，使舊執行失效"]
        Freeze --> Trace["追溯已記錄的下游產物與外部效果"]
        Trace --> Reconcile["操作者核對與補償<br/>必要時審閱快照恢復；保留永久撤銷"]
        Reconcile --> Gate{"操作者已核對產物與外部狀態<br/>且無未結案的因果關聯效果？"}
        Gate -->|否| Frozen["維持隔離並補齊證據"]
        Frozen --> Reconcile
        Gate -->|是| Release["操作者解除隔離"]
        Release --> Fresh["建立全新 Codex 任務<br/>僅使用重新驗證的資料"]
    end

    Used -.-> Trace
    Freeze --> Handoff["recover 事故交接<br/>向指定執行送出 STOP 請求<br/>嘗試一致備份並記錄成功或失敗"]

    classDef data fill:#1f6feb,stroke:#1158c7,color:#fff
    classDef caution fill:#bf8700,stroke:#9e6a03,color:#fff
    classDef checked fill:#238636,stroke:#196c2e,color:#fff
    class Source,Candidate,Receipt,Used data
    class Incident,Freeze,Frozen,Handoff caution
    class Active,Release,Fresh checked
```

記憶是有來源的資料，不能修改系統指令、模型、權限或驗收條件。外部文件即使獲准成為事實，也保留 external 來源。STOP 是停止請求，必須另行確認執行已停止；備份與隔離也不會清除既有模型上下文。

- Worker MCP 只能提出候選、召回已核准版本、記錄使用與產物、要求隔離。
- 操作者 CLI 才能核准、永久撤銷、撤銷准入政策、恢復與解除隔離。
- 召回先提交 receipt 才回傳內容；儲存失敗不回傳記憶。
- 污染會沿已記錄的依賴鏈標記下游，並讓舊 epoch 的執行失效。
- 快照只在原資料庫與安全日誌仍存在時使用；永久撤銷不會被舊快照覆蓋。
- 外部操作有 planned / applied / uncertain 等紀錄，補償必須有對應結果與操作者證據。工具不假裝能收回已寄出的信或自動恢復所有外部系統。

完整操作、每個 API 欄位與事故流程見 [記憶操作手冊](docs/MEMORY_RUNBOOK.md)。

已知污染修訂時，可用 `python se.py recover --db DATABASE --scope SCOPE --json REQUEST.json --run RUN_DIRECTORY`，一次隔離記憶、向指定且綁定相同記憶庫的執行寫入 STOP、嘗試產生一致 SQLite 備份，並保留事故交接檔。備份失敗會在報告中標示為不可用，不會自動解除隔離。此指令不呼叫模型、不覆蓋工作成果、不宣稱清除了既有模型上下文；完整可執行範例見操作手冊。

## 啟用方式與權限界線

一般 CLI 是 **governance 模式**。若 Agent 可以直接寫 SQLite、修改 broker 程式或執行操作者 CLI，就能繞過角色規則。短 prompt、關鍵字過濾、hooks 都不能取代權限隔離。

```powershell
# Windows PowerShell；只建立本專案的狀態目錄、產生可審閱設定
New-Item -ItemType Directory -Force .se-state | Out-Null
python se.py memory-config --db .se-state/memory.sqlite --scope project
```

產生器輸出有實際絕對路徑的 MCP 與 permissions 設定片段，不改全域設定。MCP 以固定 worker 權限啟動；沙箱拒絕直接讀寫狀態目錄，保護 `.codex`、skills 與 broker 程式。詳見手冊中的啟用步驟：先移除各載入層的舊 `sandbox_mode` 設定，再合併新設定並建立**新任務**。其他 MCP、瀏覽器、連接器與核准後的外部工具有獨立權限，必須另行限制。

目前已驗證的是拋棄式沙箱中的檔案邊界，並未替目前全權限任務切換權限。Hooks 的載入與信任狀態由 Codex 管理；請檢閱專案 hook 後在 Codex 的 hooks 介面明確信任。安裝工具不繞過信任機制。

## 安裝到另一個專案

先從明確指定的 SE bundle 同步 skill（不猜 sibling repo，也不用 symlink）：

```powershell
# Windows PowerShell
python scripts/sync_skills.py install --bundle C:/path/to/se-bundle-3.0.0 --dest .agents/skills
python scripts/sync_skills.py check --dest .agents/skills
```

> `.agents/skills/` 已內含 SE 3.0.0（[`0712a40`](https://github.com/cdexswzaq0110/Serendipity-Epiphany/tree/0712a405c688561a2eac00ff5536d09de6083594)）的九支核心 skill，這是第一個英文版 bundle；要換版本時才需要執行 `install`。

預設只安裝九個核心 skill；需要 SE extended 集合時才加 `--with-extended`（例如 2.2.0 新增的 `se-agent-eval`：為 LLM 功能或 agent 設計可重跑的評估）。四個 Codex 專屬 skill 的 canonical 來源在 `skills-local/`，同步器會拒絕名稱衝突並以暫存目錄驗證後整體替換目的地。

```powershell
# Windows PowerShell；先將 $target 設為你要使用的現有 Git 專案
$target = Read-Host '目標 Git 專案的完整路徑'
python se.py install --target $target
python se.py install --target $target --apply
```

第一個指令只列計畫；第二個新增 `.codex` 原生角色、13 個 skills、精簡 `AGENTS.md` 與 `.se-codex` runtime/文件。已有檔案內容不同就整批停止，不覆寫、不自動合併。相同內容可重複安裝。沒有全域安裝、沒有依賴套件下載；遇既有 AGENTS/config 時，依 dry-run 清單逐項整合即可。

安裝後從目標根目錄執行 `python .se-codex/se.py demo`；診斷目標配置時加 `--project .`。解除安裝請依安裝結果的 created 清單審閱個別新增檔案；工具沒有提供會誤刪其他檔案的遞迴解除安裝。

## 專案結構

```text
Serendipity-Epiphany-Codex/
├── AGENTS.md                 # 精簡入口、交付與記憶邊界
├── se.py                     # CLI 入口
├── .codex/
│   ├── config.toml           # Codex 原生設定
│   └── agents/               # Astra / Sol / Terra / Luna 角色配置
├── skills-local/             # 4 個 SE-Codex 專屬 canonical skills
├── scripts/sync_skills.py    # 合併、原子安裝與 hash 驗證
├── .agents/skills/           # 9 個 SE 核心＋4 個本機 skill 的生成結果
├── src/se_codex/             # 調度、執行、記憶與恢復 runtime
├── tests/                   # 回歸與整合測試
├── examples/                # 任務、目標與評測契約範例
└── docs/                    # 操作手冊、設計與實測證據
```

## 文件導覽

| 想做什麼 | 閱讀文件 |
|---|---|
| 執行開發任務或啟動目標 Agent | [執行操作與契約](docs/EXECUTION.md) |
| 管理記憶、處理污染、確認恢復步驟 | [記憶操作手冊](docs/MEMORY_RUNBOOK.md) |
| 理解 v0.3 的安全補強與驗證範圍 | [v0.3 迭代紀錄](docs/ITERATION_V03.md) |
| 比較 harness 改善與模型差異 | [評測設計](docs/BENCHMARK.md) · [真實試跑結果](docs/PILOT_RESULTS.md) |
| 查看環境診斷與沙箱測試的限制 | [驗證紀錄](docs/EVALUATION.md) |
| 理解原版取捨與實作邊界 | [現況分析](docs/INSPECTION.md) · [實作規格](docs/IMPLEMENTATION_PLAN.md) |
| 規劃更通用的自主能力 | [AGI 導入構想](docs/AGI_ROADMAP.md) |

## 下一輪優先順序

若目標是往更通用、自主且能累積可靠經驗的 Agent 發展，見 [AGI 導入構想](docs/AGI_ROADMAP.md)。這是分階段設計提案；不將多模型與長期記憶直接宣稱為 AGI。

1. 在實際提供 Astra 且額度可用的主機，完成原生多模型任務驗收，記錄延遲、耗用量與返工率，再調整難度分級。
2. 在專用 worker 任務啟用生成的權限配置，驗證 MCP、其他工具與實際資料庫的整體邊界；高敏感環境改用獨立 OS 身分或受管 broker。
3. 為真正使用的外部工具接入 receipt 與補償介面。先接 Git/檔案工作流，再根據需求擴充。
4. 依實際召回品質決定是否需要語意檢索。現版採關鍵字檢索，不先加入向量資料庫。

不包含全域記憶匯入、既有聊天內容清洗、跨資料庫災難重建、自動部署或 GitHub 推送。這些都需要各自的資料與驗收條件。
