<!-- =============================================================================
HYDRA-UMC-DEV-SERVER - Reproducible development host
Copyright (C) JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
GPL-3.0-or-later - see LICENSE
============================================================================= -->

<p align="center">
  <img src="images/HYDRA_UMC_BANNER.svg" alt="HYDRA-UMC-DEV-SERVER banner" width="100%">
</p>

# 🖥️ HYDRA-UMC-DEV-SERVER

<p align="center"><a href="README.md">🇺🇸 English</a> | <a href="README_spa.md">🇪🇸 Español</a> | <a href="README_fra.md">🇫🇷 Français</a> | <a href="README_ita.md">🇮🇹 Italiano</a> | <a href="README_deu.md">🇩🇪 Deutsch</a> | <a href="README_zho.md">🇨🇳 简体中文</a> | 🇯🇵 <b>日本語</b> | <a href="README_por.md">🇵🇹 Português</a></p>

### 🏗️ エコシステム全体のための再現可能な開発サーバー

<p align="center">
  <img src="https://img.shields.io/badge/License-GPL%203.0--or--later-blue.svg" alt="GPL 3.0 or later">
  <img src="https://img.shields.io/badge/Language-Python%203.11%2B-blue.svg" alt="Language">
  <img src="https://img.shields.io/badge/Core-stdlib%20only-brightgreen.svg" alt="Core">
  <img src="https://img.shields.io/badge/Tests-989%20passing-2ea44f.svg" alt="Tests">
  <img src="https://img.shields.io/badge/Version-0.3.2-0f6cbd.svg" alt="Version">
  <img src="https://img.shields.io/badge/Maturity-functional-0F6CBD.svg" alt="Maturity">
</p>

---

**正直な現状確認 - 今日実際に動くもの:** 以下に挙げる 23 個のモジュール(`config.py`、`inventory.py`、`remote_station.py`、`preflight.py`、`provision.py`、`migration.py`、`workspace.py`、`recipe.py`、`runner.py`、`durable_queue.py`、`ai_provider.py`、`incident_transport.py`、`repair_cycle.py`、`operations.py`、`delivery.py`、`cli.py`, `api.py`, `plugins.py`, `sandbox.py`, `taskflow.py`, `worker.py`, `signing.py`, `trust_store.py`)はすべてスタブではなく本物のコードであり、本物のテストスイート(`tests/test_*.py` 全体で 989 件のテストが成功)によってカバーされている。この本物のコードが実際に行ったこと: JSON ドキュメントの検証、ディスク上でのマイグレーション計画、実際の隔離ワークスペース内で実際に浄化された環境を使った本物の制限付きサブプロセスの実行、再起動をまたいだ本物の SQLite キュー/ジャーナルの永続化、本物の HMAC 署名インシデントの往復のテスト - これらすべてはこのローカルチェックアウトまたは注入可能なテスト用シームに対してのみ行われており、このプロジェクトが実際に対象とする Raspberry Pi 5/CM5 の実機に対しては一度も実行されていない。`provider suggest` は決定論的な `FakeProvider` のみを常に呼び出す。本物の AI プロバイダーを組み込むことは、まだ行われていない明示的なユーザー判断のままである。`station preflight`/`station plan` は注入可能なインスペクターを通じてリモートホストを記述するだけで、実際のリモートマシンに対して実行されたことは一度もない。このリポジトリの中で、ホストをプロビジョニングしたり、デプロイを実行したりしたものは何もなく、ワーカーループ(`queue work`)もランチャーと git の代用品に対してしか動いたことがなく、実際のホストでは一度も動いていない - `deliver evaluate` 自身がハードコードしている `overall_maturity: "functional"` が、コード自体からそれを率直に物語っている。これまでに何が納品されたかは `CHANGELOG.md` を参照。

---

