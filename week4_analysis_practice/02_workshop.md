# Week 4 ワークショップ:Episode 4「6月4日」

> すべて架空のデータです。ログは演習用に大幅に簡略化しています。

---

## Episode 4

6月4日(木)11:20、MSSP「ブルーゲート」から緊急連絡が入った。
あなたが6月1日に依頼したIOC遮断が、**何かを捕まえた**。

CSIRTが招集され、封じ込めはIR側が進めている。あなたの任務は
**文脈の供給**だ:いつから、誰が、何のために、どこまでやられたのか。
以下が現時点で集まったアーティファクトである。

> **注意:** ログのタイムゾーンはソースごとに異なる。
> プロキシログは **UTC**、それ以外は **JST(UTC+9)** である。

---

## 資料J:MSSP緊急連絡(6/4 11:20 JST)

```
・6/4 10:52 JST、プロキシで遮断ルール(6/2適用: cdn-syncstore.example)
  に大量のアップロード通信がヒット。送信元は設計課端末 PC-D0214
  (利用者: 矢野/開発本部 設計課)
・同端末は6/2以降、同ドメインへ定期的な少量通信も行っていた
  (遮断適用前のログに記録あり)
・端末はEDRでネットワーク隔離済み。詳細調査中
```

## 資料K:プロキシログ抜粋(PC-D0214 関連、時刻はUTC)

```
5/27 00:48  GET  hxxps://harukaze-seikii[.]example/owa/login   200  1.2KB
5/27 00:49  POST hxxps://harukaze-seikii[.]example/owa/auth    302  0.4KB
6/01 18:57  POST hxxps://cdn-syncstore[.]example/api/v2/sync   200  0.7KB
6/01 19:02  POST hxxps://cdn-syncstore[.]example/api/v2/sync   200  0.7KB
  (以後、約5分間隔で同様のPOSTが継続)
6/04 01:43  POST hxxps://cdn-syncstore[.]example/api/v2/upload 200  98MB
6/04 01:47  POST hxxps://cdn-syncstore[.]example/api/v2/upload 200  98MB
6/04 01:52  POST hxxps://cdn-syncstore[.]example/api/v2/upload BLOCK -
  (以後、BLOCKが12回繰り返され停止)
```

## 資料L:VPN認証ログ抜粋(アカウント: yano、時刻はJST)

```
通常パターン(参考): 矢野氏の在宅勤務ログインは平日 08:30-09:00、
国内ISPのIPからのみ。海外からのログイン実績なし。

5/29 03:14  LOGIN SUCCESS  src=198.51.100[.]77(海外IP)
5/29 05:02  LOGOUT
5/30 02:41  LOGIN SUCCESS  src=198.51.100[.]77
5/30 04:55  LOGOUT
6/02 03:08  LOGIN SUCCESS  src=198.51.100[.]77
6/02 06:30  LOGOUT
```

## 資料M:EDRテレメトリ抜粋(PC-D0214、時刻はJST)

```
5/29 03:31  cmd.exe  net group "Domain Admins" /domain     (session: VPN/yano)
5/29 03:33  cmd.exe  nltest /dclist:harukaze.local
5/29 03:40  cmd.exe  net view \\fs01
5/29 04:12  explorer dir \\fs01\design$\ProjectAOI 参照
6/02 03:55  vupdate.exe 実行(正規署名済みユーティリティ)
            └ vctl64.dll ロード  path=C:\Users\yano\AppData\Local\VCheck\
              SHA-1: a1b2c3d4e5f60718293a4b5c6d7e8f9012345678
6/02 03:57  vupdate.exe → 外部HTTPS通信開始(以後常駐)
6/04 09:58  rar.exe a -v100m -hp******** C:\ProgramData\.cache\out.rar
            \\fs01\design$\ProjectAOI\(対象 約2.1GB)
6/04 10:40  rar.exe 終了(出力: out.part01.rar 〜 out.part22.rar)
```

## 資料N:メールゲートウェイ検索結果(事後調査、時刻はJST)

```
5/26 10:02  件名「【重要】品質監査資料のご確認(ISO 9001)」
送信元: quality-audit@harukaze-seikii[.]example(自社類似ドメイン)
本文リンク: hxxps://harukaze-seikii[.]example/owa/login
受信者: 12名(経理部5名、開発本部7名 — 矢野氏を含む)
クリック記録: 不明(ゲートウェイに記録なし)
```

---

## 演習課題

### 課題1:タイムライン再構築(60分)

資料J〜Nのイベントを**JSTに正規化**し、1行1イベントの時系列表を作成せよ
(`時刻(JST) | ソース | 主体 | 行為 | 備考`)。
そのうえで、タイムライン上の**観測の空白(分からない区間・事項)**を
3つ以上、明示的に列挙せよ。

### 課題2:評価 — 何がどこまでやられたか(45分)

次の問いに根拠付きで答えよ。

1. 初期侵入はいつ・どのように行われたと評価されるか。
   プロキシログの `5/27 00:48 UTC` は、JSTでは何月何日の何時か。
   それは資料Nとどう整合するか
2. 滞留時間(初期侵入→検知)はおよそ何日か。何を起点とするかで
   評価がどう変わるか
3. データは持ち出されたのか。「持ち出された量の上限・下限」を
   ログから見積もれ(ヒント:成功した `upload` は何回・何MBか。
   RARの出力は何パートあったか)
4. 6/1のあなたのIOC遮断依頼は、結果として何を防いだか

### 課題3:ATT&CKマッピング(30分)

資料K〜Nから読み取れる攻撃者の行動をATT&CKにマッピングせよ
(Week 2 と同じ表形式・根拠引用付き)。Week 2 でISACレポートから
作ったマッピングと比較し、**一致点と相違点**を述べよ。

### 課題4:Diamond Model更新と新規IOC(20分)

今回のインシデントで新たに得られた情報を Diamond Model の4頂点に
追記せよ。また、Week 3 のIOCリストに**追加すべき新規IOC**を
種別・鮮度付きで列挙せよ。

### 課題5:ハンティング仮説(30分)

講義のテンプレートに沿って、IR/MSSPに提案するハンティング仮説を
**3つ**作成せよ。それぞれ「参照するデータソース」と「何が見つかったら
黒か」を明記すること。
(ヒント:メールは12名に届いている。端末はPC-D0214だけか?)

### 課題6:状況メモ(15分)

CSIRT会議(本日17:00)向けに、CTI担当としての**5行以内の状況評価**を
書け。「分かっていること」「分かっていないこと」「攻撃者は次に何を
しうるか」を含めること。断定できないことを断定しないこと。

---

→ [03_solutions.md](03_solutions.md)
