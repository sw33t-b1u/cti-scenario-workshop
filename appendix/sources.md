# 出典・参考文献

本コースで扱う概念・フレームワーク・用語の典拠をまとめます。本文は教育目的で
意訳・要約しており、正確な定義は一次資料を参照してください。リンクは原典(または
公式・安定した公開ページ)がある場合に**文献名へ**付けています。**URLは将来
変わることがあります**。リンク切れの際は文献名で検索してください。

> 表記について:本コースの企業・IOC・レポートはすべて**架空**です。ここに挙げる
> 文献は、コースが下敷きにした**概念・枠組みの出典**であり、架空シナリオの
> 裏付けではありません。

---

## CTIの定義・インテリジェンス一般

| 概念 | 出典 |
|------|------|
| CTI(脅威インテリジェンス)の定義、および PIR/IR/SIR の実務的解説 | Gartner『Definition: Threat Intelligence』(2013、有償)。公開の実務ガイドは [SANS『Bridging Gaps in CTI: A Practical Guide to Threat-Informed Security & PIRs』](https://www.sans.org/blog/bridging-gaps-cti-practical-guide-threat-informed-security-pirs) |
| データ/情報/インテリジェンスの区別、インテリジェンスサイクル(6段階) | U.S. JCS [『JP 2-0, Joint Intelligence』](https://www.jcs.mil/Doctrine/Joint-Doctrine-Pubs/2-0-Intelligence-Series/) |
| CTIのレベル(戦略・運用・戦術) | FIRST CTI SIG [『CTI Introduction(Curriculum)』](https://www.first.org/global/sigs/cti/curriculum/cti-introduction) |
| 脅威の3要素(意図・能力・機会)、活動グループ(Rule of 2)、アセスメントの構成要素 | Nickels, K. & Brown, R.『CTI Cheat Sheet v1.1』(SANS、FOR578 の内容に基づく三つ折りリファレンス)。より広くは Lee, R. M. 監修 SANS [FOR578: Cyber Threat Intelligence](https://www.sans.org/cyber-security-courses/cyber-threat-intelligence/) |
| 戦略環境の系統的走査(STEEP+S)、サイクルの非直線性と破綻パターン、収集管理(CMF) | Edmondson, M.『The Intelligence Analyst's Playbook』(SANS OSINT ポスター、©2026 SANS)。STEEP/PESTLE 系の環境走査は戦略分析の一般的枠組み |

## インテリジェンス要求(IR / PIR / SIR)

| 用語 | 出典 |
|------|------|
| IR(Intelligence Requirement)、PIR(Priority Intelligence Requirement)、SIR(Specific Information Requirement)、EEI の階層と定義 | U.S. JCS [『JP 2-01, Joint and National Intelligence Support to Military Operations』](https://edocs.nps.edu/dodpubs/topic/jointpubs/JP2/JP2_01_120105.pdf) |

> **要点(本コースの用語法):** IR は要求の総称。**PIR は IR のうち意思決定者が
> 優先指定したもの**。**SIR は PIR を収集可能な粒度に分解した具体的情報要求**。
> 流れは「IR(優先)→ PIR →(分解)→ SIR → 収集」。
> ※ CTI 業界では略語 `IR` を「Information Requirement」の意味で「サブ項目」に
> 使う流儀もあり混同されやすいため、本コースでは分解単位を一貫して **SIR** と
> 呼びます。実務的な PIR/IR/SIR の解説は [SANS のガイド](https://www.sans.org/blog/bridging-gaps-cti-practical-guide-threat-informed-security-pirs) も参照。

## 脅威分析フレームワーク(Week 2)

| フレームワーク | 出典 |
|----------------|------|
| Cyber Kill Chain | Hutchins, Cloppert, Amin [『Intelligence-Driven Computer Network Defense…』](https://www.lockheedmartin.com/content/dam/lockheed-martin/rms/documents/cyber/LM-White-Paper-Intel-Driven-Defense.pdf)(Lockheed Martin, 2011) |
| Diamond Model of Intrusion Analysis | Caltagirone, Pendergast, Betz [『The Diamond Model of Intrusion Analysis』](https://www.activeresponse.org/wp-content/uploads/2013/07/diamond.pdf)(2013) |
| MITRE ATT&CK(Tactic / Technique / Sub-technique) | The MITRE Corporation [『MITRE ATT&CK®』](https://attack.mitre.org/) |
| Pyramid of Pain | Bianco, D. J. [『The Pyramid of Pain』](https://detect-respond.blogspot.com/2013/03/the-pyramid-of-pain.html)(2013) |

## 収集・OSINT・情報源評価(Week 3)

| 概念 | 出典 |
|------|------|
| 情報源信頼性(A–F)/ 情報確度(1–6)= Admiralty Code(NATO評価尺度) | NATO『STANAG 2511 / AJP-2.1, Intelligence Procedures』(一般非公開) |
| CRAAP テスト(Currency/Relevance/Authority/Accuracy/Purpose)による情報源評価 | Blakeslee, S. [『The CRAAP Test』](https://library.csuchico.edu/help/source-or-information-good)(California State University, Chico、2004)。CTI 文脈への適用は Edmondson, M.『The Intelligence Analyst's Playbook』(SANS、©2026) |
| 収集管理(CMF)、Source Attribution 記法、人間の痕跡(human fingerprints) | Nickels & Brown『CTI Cheat Sheet v1.1』および Edmondson, M.『The Intelligence Analyst's Playbook』(いずれも SANS) |
| 証明書透明性(Certificate Transparency)ログ | Laurie, Langley, Kasper [『RFC 6962, Certificate Transparency』](https://www.rfc-editor.org/rfc/rfc6962)(IETF, 2013) |
| Passive DNS の考え方 | Weimer, F. [『Passive DNS Replication』](https://www.first.org/conference/2005/papers/florian-weimer-paper-1.pdf)(FIRST Conference, 2005) |
| OPSEC(運用上の安全)の枠組み | U.S. [『NSDD 298』](https://irp.fas.org/offdocs/nsdd/nsdd-298.pdf)(1988) |

## 分析の実務(Week 4)

| 概念 | 出典 |
|------|------|
| IOC と TTP、Pyramid of Pain における優先度 | Bianco, D. J. [『The Pyramid of Pain』](https://detect-respond.blogspot.com/2013/03/the-pyramid-of-pain.html)(上掲) |
| 滞留時間(dwell time)等のインシデント指標 | Mandiant / Google Cloud [『M-Trends』](https://www.mandiant.com/m-trends)(各年版) |

## 分析技法・思考法(Week 5)

| 技法 | 出典 |
|------|------|
| 認知バイアス、競合仮説分析(ACH) | Heuer, R. J. Jr. [『Psychology of Intelligence Analysis』](https://www.cia.gov/resources/csi/books-monographs/psychology-of-intelligence-analysis-2/)(CIA CSI, 1999)/ [Internet Archive](https://archive.org/details/PsychologyOfIntelligenceAnalysis) |
| キーアサンプションチェック等の構造化分析技法(SATs) | Heuer & Pherson『Structured Analytic Techniques for Intelligence Analysis』(CQ Press、書籍) |
| 確度表現(WEP)の7段階と確率帯、確率と確度の区別、アナリティック・スタンダード | U.S. ODNI [『ICD 203, Analytic Standards』](https://www.dni.gov/files/documents/ICD/ICD%20203%20Analytic%20Standards.pdf)。原典は Kent, S. [『Words of Estimative Probability』](https://www.cia.gov/resources/csi/static/Words-of-Estimative-Probability.pdf)(1964)。CTI での適用は [CIS(MS-ISAC)『Words of Estimative Probability, Analytic Confidences and SATs』](https://www.cisecurity.org/ms-isac/services/words-of-estimative-probability-analytic-confidences-and-structured-analytic-techniques) |
| 確度尺度の流儀差(帯・語彙が組織で異なる) | UK Cabinet Office / PHIA [『Professional Development Framework』の Probability Yardstick](https://www.gov.uk/government/publications/professional-development-framework-for-all-source-intelligence-assessment)。本コースは ICD 203 を採用し、共有時に凡例を添える方針 |
| 高速/低速思考(System 1 / System 2)、認知バイアスの発生機序 | Kahneman, D.『Thinking, Fast and Slow』(Farrar, Straus and Giroux、2011、書籍) |
| 論理的誤謬(反復論証・立証責任・相関と因果の混同・偽の二択 等) | 論理学の一般的分類。CTI 文脈の整理は Nickels & Brown『CTI Cheat Sheet v1.1』(SANS)を参照 |
| 構造化された対策とワナ(悪魔の代弁者、プレモーテム、合意の誤認、不在の見落とし 等) | Edmondson, M.『The Intelligence Analyst's Playbook』(SANS、©2026)。悪魔の代弁者/プレモーテム等の技法は Heuer & Pherson(上掲)にも収録 |

## レポーティング・活用(Week 6)

| 概念 | 出典 |
|------|------|
| BLUF(Bottom Line Up Front) | U.S. Army [『AR 25-50, Preparing and Managing Correspondence』](https://web.archive.org/web/20250317140055/https://home.army.mil/wood/application/files/3015/5751/8343/AR_25_50_Army_Correspondence.pdf) |
| インテリジェンス・プロダクトの標準構成(BLUF/主要判断/証拠/代替仮説/含意/見通し)と執筆チェックリスト | Edmondson, M.『The Intelligence Analyst's Playbook』(SANS、©2026)。判断への確度付与と分析基準は ODNI『ICD 203』(上掲) |
| TLP 2.0(Traffic Light Protocol) | FIRST.org [『Traffic Light Protocol (TLP) Version 2.0』](https://www.first.org/tlp/)(2022) |
| STIX / TAXII | OASIS CTI TC [『STIX 2.1 / TAXII 2.1』](https://oasis-open.github.io/cti-documentation/) |

## 安全・架空化のための予約値

| 用途 | 出典 |
|------|------|
| ドキュメント用IPアドレス(192.0.2.0/24, 198.51.100.0/24, 203.0.113.0/24) | Arkko, Cotton, Vegoda [『RFC 5737』](https://www.rfc-editor.org/rfc/rfc5737)(IETF, 2010) |
| 予約ドメイン(.example, example.com 等) | Eastlake, Panitz [『RFC 2606』](https://www.rfc-editor.org/rfc/rfc2606)(IETF, 1999) |
| defang表記(`hxxp`, `[.]`)| 業界慣行(標準仕様ではない) |

---

> 補足:本一覧は「概念の典拠」を示すものです。各文献の版・改訂により定義表現が
> 異なる場合があります。実務でレポートに用いる際は、引用元の最新版を確認してください。
