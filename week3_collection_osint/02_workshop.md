# Week 3 ワークショップ:Episode 3「iがひとつ多い」

> 登場するドメイン・IP・人物はすべて架空です。IPは RFC 5737 の文書用
> アドレスです。**実際のWHOISやDNSを引く必要はありません** — 必要な
> 調査結果はすべて疑似データとして資料に含まれています。

---

## Episode 3

6月1日(月)。Week 2 の初動から2週間、あなたはSIR-3に基づき、無料の
ドメイン監視サービスに自社名の類似パターンを登録していた。朝、その
サービスから1通のアラートが届く。

---

## 資料C:ドメイン監視アラート

```
[DomainWatch Alert] 6/1 08:12
監視パターン "harukaze" に一致する新規観測ドメイン:

  harukaze-seikii.example   (登録日: 5/12)
  ステータス: アクティブ / HTTPSあり
```

正規ドメインは `harukaze-seiki.example`。**iがひとつ多い。**
あなたはOPSEC原則に従い、サイトへ直接アクセスせず、受動的ソースから
調査を始めた。以下が収集結果である。

## 資料D:WHOIS(harukaze-seikii[.]example)

```
Domain:      harukaze-seikii.example
Created:     5/12
Registrar:   CheapNames LLC(海外の低価格レジストラ)
Registrant:  Name:  (privacy protected)
             Email: flux.harbor@freemail.example
NS:          ns1.bulletfast-dns.example / ns2.bulletfast-dns.example
```

## 資料E:逆引きWHOIS(flux.harbor@freemail.example で登録されたドメイン)

```
1. jmt-isac-portal.example    Created: 4/2   Registrar: CheapNames LLC
2. cdn-syncstore.example      Created: 4/5   Registrar: CheapNames LLC
3. harukaze-seikii.example    Created: 5/12  Registrar: CheapNames LLC
4. robo-expo-update.example   Created: 5/30  Registrar: CheapNames LLC
```

## 資料F:パッシブDNS

```
jmt-isac-portal.example
  A 203.0.113.47        初観測: 4/2   最終観測: 5/20
  (5/21以降 名前解決せず)

cdn-syncstore.example
  A 203.0.113.47        初観測: 4/5   最終観測: 5/22
  A 198.51.100.213      初観測: 5/23  最終観測: 現在も継続

harukaze-seikii.example
  A 192.0.2.80          初観測: 5/12  最終観測: 5/13
  A 198.51.100.213      初観測: 5/14  最終観測: 現在も継続

robo-expo-update.example
  A 198.51.100.213      初観測: 5/31  最終観測: 現在も継続

--- 参考:IPごとの同居ドメイン数(当該期間) ---
203.0.113.47    : 3ドメイン(上記2件+未分類1件)。海外VPS事業者
198.51.100.213  : 3ドメイン(すべて上記:cdn-syncstore/harukaze-seikii/robo-expo-update)。海外VPS事業者
192.0.2.80      : 約5,200ドメイン。レジストラの「パーキング」用IP
```

## 資料G:証明書透明性ログ(CT log)検索結果

```
発行日: 5/14
発行先: harukaze-seikii.example
SAN(対象名): harukaze-seikii.example,
              www.harukaze-seikii.example,
              vpn.harukaze-seikii.example
発行CA: 無料DV証明書CA
```

## 資料H:海外匿名フォーラムの投稿(機械翻訳)

```
投稿者: anon_threat_hunter_99(登録: 3日前) 6/1
「TAG-77の正体を知っている。某国の民間請負業者○○社で、運営者は
[個人名] という男だ。オフィスは[都市名]の[住所]にある。奴らは
今、日本のロボット企業3社を標的にしていて、次の攻撃は今月中旬だ。
証拠は言えないが、内部の人間から聞いた」
```

## 資料I:検体共有サービスのハッシュ検索結果

```
検索: SHA-1 a1b2c3d4e5f60718293a4b5c6d7e8f9012345678(vctl64.dll)
結果: 検出 23/70 ベンダー
通信先(サンドボックス観測):
  hxxps://cdn-syncstore[.]example/api/v2/sync   (5/18の解析時)
関連検体: 同一の通信先を持つ別ハッシュのDLLが2件
  (初観測: 5/25, 5/29 — いずれも検出率10/70未満)
```

---

## 演習課題

### 課題1:インフラマップの作成(60分)

資料C〜I から、攻撃インフラの関連図を作成せよ(テキストの箇条書き・
表・ASCII図いずれでも可)。**各ノード間のリンクには「関連付けの根拠」と
「関連の強さ(強/中/弱)」を必ず付けること。**
ピボットしてはいけない(無関係なものが混ざる)ノードが1つ含まれている。
それはどれか、理由とともに指摘せよ。

### 課題2:Admiralty評価(30分)

資料C〜I の各情報源を Admiralty Code(A〜F / 1〜6)で評価し、
1行ずつ理由を添えよ。特に資料Hについては、「この情報をどう扱うか
(捨てる/保留する/裏取りする等)」まで記述すること。

### 課題3:分析 — このインフラは何を企んでいるか(45分)

次の問いに、根拠を引用しながら答えよ。

1. Week 2 のISACレポートのIOC(203.0.113[.]47)を今ブロックすることの
   価値は高いか低いか。pDNSの観測結果から評価せよ
2. 資料Gの `vpn.harukaze-seikii.example` というサブドメインは、攻撃者の
   **どんな次の一手**を示唆するか。ハルカゼ精機の環境(Week 1 資料A)と
   結びつけて推論せよ
3. `robo-expo-update.example`(5/30登録)は、ISACレポートのどの記述と
   呼応するか。何に使われると予想されるか
4. 以上を踏まえ、「攻撃の準備はどの段階まで進んでいると評価されるか」を
   Kill Chain の用語で1段落にまとめよ

### 課題4:アクションリスト更新(30分)

MSSP(ブルーゲート)に渡す**鮮度評価付きIOCリスト**を作成せよ。
各IOCに「種別 / 値 / 根拠 / 鮮度(現役・失効・不明)/ 推奨アクション
(遮断・監視・遡及調査)」を付けること。

### 課題5:OPSECレビュー(15分)

あなたが調査内容を共有した直後、兼任メンバーの一人が「本物っぽいか
見ておきました!」と、**業務PC・社内ネットワークから** `harukaze-seikii
[.]example` にブラウザでアクセスしたと報告してきた。
何が問題で、今後どうすべきか。non-blaming(個人を責めない)トーンで、
チーム向けの調査ルール3箇条を書け。

---

→ [03_solutions.md](03_solutions.md)