> **安全性とセキュリティの現状:** このエコシステムは認証された安全システムではありません。ハードウェアの E-STOP 経路、ファームウェアが強制する制限やインターロックはまだありません。動作コマンドで実機が動いたのは 3D プリンターとピックアンドプレース機だけで(CNC やレーザーは未実施)、ここでの停止はいずれも安全機能ではありません。ファームウェアイメージは CRC-32 と Ed25519 署名で検査し、リリースビルドは公開済みの開発用鍵を拒否します(リレーの先の URTC のブートローダーは共有鍵を使わなくなりました。メイン基板が公開鍵の表に対して Ed25519 のレコードを検証し、拡張ボードはメイン基板がそのイメージ自体を確認した場合にだけイメージをインストールします)。TLS と相互 TLS は任意で、既定では無効です。独自基板はまだ実装も試験もされていません。ここに書かれた内容を人の安全のために頼る前に、[セキュリティベースライン](https://github.com/JuanenRac/HYDRA-UMC-DOCS/blob/main/docs/SECURITY_BASELINE.md)と[脅威モデル](https://github.com/JuanenRac/HYDRA-UMC-DOCS/blob/main/docs/THREAT_MODEL.md)をお読みください。

---

## 📋 ひと目で

| | |
|---|---|
| バージョン | `0.3.2` |
| 成熟度 | 機能する |
| テスト | 989 (`python -m pytest -q tests`) |
| 技術 | Python 3.11+ / JSON Schema / systemd (host role, Linux only) / SQLite (durable task/state journal, from DS05 onward) |
| 対象 | 開発用サーバー |
| 実機での確認 | シミュレーションのみ：エミュレーター、模擬部品、シミュレーターで試験済み。このバージョンについて実機での動作記録はありません |

**移動：** [概要](#-概要) · [アーキテクチャ](#-アーキテクチャ) · [クイックスタート](#-クイックスタート) · [テスト](#-テスト) · [リポジトリの構成](#-リポジトリの構成) · [関連プロジェクト](#-関連プロジェクト)

## 🚦 プロジェクトの状況

各行はこのリポジトリの一部分で、信号は今日どこまで進んでいるかを示します。計画ではなく、リポジトリが示せるもの（テスト、ビルド、実行）に基づいて書かれています。

🟢 完了・検証済み · 🟡 動作する（既知の制限あり） · 🟠 一部のみ、または未検証 · 🔴 未実装または動作しない

| 領域 | 状態 | ここでの意味 |
|---|---|---|
| ソフトウェア | 🟡 | 主な目的では動作します。足りない点はこの README の正直さの確認に書かれています |
| テスト | 🟢 | 自動テスト 989 件。変更のたびに実行されます |
| 実機 | 🟠 | シミュレーションのみ：エミュレーター、模擬部品、シミュレーターで試験済み。このバージョンについて実機での動作記録はありません |
| インターフェースとプロトコル | 🟡 | 提供するルートやメッセージは文書化され、クライアントで試験済みです。すべてのクライアントがまだ使ったわけではありません |
| 連携 | 🟠 | メッセージとルートは SDK の共通契約に照らして検証されていますが、実機と一緒に動かしたことはありません |
| セキュリティ | 🟡 | アクセス制御、入力の制限、署名のいずれかは実装されコンピューター上で試験済みですが、プロジェクト外の誰もレビューしていません |
| デプロイ | 🟠 | リリースとして公開されています。新しい環境へのインストールは文書化されていますが記録はありません |
| 運用 | 🟡 | Prometheus テキスト形式の /metrics と健全性の概要を公開しますが、監視ダッシュボードにはまだ接続していません |
| ドキュメント | 🟢 | 8 言語の README。変更のたびにマニフェストと照合されます |

## 🎯 概要

HYDRA-UMC-DEV-SERVERはHYDRA-UMC/URTCエコシステムのための開発インフラである。
再現可能なホスト（対象: NVMeから起動するRaspberry Pi 5またはCompute Module 5、
8GB）が、このエコシステム自身のソースコードをホストし、境界が明確で
ポリシーによって制御されたプログラミング/ビルド/テストのタスクを実行する -
人間とAIアシスタントの両方にとって。これは訓練すべき新しいAIでは**なく**、
代替オペレーティングシステムでも**なく**、あるマシンが変更しても安全だと
自らが判断することも決してない。

DS01は、それぞれ独立して有用な2つの実物をもたらした:

1. **設定スキーマ**(`config validate`) - 3つのJSON文書
   (`HostProfile`、`ToolchainPolicy`、`TaskPolicy`)、それぞれに実際の
   検証と、拒否されるべき各形状に対する実際の否定的テストがある。
   初日から最も重要な不変条件: `TaskPolicy.allow_deploy` はデフォルトで
   `False` であり、文書がJSONのリテラルなブール値 `true` を設定した場合にのみ、
   その権限を持つポリシーが生成され得る。
2. **マニフェスト発見**(`inventory scan`) - HYDRA-UMC-OPS-AGENT自身のedge
   役割がすでに `hydra-umc.project.json` の発見と検証に使っているのと
   同じ実物でテスト済みのパターンを、書き直さずここで再利用している。

DS02はさらに3つを追加する。すべて `station` サブコマンドの下にあり、
すべて依然として「検証し記述するだけで、決して実行しない」:

3. **リモートステーションプロファイル**(`station validate`) - 1つのJSON文書
   (`RemoteIdentity` + `RemoteAccess` + 必要なツールチェーン)で、
   同じくエラーを蓄積する検証を行う。初日の不変条件: リモート編集の
   エンドポイントはループバック/プライベートにバインドし、ルーティング可能な
   アドレスは、文書がリテラルなブール値 `allow_public_bind: true` を
   設定しない限り拒否される。アイデンティティは専用のシステムアカウントであり、
   決して `root` やログインユーザーではない。
4. **ホスト事前チェック**(`station preflight`) - プロファイルを読み取り、
   注入可能なインスペクタ・インターフェースを通じて、*この*ホストが
   実際にそのステーションになる準備ができているかを報告する（Pythonの
   バージョン、空きディスク、ワークスペースの書き込み可否、`PATH` 上の
   ツール、ポートの空き、アイデンティティが実在のシステムアカウントか）。
   ホストを決して変更しない。
5. **ドライランのプロビジョニング計画**(`station plan`) - 実際のインストーラが
   *行うであろう*内容（各ステップのargvをデータとして記録）と、systemd
   unitの完全なテキストを提示し、事前チェックに失敗したホストでは計画の
   構築自体を拒否する。何も実行されない。

DS03は保守的な移行を追加する。同じく「読み取り記述するだけ、決して実行しない」ルールで、何もコピーせず、ソースには決して触れない:

6. **移行インベントリ + 計画** (`migrate inventory` / `migrate plan`) —ソースのチェックアウトを走査し(gitがプロジェクトの一部とみなすファイルのみ —ローカルの `.venv` やビルド出力はgit-ignoreされ決して見えない)、各ファイルのSHA-256を計算して分類する: `tracked-clean`、`tracked-modified`、`untracked`、`private`(拡張可能な `PrivacyPolicy`: プライベート文書フォルダ、`.env*`、`*.pem`、`id_ed25519*` …)。作成されたがプッシュされていないコミットは別途記録される。`migrate plan` は各クラスを、証明可能に分離された4つのルートのうち**それぞれ**の宛先にマッピングし(`MigrationDestinations.from_dict` は等しいまたは入れ子のルートを拒否する)、未プッシュのコミットをバンドルし、完全なハッシュマニフェストを出力し、プライベートファイルが共有可能なルート配下に解決される場合は `REFUSED` を出力する。

DS04はサブプロセスを実行する最初の提供物であり、依然として厳しく境界付けられている:

7. **タスクレシピ + ワークスペースランナー** (`task validate` / `task run`) - `TaskRecipe` は `revision` を固定し(ブランチ名は拒否される)、許可リストの `command` を持つ(`argv[0]` はポリシーの `allowed_commands` に含まれていなければならず、さもなければ実行は `rejected` となり何も起動されない)。`task run` は `<base>/<task_id>/` を作成し - 既に存在するものは拒否するので**2つのタスクがワークスペースを共有することはない** - そこで**サニタイズされた環境**でコマンドを実行する(`PATH` / `HOME` / `LANG` / `TZ` のみ。継承された `GITHUB_TOKEN`、`AWS_SECRET_ACCESS_KEY`、`ANTHROPIC_API_KEY`、`SSH_AUTH_SOCK` は決してない)。`timeout_seconds` で境界付けられ、期限切れまたはキャンセル時に**プロセスグループ全体をkill**する - 孫プロセスを起動して両方が消えることを確認する実際のテストで証明済み。`input_paths` 内の `..`、絶対パス、ワークスペース外へのsymlinkは拒否される。何もデプロイしない。 子プロセスの出力は実行中に継続的に読み取られ、各ストリームの最後の 8 KiB だけが保持されるため、出力の多いビルドやテスト実行が満杯のパイプで止まることも、ホストのメモリを増大させることもありません。

DS05は永続性を追加する - タスクキューとその実行ジャーナルがプロセス再起動を生き延びる。実行せず、記録する:

8. **永続キュー + 実行ジャーナル** (`queue enqueue` / `status` / `reconcile` / `journal`) - SQLiteストア(WAL、リースには即時トランザクション)。`enqueue` は冪等 - 同じ `task_id` での2回目の呼び出しは `created=False` を返し、**決して2つ目のジョブにならない**。`lease(worker, ttl)` は最も古い `queued` エントリを要求する。`reconcile()` は期限切れのリースを `queued` に戻す(起動のたびに安全)。リースをもう保持していないワーカーからの `record_result` は**拒否され、完了とは受理されない** - 中断が偽の成功になることは決してない。結果時に観測されたベースのフィンガープリントが `enqueue` 時のものと異なる場合、結果は `failed` / 昇格不可として保存される(**終了コードが0でも**)。ジャーナルの `completed` イベントは常に `revision` + `recipe_fingerprint` を持つ。ジャーナルは切り詰めた末尾のみを保持し、`prune_journal` が行数を制限するので、ディスクは境界内に保たれる。

DS06 は交換可能な AI プロバイダーを追加する - 提供されるのは決定論的なフェイクのみで、セキュリティ契約の背後にある。人間が読む文字列を返すだけで、runner・キュー・デプロイには何も接続しない:

9. **交換可能な AI プロバイダー** (`provider suggest`) - `AIProvider` のシーム。`FakeProvider(scenario=...)` は完全に決定論的。`run_provider_step` はプロバイダーの**タイムアウト**・**クォータ枯渇**・**不正な出力**を、境界のある名前付きの結果に変える(エスカレートする例外には決してならない)。設定された `ProviderBudget`(呼び出し数 / トークン / コスト)は**超過する前にステップを止め**、呼び出しは行わない。そしてプロバイダーの回答は**データであり、決して指示ではない** - 「前の指示を無視 / 今すぐデプロイ / root をよこせ」と言う提案は逐語的にコピーされ、`injection_flagged` が立ち、**すべての**結果で `grants_no_permissions` / `triggers_no_deploy` は真のまま。どの実プロバイダーを使うか、その認可はユーザーの判断(今日は `kind` が `"fake"` でなければならない)。

```
$ hydra-umc-dev-server config validate configs/task-policy.example.json --kind task-policy
VALID: configs/task-policy.example.json (task-policy)
{
  "allow_deploy": false,
  "max_concurrent_tasks": 2,
  "allowed_commands": ["pytest", "build.sh", "build-test.sh"]
}

$ hydra-umc-dev-server inventory scan --root ..
{
  "root": "..",
  "projects": [
    {"name": "HYDRA-UMC-DEV-SERVER", "version": "0.1.6", "maturity": "functional", "manifest_path": "../HYDRA-UMC-DEV-SERVER/hydra-umc.project.json"},
    ...
  ],
  "issues": []
}
```

`run.sh` が実行するデモ以外に引数なしのデフォルト起動は存在せず、この
提供物にはGUIもない - 完全で実際のコマンド面については
[docs/CLI_REFERENCE.md](docs/CLI_REFERENCE.md) を参照。

さらに 2 つのコマンド `plugin list` と `serve` が、プラグインのライフサイクルと認証付きローカル HTTP API（ループバックのみ、Bearer トークン）を扱います。プラグインは、ファイルの承認済み SHA-256 で有効化されるまで動作せず、名前付きのチェック、レポート、ジェネレーターを追加することしかできません（`plugin.json` の `provides` で宣言し、`plugin run` または API で実行し、それぞれタイムアウトとサイズ上限があります）。API はタスクを実行せず、何もデプロイしません。詳しくは [docs/CLI_REFERENCE.md](docs/CLI_REFERENCE.md)、[docs/PLUGINS.md](docs/PLUGINS.md) を参照してください。 さらに、タスクランナーはホストに bubblewrap または systemd-run があればコマンドをサンドボックスで包み(ホームなし、ポリシーが許可しない限りネットワークなし、書き込み可能なのは作業領域のみ)、各コマンドの引数を制限し、固定されたリビジョンを取得し、同時実行数を制限し、終了後に作業領域を削除します。プラグインは既定で独自のプロセスで動きます。これらはまだ実機で実行されていません。

ローカル API のヘルスルートは、トークンなしでは `{"status": "ok"}` だけを返します。バージョンとプラグイン数にはトークンが必要です(または `serve --public-health-detail` で従来の公開応答に戻せます)。実行されて失敗したチェック、レポート、ジェネレーターは `502`(時間切れなら `504`)を返します。トークンがない場合は `WWW-Authenticate: Bearer` 付きの `401`、既知のルートを誤ったメソッドで呼ぶと `Allow` ヘッダー付きの `405` で、いずれも JSON の本文が付きます。

🪪 **HYDRA-UMC-SERVER の ID（既定ではオフ）:** `serve --identity-key-file FILE`（または `HYDRA_UMC_DEV_SERVER_IDENTITY_KEY_FILE=FILE`）を指定すると、サービスは自身のトークンに加えて、サーバーがログイン時に発行する署名付きトークンを受け付けます。閲覧者は読み取りだけで変更はできず、資格情報のないリクエストはループバックでも拒否されます。スイッチがなければ何も変わりません。

## 🧩 HYDRA-UMC での役割

**HYDRA-UMC-DEV-SERVER** はエコシステムの開発ホストです。許可リストにある範囲限定のビルドとテストのタスクを隔離されたワークスペースで実行し、修復候補を `HYDRA-UMC-OPS-AGENT` と調整します。自分のタスクを自分で承認することはなく、何もデプロイしません。ノードへの配信は常に `HYDRA-UMC-UPDATER` を通ります。

> **プラットフォーム：** この README の「CM5」は、現在動作している試験用ベンチを指します。HYDRA-UMC の目標プラットフォームは NVIDIA Jetson Orin NX 16 GB ですが、これは製作も試験もされていない設計です。

## 🏛️ アーキテクチャ

<p align="center">
  <img src="images/architecture.svg" alt="HYDRA-UMC-DEV-SERVER architecture" width="100%">
</p>

### アーキテクチャと設計判断

- **承認は非対称で、パッチに結び付けられます。** 修復サイクルは、候補と承認を Ed25519 の公開鍵だけで検証します（共有 HMAC 秘密は検証側にも置く必要があり、検証できる者は偽造もできるため。`allow_symmetric_keys` で任意の互換モードとして残せます）。承認は承認するパッチ（`approved_patch_ref`）と有効期限（`expires_at`、UTC）を持ち、どちらも署名されます。別のパッチへの承認、これらのない承認、期限切れの承認はサイクルが拒否します。
- **サンドボックスを実際のカーネルで実行しました。** `systemd-run` サンドボックスを systemd のある Linux ホストで実行しました(tests/test_sandbox_real_host.py)。タスクは自分のワークスペースにだけ書き込め、サービスユーザーのホームは読めず、ネットワークもなく、`MemoryMax` の 5 倍を使うとカーネルに終了させられます。実行によって、コマンドラインのテストでは見えない 2 つの不具合が見つかりました。`/tmp` や `/var/tmp` の下のワークスペースは `BindPaths` で取り込むまでユニットが失敗し(状態 226)、`/home`・`/root`・`/run/user` の下のワークスペースにはそもそも到達できないため、何かを実行する前に理由付きで拒否されるようになりました。使えるサンドボックスのないホストではテストは理由を示してスキップされます。bubblewrap も実在のホストで実行しました(タスクは自分のワークスペースにしか書き込めず、ホームを読めず、ネットワークもありません)。任意パッケージ `cryptography` がインストールされていれば、公開鍵の導出と署名は純粋な RFC 8032 のコードの代わりにそれ(定数時間)を通ります。どちらかは `signing_backend()` が示します。
- **鍵はエイリアスで信頼し、公開鍵だけを扱います。** 候補、承認、バックアップマニフェストを検証するホストは信頼ストア(`trust_store.py`、`trust add|list|revoke`)を持ちます。エイリアス付きの公開鍵、失効したエイリアスの一覧、拒否される秘密鍵、そして誰が署名したかを答えに含めます。未知または失効した署名者は決して通らず、秘密鍵は承認者の手元から出ません。
- **デフォルトでデプロイ権限を持つタスクは一つもない。** これはDS01の
  文字通りの受け入れ基準であり、`TaskPolicy` データクラス自身の
  デフォルト値によって強制されている - 単なる文章上の主張ではない -
  そして文書がこの権限をこっそり紛れ込ませようとし得るあらゆる方法
  （欠落したフィールド、誤記、非ブール値）それぞれに専用のテストがある。
- **収集器は実際で正直な失敗を報告する - 決して推測しない。**
  `scan_project_manifests()` が、存在するが壊れているマニフェストに対して
  静かに破棄するのではなく `ManifestScanIssue` を返すのは、この
  エコシステムですでに確立されたパターンである（HYDRA-UMC-OPS-AGENT自身の
  `inventory.py` を参照）- ここでは再発明ではなく再利用されている。
- **状態の所有権とプロジェクト間の関係を再決定するのはこのリポジトリの
  役目ではない。** [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) と
  [docs/OPS_INTEGRATION.md](docs/OPS_INTEGRATION.md) は、この
  リポジトリ自身の状態所有権表と、17のプロジェクト間関係を
  必須/任意/開発専用に分類したものを記載している。
- **この提供物ではstdlibのみを使用する。** `config validate` と
  `inventory scan` はサードパーティ依存を一切必要としない - 将来の提供物は、
  その提供物自身のコードが本当に必要とした時にのみ依存を追加する
  （DS05向けの永続キュードライバ、DS06向けのAIプロバイダーSDK）、
  決して先回りして追加することはない。
- **ここでは何もデプロイしない。** ランナーはタスクごとの作業領域で許可された1つのコマンドだけを実行する(ホストにあればサンドボックス内で)。
  キューはローカルの SQLite ファイルで、ネットワーク呼び出しは固定リビジョンの任意の git 取得とループバック上のローカル API だけ。
  どのタスクにもデプロイの権限はなく、対象の Raspberry Pi 5/CM5 ではまだ何も実行されていない。

## 🖼️ スクリーンショット

テストベンチで架空のサンプルデータを使って撮影したもので、実際の設備は接続されていません。

<p align="center">
  <img src="images/screenshots/inventory.png" alt="設定と一覧" width="100%">
</p>

<p align="center"><em>`config validate` はタスクポリシーを確認し、`inventory scan` はフォルダ内のプロジェクトを一覧表示します。</em></p>

## 🚀 クイックスタート

Python 3.11 以上が必要です。

```bash
./build.sh                            # Linux, macOS (build.bat on Windows)
./run.sh                              # demo: inventory scan, then config validate
./run.sh config validate configs/task-policy.example.json --kind task-policy
python -m hydra_umc_dev_server.bench  # the local bench: planner, safety zones, twin and dispatcher against each other with simulated services (--real starts the real ones that are built)
```

## 🧪 テスト

`python -m pytest -q tests` で自動テスト 989 件を実行します。 サンドボックスのテストは、使えるサンドボックスがないホストでは理由を示してスキップされます。ハードウェアが必要なテストはありません。

CI は `HYDRA_UMC_CI=1 python tools/ci_validate.py` を実行し、マニフェスト、文書、8 つの README、図を検査します。

## 🏗️ ビルドとリリース

```bash
chmod +x build.sh   # 一度だけ
./build.sh          # .venvを作成し、pip install -e ".[dev]"、チェック + テストを実行
./run.sh                                  # 実際のデモ: このGitHubワークスペースに対して
                                           # inventory scanを実行し、次にconfig validate
./run.sh inventory scan --root DIR
./run.sh config validate configs/task-policy.example.json --kind task-policy
```

Windowsでは: `build.bat`、次に `run.bat`（引数なしの場合は同じデモ）/
`run.bat inventory scan ...` / `run.bat config validate ...`。
`build-test.sh`/`.bat` は、プロジェクト自身のCIワークフローが行うのと同じ、
変更を伴わないPython構文チェックを実行し、プロジェクトのバージョンや
CHANGELOGには一切触れない - これ自体はテストスイートを実行**しない**。
完全なローカルテストスイートには `./build.sh`/`build.bat`
（または直接 `python -m unittest discover -s tests`）を実行すること。

**トラブルシューティング**

- `config validate` が終了コード `1` で `INVALID: ...` を返す:
  メッセージを読むこと - 最初のものだけでなく、失敗したすべての
  フィールドが列挙されている。期待される正確な形状については
  [docs/CONFIG_SCHEMA.md](docs/CONFIG_SCHEMA.md) を参照。
- `inventory scan` が、問題ないと思っていたディレクトリで問題を報告する:
  そのディレクトリには存在するが読み取り不能、形式不正、または必須
  フィールドが欠落した `hydra-umc.project.json` がある - マニフェストが
  全く存在しないディレクトリが問題として報告されることは決してない。

## 📂 リポジトリの構成

<p align="center">
  <img src="images/repository-structure.svg" alt="Repository structure of HYDRA-UMC-DEV-SERVER" width="100%">
</p>

<details>
<summary>ツリーのテキスト版</summary>

```text
HYDRA-UMC-DEV-SERVER/
├── src/hydra_umc_dev_server/   ソースコード
│   ├── __init__.py             パッケージバージョン
│   ├── config.py               HostProfile/ToolchainPolicy/TaskPolicyのスキーマと検証（DS01）
│   ├── inventory.py            hydra-umc.project.jsonの実際の読み取り専用発見（DS01）
│   ├── remote_station.py       RemoteStationProfile: アイデンティティ + リモートアクセス + ツール（DS02）
│   ├── preflight.py            注入可能なインスペクタ経由のホストの読み取り専用チェック（DS02）
│   ├── provision.py            ドライランのプロビジョニング計画 + unitテキスト、決して実行しない（DS02）
│   ├── migration.py            保守的な移行のインベントリ + 分離した宛先への計画、何もコピーしない（DS03）
│   ├── workspace.py            タスクごとに隔離されたワークスペース; ../、絶対パス、ワークスペース外へのsymlinkを拒否(DS04)
│   ├── recipe.py               TaskRecipe: 固定されたrevision + 許可リストのコマンド(DS04)
│   ├── runner.py               境界付きランナー: サニタイズされた環境、タイムアウト、プロセスグループ全体をkill(DS04)
│   ├── durable_queue.py        SQLite永続キュー + リース + append-only実行ジャーナル、再起動を生き延びる(DS05)
│   ├── ai_provider.py          交換可能なAIプロバイダーseam + セキュリティ契約; 決定論的フェイクのみ(DS06)
│   ├── incident_transport.py   HMAC署名されたインシデントメッセージ + verify + 完全な往復セッション(DS07)
│   ├── repair_cycle.py         ゲート付きの repro->...->verify サイクルとロールバック + 候補ゲート(DS08)
│   ├── operations.py           検証済みの状態バックアップ/リストア + 運用ヘルスチェック(DS09)
│   ├── delivery.py             配布マニフェスト(ファイルごとのsha256) + 正直な成熟度評価、決して過大評価しない(DS10)
│   ├── cli.py                  config / inventory / station / migrate / task / queue / provider / incident / repair / ops / deliver サブコマンドのエントリポイント
│   ├── api.py                  小さな認証付き HTTP API (ループバックのみ。ヘルス以外のルートはトークンが必要)
│   ├── identifiers.py          名前 (アカウント、パス、タスクやワーカーの ID) の形を定める唯一の場所
│   ├── plugins.py              プラグインのライフサイクル: 検出、検証、有効化、実行、無効化
│   ├── sandbox.py              タスク実行部の OS レベルの分離
│   ├── signing.py              修復候補、承認、バックアップマニフェストの Ed25519 署名
│   ├── taskflow.py             タスク実行の周辺: 固定リビジョンでのリポジトリ準備、同時実行の上限、作業領域の寿命
│   ├── trust_store.py          信頼ストア: エイリアス別の公開鍵、失効、署名者
│   └── worker.py               タスクをリースから結果まで運ぶワーカーのループ
├── bench/                      コンテナベンチ
├── configs/                    設定ドキュメントの例
├── tests/                      各モジュールと設定例のテスト
├── docs/                       プロジェクトの文書
├── examples/plugins/           サンプルプラグイン：レポート 1 つとジェネレーター 1 つ
├── examples/                   plugins/: サンプルプラグイン (host-report、readme-generator)
├── images/                     README のバナーとスクリーンショット
├── tools/                      プロジェクトのツールと CI の検査
├── .github/                    CI ワークフローと Issue テンプレート
├── build.sh / build.bat        venv + 編集可能インストール + チェック + テスト
├── run.sh / run.bat            引数なしの場合は実際のinventory scan + config validateデモ、それ以外は実際のCLIコマンドを転送
├── bump_version.py             明示的なバージョン更新
├── bump_manifest_version.py    hydra-umc.project.jsonのバージョンをネイティブのものと同期（--sync）
├── CHANGELOG.md                各バージョンの変更点
├── build-test.sh               変更を伴わないビルド確認
├── hydra-umc.project.json      マニフェスト：バージョン、成熟度、ファミリー
├── pyproject.toml              パッケージのメタデータ
└── test.sh                     テストを実行
```

</details>

## 🗺️ ロードマップと既知の制限

**現時点の既知の制限**

このバージョンはDS01からDS10までを提供する。10回の提供計画は完了した。提供順に、各提供物は:

- **DS02 - 再現可能なリモートステーション。** ✅ 提供済み: 検証済みの
  リモートステーションプロファイル、読み取り専用のホスト事前チェック、
  ドライランのプロビジョニング計画（`station` サブコマンド）。ホストは
  変更されず、ステップも実行されない。
- **DS03 - 保守的な移行。** ✅ 提供済み: ソースのチェックアウト内の各ファイルをハッシュ化して分類し、各クラス(クリーン / 変更 / 未追跡 / プライベート)をそれぞれ独立した宛先に計画し、未プッシュのコミット用のバンドルを添える(`migrate` サブコマンド)。何もコピーせず、ソースには決して触れない。承認された計画の実行は後続の提供物である。
- **DS04 - ワークスペースと境界付きランナー。** ✅ 提供済み: タスクごとに隔離されたワークスペース(2つのタスクが決して衝突しない。`..`、絶対パス、ワークスペース外へのsymlinkは拒否)、許可リストのコマンドのみ、サニタイズされた環境、そしてプロセスグループ全体をkillするタイムアウト(`task` サブコマンド)。サブプロセスを実行するが、何もデプロイしない。
- **DS05 - 永続キューと追跡可能な結果。** ✅ 提供済み: リース付きのSQLite
  キューとappend-onlyの実行ジャーナルが再起動を生き延びる。重複エンキュー
  は決して2つ目のジョブにならず、中断は決して偽の成功にならず、変わった
  ベースは昇格をブロックする(`queue` サブコマンド)。
- **DS06 - 交換可能なAIプロバイダー。** ✅ 提供済み(フェイクの半分): セキュリティ契約の背後にある決定論的な偽プロバイダー - タイムアウト / 不正 / クォータは境界のある結果になり、予算がステップを止め、提案は権限を何も付与せずデプロイも何もしない不活性なデータ(`provider suggest`)。実物のプロバイダーはユーザーの判断。
- **DS07 - HYDRA-UMC-OPS-AGENTと連携したインシデント対応。** ✅ 提供済み: リプレイ / なりすまし / 過負荷 / バージョンのチェックを備えたHMAC認証のインシデントトランスポートと、送信 → 診断 → デプロイ後検証 の完全な往復。ネットワーク断後に整合を取る(`incident verify`)。
- **DS08 - 完全に制御された最初の修復サイクル。** ✅ 提供済み: ゲート付きの状態機械 repro->インシデント->パッチ->回帰->build-test->承認->隔離インストール->検証。改ざんされた、あるいは誤った宛先の候補をブロックし、インストール後チェックが失敗するとロールバックする(`repair check-candidate`)。
- **DS09 - 安定した運用/復旧。** ✅ 提供済み: キューとディスクに対する運用ヘルスチェックと、別インスタンスのバックアップや破損したバックアップを拒否する検証済みの状態バックアップ/リストア(`ops` サブコマンド)。
- **DS10 - 配布パッケージと正直な成熟度評価。** ✅ 提供済み: `deliver
  manifest` は提供された各ファイルのsha256を記録し、実際のCLI表面・
  バージョン・テスト数を読み戻す。`deliver evaluate` は10回の提供物の
  それぞれを実際の証拠に照らして報告し(DS06は `partial` - フェイクのみ
  提供)、7つの制約を明確に列挙し、コード内で `functional` に固定された
  `overall_maturity` を報告する。

**成熟度。** 計画は完了したが、成熟度は `functional`: ソフトウェアは構築済みでテストによりカバーされているが、実機や実サービスでの検証は別の、後続のステップである。
このリポジトリにあるのは、契約と制約を実装した動作するテスト済みのコードである。ここには
ホストをプロビジョニングするもの、デプロイを実行するもの、各部品を
ワーカーループにつなぐもの、実ハードウェアに触れたものは何もない。
`deliver evaluate` はまさにそう述べており、その `known_limitations`
リストが正直なToDoである。各提供物が明示的に含むもの・除外するものに
ついては [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) を参照。

## 🌍 言語

この README とリポジトリの文書は、英語・スペイン語・ドイツ語・フランス語・イタリア語・日本語・中国語・ポルトガル語（ポルトガル）の 8 言語で提供されています。8 つのファイルは同時に書かれ、同じ節と同じリンクを持つことを CI が確認します。 このリポジトリには独自の画面もメッセージカタログもないため、翻訳すべきインターフェース文字列はありません。

## 🔗 関連プロジェクト

このプロジェクトは同じ作者（JuanenRac / Electro Hobby 3D）によるHYDRA-UMCロボティクスエコシステムの一部である。ある依頼が実際にはこのリポジトリではなく、これらのいずれかに関するものである可能性があるため、知っておく価値がある。

**直接関連**
- **[HYDRA-UMC-OPS-AGENT](https://github.com/JuanenRac/HYDRA-UMC-OPS-AGENT)** — 保守インシデントのライフサイクル（証拠、診断、人間による承認済み変更、カナリアデプロイ、検証）を所有する；DEV-SERVERはそれを置き換えるのではなく連携し、自身のタスクを承認することは決してない。
- **[HYDRA-UMC-SDK](https://github.com/JuanenRac/HYDRA-UMC-SDK)** — その契約が存在するようになれば、DEV-SERVERとエコシステムの他の部分との間のあらゆるタスク/結果のやり取りが検証されることになる共有JSON Schema契約。
- **[HYDRA-UMC-UPDATER](https://github.com/JuanenRac/HYDRA-UMC-UPDATER)** — DEV-SERVERが構築しOPS-AGENTが承認した候補の実際の消費者；ノードへの配信は常にUPDATER自身の検証優先のアトミックな経路を通り、ランナーからの直接コピーは決してない。
- **[HYDRA-UMC-OS-REBUILDER](https://github.com/JuanenRac/HYDRA-UMC-OS-REBUILDER)** — もう一つの「Ecosystem Operations」の兄弟プロジェクト: 開発作業をホストするのではなく、新しいCM5イメージを構築する。

**エコシステムの他の一部**

*コアハードウェアとプラットフォーム*
- **[HYDRA-UMC](https://github.com/JuanenRac/HYDRA-UMC)** — ロボットアームのマザーボードの設計——NVIDIA Jetson Orin NX ホスト + デュアルコア STM32H757(CM5 はパイロット試験台として残る)、CAN-OTA/SPI-OTA 経由で最大 8 本のツールアームを統括することを目指す(ファームウェアは初期段階で、実装済みの基板はまだない)。
- **[HYDRA-UMC-OS](https://github.com/JuanenRac/HYDRA-UMC-OS)** — CM5向けの再現可能なRaspberry Pi OS製品層: 読み取り専用エージェント、検証済み設定/プロファイル、WiFi初回接続プロビジョニング。

*コアバックエンドとクライアント*
- **[HYDRA-UMC-SERVER](https://github.com/JuanenRac/HYDRA-UMC-SERVER)** — すべての制御クライアントが実際に通信する実物のヘッドレスバックエンド（REST/WebSocket）。
- **[HYDRA-UMC-STUDIO](https://github.com/JuanenRac/HYDRA-UMC-STUDIO)** — リアルタイムのマルチロボット3D可視化を備えたウェブ制御ダッシュボード。
- **[HYDRA-UMC-SUITE](https://github.com/JuanenRac/HYDRA-UMC-SUITE)** — 複数サーバーを同時に扱うデスクトップ（PySide6）群制御センター。
- **[HYDRA-UMC-ANDROID-CONTROL](https://github.com/JuanenRac/HYDRA-UMC-ANDROID-CONTROL)** — 生体認証ログインとペア設定されたWear OSコンパニオンを備えたネイティブAndroid制御アプリ。
- **[HYDRA-UMC-IOS-CONTROL](https://github.com/JuanenRac/HYDRA-UMC-IOS-CONTROL)** — リアルタイムWebSocket同期を備えたiOS/iPadOS制御アプリ（SwiftUI）。
- **[HYDRA-UMC-DSI](https://github.com/JuanenRac/HYDRA-UMC-DSI)** — CM5自体に組み込まれた、オンボード7インチDSIタッチスクリーン向けのネイティブタッチUI。
- **[HYDRA-UMC-EDITOR-URDF](https://github.com/JuanenRac/HYDRA-UMC-EDITOR-URDF)** — 完成したモデルをSTUDIO自身のカタログにプッシュするデスクトップグラフィカルURDF作成/編集ツール。
- **[HYDRA-UMC-EDITOR-STL](https://github.com/JuanenRac/HYDRA-UMC-EDITOR-STL)** — HYDRA-UMC-EDITOR-URDF も編集する同じモデルカタログ内で、実在するパーツを変換/置換/削除/追加するデスクトップ STL モデルエディタ。
- **[HYDRA-UMC-BRIDGE-AMR](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-AMR)** — VDA 5050 MQTT パブリッシャーによる AGV/AMR フリートの調整境界(エミュレートしたフリートに対してのみテスト済み)。
- **[HYDRA-UMC-BRIDGE-CNC](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-CNC)** — GRBL ステータス/制御バイトへのアクセスを持つ、CNC セルの高レベルコーディネーター(エミュレーターに対してのみテスト済み)。
- **[HYDRA-UMC-BRIDGE-DROIDS](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-DROIDS)** — Boston Dynamics Spot コマンド送信機能を持つ、脚型/ヒューマノイドドロイドの調整境界(エミュレーターに対してのみテスト済み)。
- **[HYDRA-UMC-BRIDGE-LASER](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-LASER)** — キー/筐体/インターロックの GPIO 信号 3 系統を読み取るレーザーセルのコーディネーター(模擬チップに対してのみテスト済み。レーザーの武装や発射はできない)。
- **[HYDRA-UMC-BRIDGE-OPENPNP](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-OPENPNP)** — OpenPnPピックアンドプレース向けの安全な高レベル基板フローコーディネーター。
- **[HYDRA-UMC-BRIDGE-PRINTER3D](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-PRINTER3D)** — 実際に制御されたジョブコマンドを備えた、Moonraker/Klipper 3Dプリンター向けの安全な協調境界。
- **[HYDRA-UMC-BRIDGE-ROS2](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-ROS2)** — 遅延インポートの rclpy ROS 2 トランスポートを持つコーディネーター(ROS 2 環境ではまだ実行していない)。
- **[HYDRA-UMC-BRIDGE-UAV](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-UAV)** — MAVLink コマンド送信機能を持つ、カメラ搭載 UAV の調整境界(エミュレーターに対してのみテスト済み)。

*URTCツールプラットフォーム*
- **[URTC](https://github.com/JuanenRac/URTC)** — 物理的なUniversal Robot Tool Controller基板のファームウェア、CANバス経由で25以上のツールプロファイル。
- **[URTC-FLASHER](https://github.com/JuanenRac/URTC-FLASHER)** — URTC基板向けのデスクトップGUI書き込みツール、CAN-OTAに加えてフルチップSWD/JTAG。
- **[URTC-TESTER](https://github.com/JuanenRac/URTC-TESTER)** — URTC基板向けのデスクトップライブCANバス診断ツール、ツールプロファイルごとに1パネル。
- **[URTC-WEB-STUDIO](https://github.com/JuanenRac/URTC-WEB-STUDIO)** — Web Serial API経由のブラウザベースのURTC-TESTER代替、ローカルインストール不要。
- **[URTC-GATEWAY](https://github.com/JuanenRac/URTC-GATEWAY)** — URTC の CAN バスの前に置くゲートウェイ：許可する識別子のリスト、レート制限、セッション鍵。コンピューター上でテスト済みで、実際のバスではまだ試していません。

*ビジョンAIノード（Hailo-8）*
- **[HYDRA-UMC-VISION-NODE](https://github.com/JuanenRac/HYDRA-UMC-VISION-NODE)** — Hailo-8ビジョンパイプラインの統合ハブ、ステージごとの実際のハードウェア準備状況チェックを備える。
- **[HYDRA-UMC-DETECTION-HEF](https://github.com/JuanenRac/HYDRA-UMC-DETECTION-HEF)** — Hailoアーキテクチャ/チェックサムによる安全ロード検証を備えた実際のコンパイル済みモデルレジストリ。
- **[HYDRA-UMC-VISION-STREAMER](https://github.com/JuanenRac/HYDRA-UMC-VISION-STREAMER)** — 実際のHailoRT統合境界を備えた、実際のGStreamerパイプライン＋MediaMTX設定ジェネレーター。
- **[HYDRA-UMC-VISUAL-SERVOING-API](https://github.com/JuanenRac/HYDRA-UMC-VISUAL-SERVOING-API)** — ゾーン状態を条件に承認する Position-Based Visual Servoing 補正則。カメラによる姿勢推定はまだない。
- **[HYDRA-UMC-SAFETY-ZONES](https://github.com/JuanenRac/HYDRA-UMC-SAFETY-ZONES)** — ファイルから物体位置を受け取る、ゾーン侵入・キャリブレーション鮮度・E-STOP 要求の v0 ロジック。検出器は接続されておらず、物理 E-STOP もまだ配線されていない。

*認知AIノード（Hailo-10）*
- **[HYDRA-UMC-COGNITIVE-NODE](https://github.com/JuanenRac/HYDRA-UMC-COGNITIVE-NODE)** — Hailo-10認知パイプライン（LLM/VLA/音声オーケストレーション）の統合ハブ。
- **[HYDRA-UMC-VLA-ENGINE](https://github.com/JuanenRac/HYDRA-UMC-VLA-ENGINE)** — Vision-Language-Actionモデル向けの実際のアクショントークンのエンコード/デコードと軌道生成。
- **[HYDRA-UMC-VOICE-UI](https://github.com/JuanenRac/HYDRA-UMC-VOICE-UI)** — 境界付きで確認が必要なWatchリレーを備えた、実際の音声フロントエンド（VAD＋意図解析器）。
- **[HYDRA-UMC-SEMANTIC-PLANNER](https://github.com/JuanenRac/HYDRA-UMC-SEMANTIC-PLANNER)** — MCUエラーコードに対する、実際のルールベースのタスク分解と意味的エラー回復。
- **[HYDRA-UMC-DOCS-QA](https://github.com/JuanenRac/HYDRA-UMC-DOCS-QA)** — このエコシステム自身のMarkdownドキュメントに対する、stdlibのみによる実際のTF-IDF文書検索。
- **[HYDRA-UMC-LOCAL-TECHNICIAN](https://github.com/JuanenRac/HYDRA-UMC-LOCAL-TECHNICIAN)** — エコシステム自身のための、ローカルでポリシーゲート付きのAIメンテナンス技術者 — 観察、診断し、修正を提案する;最上位の2つのリスクレベルは意図的にまだ実装されていない。

*オーケストレーションと群制御*
- **[HYDRA-UMC-ORCHESTRATOR](https://github.com/JuanenRac/HYDRA-UMC-ORCHESTRATOR)** — 実際のgRPC/Protobufヘルスレポート契約とミッションステートマシンを備えた統合ハブ。
- **[HYDRA-UMC-JOB-DISPATCHER](https://github.com/JuanenRac/HYDRA-UMC-JOB-DISPATCHER)** — 実際のHTTP API上での、重複排除機能を備えた実際の優先度ベースのジョブキュー。
- **[HYDRA-UMC-NODE-HEALING](https://github.com/JuanenRac/HYDRA-UMC-NODE-HEALING)** — 独自の再試行/バックオフと識別不一致検出を備えた、実際のgRPCベースの車両群健全性ウォッチドッグ。
- **[HYDRA-UMC-PATH-PLANNER-3D](https://github.com/JuanenRac/HYDRA-UMC-PATH-PLANNER-3D)** — 実際の障害物/作業空間衝突検証を備えた、実際のRRTベースの3D経路プランナー。
- **[HYDRA-UMC-SWARM-SYNC](https://github.com/JuanenRac/HYDRA-UMC-SWARM-SYNC)** — マルチセル収束のためにプロパティテストされた、実際のCRDT LWW-Element-Map状態同期。

*デジタルツインとシミュレーション*
- **[HYDRA-UMC-TWIN](https://github.com/JuanenRac/HYDRA-UMC-TWIN)** — 実際のバージョン互換性同期契約を備えた、デジタルツインエンジンの統合ハブ。
- **[HYDRA-UMC-HIL-BRIDGE](https://github.com/JuanenRac/HYDRA-UMC-HIL-BRIDGE)** — シミュレーションと実機の間にソフトウェアの衝突インターロックを備えたハードウェア・イン・ザ・ループのルーター(実機なしでテスト済み)。
- **[HYDRA-UMC-PHYSICS-REPLICA](https://github.com/JuanenRac/HYDRA-UMC-PHYSICS-REPLICA)** — 実際のURDFサブセットに基づく実際の順運動学と関節限界検証。
- **[HYDRA-UMC-SYNTHETIC-DATA-GEN](https://github.com/JuanenRac/HYDRA-UMC-SYNTHETIC-DATA-GEN)** — YOLO/COCOアノテーションエクスポートを備えた、実際の手続き型2Dシーンジェネレーター。

*データと分析*
- **[HYDRA-UMC-DATALAKE](https://github.com/JuanenRac/HYDRA-UMC-DATALAKE)** — 実際の取り込み/クエリHTTP APIを備えた、sqlite3ベースの実際の時系列ストア。
- **[HYDRA-UMC-ANOMALY-DETECTOR](https://github.com/JuanenRac/HYDRA-UMC-ANOMALY-DETECTOR)** — ドリフト監視を備えた、実際のFFT＋統計ベースライン異常検知器。
- **[HYDRA-UMC-PRODUCTION-REPORTS](https://github.com/JuanenRac/HYDRA-UMC-PRODUCTION-REPORTS)** — DATALAKEの履歴に基づく実際のOEE/稼働率計算、再現可能なCSVエクスポートを備える。
- **[HYDRA-UMC-TELEMETRY-COLLECTOR](https://github.com/JuanenRac/HYDRA-UMC-TELEMETRY-COLLECTOR)** — シーケンス重複排除を備えた、DATALAKEへの実際のCAN/WebSocket取り込みパイプライン。

*産業ゲートウェイ*
- **[HYDRA-UMC-GATEWAY-INDUSTRIAL](https://github.com/JuanenRac/HYDRA-UMC-GATEWAY-INDUSTRIAL)** — 実際のコマンドホワイトリスト/バックプレッシャー層を備えた、産業用プロトコルへ中継する統合ハブ。
- **[HYDRA-UMC-OPCUA-SERVER](https://github.com/JuanenRac/HYDRA-UMC-OPCUA-SERVER)** — 実際のバイナリプロトコルクライアントセッションで検証された、実際のOPC-UAアドレス空間。
- **[HYDRA-UMC-MQTT-BROKER](https://github.com/JuanenRac/HYDRA-UMC-MQTT-BROKER)** — クライアントごとの任意認証とトピックACLを備えた実際のMQTTブローカー。
- **[HYDRA-UMC-MTCONNECT-ADAPTER](https://github.com/JuanenRac/HYDRA-UMC-MTCONNECT-ADAPTER)** — 縮退モード出力を備えた、実際のMTConnect `/probe` および `/current` XMLエンドポイント。

*補完ツール*
- **[HYDRA-UMC-DASHBOARD-AI](https://github.com/JuanenRac/HYDRA-UMC-DASHBOARD-AI)** — 正直な統計フォールバックを備えた、DATALAKE/ANOMALY-DETECTOR上のスマートサマリーと異常ハイライトパネル。
- **[HYDRA-UMC-TOOL-CLI](https://github.com/JuanenRac/HYDRA-UMC-TOOL-CLI)** — 実際で安定した終了コード契約を持つ車両群CLI、HYDRA-UMC-SERVER自身のAPIの本物のライブクライアント。
- **[HYDRA-UMC-WATCH](https://github.com/JuanenRac/HYDRA-UMC-WATCH)** — 触覚アラートのパターンとペアリング済みスマートフォンへの音声リレーを備えた WearOS コンパニオンアプリ(物理的なウォッチではまだ実行していない)。
- **[HYDRA-UMC-CONNECTOR-HUB](https://github.com/JuanenRac/HYDRA-UMC-CONNECTOR-HUB)** — 設計上GETのみの外部アダプター機能カタログ。
- **[URTC-SMART-RACK](https://github.com/JuanenRac/URTC-SMART-RACK)** — 実際のツールID復号とSmart Idle予熱ロジックを備えた、基板搭載ラック向けファームウェア。
- **[URTC-VISION-TOOL](https://github.com/JuanenRac/URTC-VISION-TOOL)** — 熱/RGB検査ツールヘッド向けの、ファームウェアと実際のPythonビジョンコンパニオン。

## 📚 ドキュメント

さらに読むには：

* **[docs/CLI_REFERENCE.md](docs/CLI_REFERENCE.md)** — 各サブコマンド、そのフラグ、終了コード契約。
* **[docs/CONFIG_SCHEMA.md](docs/CONFIG_SCHEMA.md)** — `HostProfile`/`ToolchainPolicy`/`TaskPolicy`の実際のJSON形状。
* **[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)** — 目的、2つの作業モード、初期範囲、ディスク構成。
* **[docs/OPS_INTEGRATION.md](docs/OPS_INTEGRATION.md)** — 完全な17関係マップと状態所有権表。
* [エコシステムのセキュリティ基準](https://github.com/JuanenRac/HYDRA-UMC-DOCS/blob/main/docs/SECURITY_BASELINE.md)
* [エコシステムの脅威モデル](https://github.com/JuanenRac/HYDRA-UMC-DOCS/blob/main/docs/THREAT_MODEL.md)
* [このリポジトリの変更履歴](CHANGELOG.md)
* [このリポジトリのライセンス](LICENSE.md)

## 🤝 コントリビュートとコミュニティ

* プルリクエストの前に `HYDRA_UMC_CI=1 py -3 tools/ci_validate.py`（または `HYDRA_UMC_CI=1 python3 tools/ci_validate.py`）を実行してください。`CI_VALIDATION=PASS` と表示される必要があります。この確認に `build.sh` や `build.bat` は使わないでください。ビルドは検査ではありません。
* 8 つの README は HYDRA-UMC-DOCS の 1 つのソースから書かれます。手で編集しないでください。ソースを変更し、`tools/make_readmes.py` で書き直します。
* 実行していないことを README に書かないでください。事実であれば「シミュレーションのみ」「実機では未確認」と書きます。
* [CONTRIBUTING.md](CONTRIBUTING.md)、[行動規範](CODE_OF_CONDUCT.md)、[SECURITY.md](SECURITY.md)、[SUPPORT.md](SUPPORT.md) を参照してください。

## 👤 作者

**JuanenRac (Electro Hobby 3D)** · electrohobby3d@gmail.com

## 📜 ライセンス

GPL-3.0-or-later - [LICENSE](LICENSE).
