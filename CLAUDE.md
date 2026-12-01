# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## プロジェクト概要

https://fukuya-fs.com — 飲食店専門のSNS・MEOコンサルティング「Fukuya Food & SNS Consulting」の1ページ完結型LP。個人事業主のサイト。もともとAntigravityで開発され、Claude Codeに移行した。

## 構成

ビルド工程なしの純粋な静的サイト。フレームワーク・パッケージマネージャ・テストは存在しない。

- `index.html` — サイト全体(マークアップ・スタイル・JSすべてこの1ファイルに集約)
- `thanks.html` — フォーム送信後のサンクスページ
- `sns.html` / `lp.html` / `app.html` / `menu.html` — サービス別ページ(2026-09-03新設。検索語の受け皿)。**手で編集せず `tools/gen_service_pages.py` のPAGESデータを直して `python tools/gen_service_pages.py` で再生成する**(FAQPage/Service/Breadcrumb JSON-LDは同一データから自動生成されるため常に一致)。価格・エリア・プラン内容を変えたらindex.html・llms.txtと同時にこちらも更新
- `column/index.html`・`column/*.html` — コラム(2026-12-02新設。AI検索・Google検索で質問に引用されるための記事)。**手で編集せず `tools/gen_column.py` の ARTICLES にデータを足して `python tools/gen_column.py` で生成する**(ヘッダー・フッター・`<head>` は gen_service_pages.py の部品を再利用し、リンクはルート相対 `/...` に変換。Article/FAQPage/BreadcrumbList JSON-LD は表示と同じデータから生成)。URLは `/column/` と `/column/<slug>.html` の形で統一し、`/column/index.html` へのリンクは作らない。本文は `body` にブロック(h2/p/table/tablen/h3s/checks/note)で書く。3列以上や長文の表は `tablen`(スマホでは1行ずつのカード表示)。関連記事は `related` に slug を2つ。事例記事は `kicker`(h1上のラベル)と `card_label`(一覧のカードの「事例」ラベル)を指定し、本文で `h3`(中に複数ブロック)と `burden`(お店の負担)を使える。記事を追加して実行すると、トップページ `#column` の最新記事カード(`<!-- column-latest:start/end -->` の間)も自動で差し替わる。sitemap.xml・llms.txt の「コラム」節は手で更新する。調査データを引用するときは出典ページで数値・タイトル・日付を照合し(2026-12-02の照合では、指示文の数値が出典に無かった例や、出典タイトル・更新日の取り違えがあった)、SOEL株式会社の調査を引用した箇所には「出典：SOEL株式会社調べ（2026年）」を添える
- サービス別ページの追加セクション(2026-12-02): lp.html に「実績(RESULT)」(料金の直前)、sns.html に「支援事例(CASE)」(ご依頼の流れの直前)。白/warm の交互を保つため、両ページは `pricing_bg`/`steps_bg`/`faq_bg` で以降の背景を入れ替えている。AI検索経由の契約件数(2026年10〜11月に5件)は lp.html・事例記事・llms.txt の3か所に書いてあるので、数字を更新するときは3か所そろえる
- `privacy.html` — プライバシーポリシー+免責事項(フォーム脇とフッターからリンク)。特商法表記はオンライン決済がないため意図的に未掲載(住所・電話の公開回避)。アプリ正式リリース時は利用規約・アプリ用ポリシー等が別途必要
- `styles.css` — スクロールバー等の補助スタイルのみ(ほぼ未使用。主要スタイルはindex.html内)
- `images/fukuya-logo.png` — ロゴ(168×168px。元の2048px版は必要ならユーザーに確認)
- `images/ogp.png` — OGP画像(1200×630px)
- `images/profile-avatar.png` — 代表プロフィール用の男性イラストアイコン(顔写真を使わない方針のため。336×336px、元画像1000pxはユーザーのDownloadsに)
- `site.js` — 全ページ共通の小さなスクリプト(2026-11-24新設)。最初に着地したときの参照元ホスト名・`utm_source`・最初のページを sessionStorage に保持し、フォームの hidden 欄「流入元」に入れる(ChatGPT経由のリンクには `utm_source=chatgpt.com` が付く)。Cookie不使用。扱う情報を変えたら privacy.html も更新すること
- `<32桁の英数字>.txt` — IndexNow の所有確認キー(公開前提の値。削除しないこと)。**本番反映後に `python tools/indexnow.py` を実行すると、Bing等へ更新を即時通知できる**(ChatGPTの検索は主にBingの索引を使うため、内容を更新したら毎回実行する)
- **アクセス解析(2026-11-24導入):** Cloudflare Web Analytics のビーコン(`static.cloudflareinsights.com/beacon.min.js`)を全ページの `</body>` 直前に手動で入れている(本体はプロキシOFFのため自動挿入されない。Cloudflareダッシュボードの Web analytics には「fukuya-fs.com」が2枠あり、手動スニペット用の枠が本体サイト、Automatic setup の枠が自社アプリ=サブドメイン。アプリ側の自動挿入トークンは本体では503で拒否されるので流用しないこと)。Cookie不使用。ページを新設したら必ずビーコンも入れること。`<head>` の `msvalidate.01` は Bing Webmaster Tools の所有確認タグ(削除しない)
- `robots.txt` / `sitemap.xml` — SEO用。ページを追加したらsitemap.xmlにも追記すること。robots.txtはAIクローラー(GPTBot等)を明示許可している
- `llms.txt` — AI検索(LLM)向けの事業サマリー。**サービス内容・価格を変更したらこのファイルも必ず同期すること**

### index.html の内部構造

- **Tailwind CSS を CDN(`cdn.tailwindcss.com`)で読み込み**、`<head>` 内のインラインスクリプトで `tailwind.config` を定義。カスタムカラーは `fukuya-*`(dark / orange / blue など)、アニメーションは float / fadeUp / kenburns
- **AOS(Animate On Scroll)** をCDNで読み込み、末尾の `<script>` で初期化。スクロールアニメーションは `data-aos` 属性で制御
- セクション構成(id): ヒーロー → `glance`(一目でわかるFukuya: 事業の定義文+料金/経験/エリア/返信目安の4タイル。AI検索経由の訪問者向け、2026-10-22新設) → `pain` → `worldview` → `results`(実績: クライアント2店舗のInstagramインサイト実測値。2026-10-23新設) → `pricing`(SNSプラン) → `lp`(LP制作。AIO標準搭載の訴求バンドあり) → `apps` → `menu`(メニュー作成) → `reasons` → `promises` → `profile` → `faq` → `column`(コラムの最新記事カード。2026-12-02新設) → `contact`(フォーム前に「お問い合わせの流れ」3ステップあり)。※2026-08-02にサービス順を「SNS→LP→アプリ→メニュー」に再編。旧id `spots` は廃止
- **モバイルファースト(2026-10-22):** スマホ(375px)での不自然な改行を防ぐため、見出し・短文・価格表ラベルは文節ごとに `<span class="inline-block">…</span>` で囲む方針(`h1,h2,h3 { text-wrap: balance }` も併用)。価格表の金額側は `whitespace-nowrap`、ラベル側は折返し可。テキストを編集したら必ず375px幅で確認すること。スマホには固定CTAバー(`#mobile-cta`、スクロール500px以降に表示、`#contact`・フッター表示中は非表示)がある
- **構造化データ(2026-10-22刷新):** 事業者情報は `@graph` で Organization(ProfessionalService)/Person/WebSite/WebPage を `@id` で連結し、`hasOfferCatalog` に全サービス価格を保持。価格・サービス変更時はここも更新し、WebPageの `dateModified` を更新する
- **実績セクションのポリシー(2026-10-23):** 店名は出さず「赤坂のフレンチレストラン様」「池袋の居酒屋様」のように地名+業態で表記(クライアントの了承取得済み)。数値はInstagramインサイトの実測値をそのまま載せ、加工しない・成果を保証しない注記を必ず残す。前期間比がマイナスの店舗は比較%を載せず絶対値で示す(隠すのではなく「比較を載せない」だけ。聞かれたら正直に説明)。グラフ画像は `images/insight-case*.webp`(スクショからグラフ部分のみ切り出し、サムネイル・投稿文・アカウント名を含めない)。数値更新時はllms.txtの「実績」節も同期
- 世界観の軸: 「IT会社でも広告代理店でもなく、飲食の現場出身」という差別化。ヒーローのバッジ・painセクション末尾・各サービスのキャッチ・プロフィールで一貫させる
- `<head>` にJSON-LD構造化データが2つ(ProfessionalService と FAQPage)ある。**FAQセクションの文言を変えたらFAQPage JSON-LDも必ず同期させること**(Googleのガイドラインで表示内容と一致が必須)
- 代表者は寺島久雄(サイト上に公開済み。顔写真は使わない方針)
- **対応エリアポリシー(2026-07-23決定):** 撮影・対面を伴うサービス(スタンダードプラン/メニュー・LP制作)は東京都内・神奈川・埼玉・千葉(一部地域は要相談)。ライトプランとアプリ開発は全国オンライン対応。エリア表記はヒーロー・料金カード・スポット注記・FAQ・JSON-LD(areaServed)・プロフィールに分散しているので、変更時はすべて同期させること
- **アプリ開発の公開価格(2026-07-23決定):** オーダーメイド開発 初期¥300,000〜(税抜・個別見積)/月額運用・保守¥15,000〜(税抜)
- **自社アプリの掲載ポリシー(2026-08-21更新):** スマ仕入(sumaden.fukuya-fs.com=納品書読取・原価計算)/スマ売上(sumauriage.fukuya-fs.com=売上伝票撮影・自動集計/ローカル: C:\antigravity-app\fukuya-check-app)/スマ棚(sumadana.fukuya-fs.com=音声棚卸/ローカル: C:\antigravity-app\fukuya-inventory-app)の3本とも、名称・内容・リンクの紹介はOK。ただし**クライアント向けモニター提供段階で一般販売は未開始**のため、料金は載せず「モニター提供中・一般提供は準備中」と表記すること。アプリを追加・変更したらllms.txtも同期
- **LP制作の公開価格(2026-08-02改定):** 初回制作費¥69,800(税抜。企画・原稿作成/デザイン・スマホ対応/AI検索(AIO)・SEO・MEO対策一式/公開設定)+月額¥9,800(税抜。維持・管理/メニュー・写真の月次更新)。相場比較の出典: Web幹事・STOCK SUN等 2026年(相場を盛らないこと)。価格変更時はFAQ表示・FAQPage/ProfessionalService JSON-LDも同期
- **スタンダードプランの内容(2026-08-02改定):** 撮影 月1〜2回/Instagram投稿・リール運用代行 週2〜3回/月1回オンラインMTG/ライトプラン全内容包含。**MEO情報更新・口コミ管理はプラン内容から削除済み**(MEOの分析・レポートはライトプラン側に含まれる)。個別外注比較は「SNS運用10〜30万+撮影1回2〜5万=月12万前後〜」ベース
- **料金の見せ方(2026-08-02統一):** 全サービス(ライト/スタンダード/メニュー/LP)を「左=一般相場の価格帯リスト(グレー)/右=FUKUYA強調カード(黒+ゴールド、バッジ付き)」の比較レイアウトで統一
- 売りの軸:「毎日最新AIで市場・アルゴリズムを分析する根拠のあるSNS運用」。誇大表現(「必ず伸びる」等)は景表法リスクがあるため使わない
- 末尾のインラインJS: AOS初期化、スマホメニュー(`#menu-btn` / `#mobile-menu`)の開閉、スマホ固定CTA(`#mobile-cta`)の表示制御

### お問い合わせフォーム(重要)

`#contact` のフォームは **FormSubmit**(formsubmit.co)を使用。送信先は `info@fukuya-fs.com`(Google Workspace)。フォームを編集する際は以下を壊さないこと:

- `action="https://formsubmit.co/info@fukuya-fs.com"`
- hidden フィールド: `_subject`(メール件名)/ `_next`(送信後リダイレクト先 = thanks.html)/ `_captcha=false` / `_template=table`
- honeypot: `name="_honey"` の隠し入力欄(スパム対策)
- 送信者メール欄は `name="email"` のままにする(FormSubmitが自動でReply-Toに設定する)
- 項目順(=通知メールの表の順): category → 店舗名(必須) → エリア(必須) → name → email → 何で知ったか(任意。質問文「Fukuyaを何で知りましたか？」、選択肢 Google検索/Googleマップ/ChatGPTなどのAI/Instagram/note/ご紹介/その他。2026-12-02に旧「きっかけ」欄を置き換え) → AIへの質問(任意。AIに何と聞いたかを集める。2026-11-24追加) → message → 流入元(hidden。`site.js` が自動入力)。`_honey` はラベルなし・`style="display:none"` の単独input(2026-10-15スパム対策)

- **送信方法(2026-12-02〜): AJAX(非同期)送信。** index.html 末尾の script が submit を止め、`https://formsubmit.co/ajax/info@fukuya-fs.com` へ fetch で送る(body は URLSearchParams=フォームの並び順のまま、headers は `Accept: application/json` のみ、`keepalive: true`、`_next` は送らない)。ボタンを押した瞬間にフォームを隠して同じ場所に完了表示(`#contact-result`、文面は thanks.html と同じ+「1営業日以内に返信がない場合は info@ へ」の一文)を出し、裏で送信する。送信前に `reportValidity()` で必須チェック、流入元が空なら sessionStorage から補完、`_honey` に値があれば送信せず完了表示のみ、送信中はボタン無効化(二重送信防止)。form の `action`(通常エンドポイント)と `_next` は JavaScript が動かない環境向けの保険として残している
- **判定ルール(2026-12-02改定):** FormSubmit は応答が遅い・522 を返すことがあり、30秒で失敗扱いにしていた頃に「エラー表示なのに実際はメールが届いていた」誤表示が起きた。そのため、ブラウザ側では届いたかを判定できない前提で作っている
  - エラー表示(`data-state="error"`、入力を残してフォーム再表示+「もう一度送信する」)にするのは**確実に送れていない場合だけ**: 送信時点で `navigator.onLine === false`、または応答 JSON が `success` を false / "false" と明示した場合
  - それ以外(45秒タイムアウト・HTTPエラー・JSONでない応答・fetch の TypeError など**届いたか不明**)は完了表示のまま変えず、**5秒後に1回だけ自動再送**する。再送時は件名(`_subject`)を「【Fukuya】サイトからのお問い合わせ（自動再送）」に変える。再送の結果にかかわらず画面は完了表示のまま
  - タイムアウトしても元の送信は abort しない(keepalive のまま走らせ続ける)。そのため同じ問い合わせが通常の件名と「（自動再送）」付きの件名で**重複して届くことがある**(許容)
- 動作確認は、ブラウザ上で fetch を差し替えて外部に送らずに行う(本番への実送信テストはユーザーが行う)
- GitHub Pages は POST を受け付けない(405)ため、Netlify Forms などサーバー側で受ける仕組みは使えない(2026-12-02 確認)

※ 2026-07-20まではNetlify Formsを使用していたが、フォーム検出が無効でずっと不通だったことが判明し、GitHub Pages移行と同時にFormSubmitへ置き換えた。

## 開発方法

ビルド不要。ローカル確認は index.html をブラウザで開くか、簡易サーバーを立てる:

```
python -m http.server 8000
```

※ フォーム(FormSubmit)への実送信テストは本番でのみ行うこと。

## デプロイ(重要)

ホスティングは **GitHub Pages**(リポジトリ `terra369369/fukuya-website`、**公開リポジトリ**、mainブランチ/ルート配信、カスタムドメイン fukuya-fs.com)。**mainにプッシュすると自動で本番に反映される**(通常1〜2分)。つまりmainへのプッシュ=即本番公開。未確認の変更はブランチを切って作業し、プッシュ前に必ずローカルで表示確認すること。

- リポジトリ直下の `CNAME` ファイル(GitHubが自動管理)を削除しないこと
- DNSは**Cloudflare管理**(2026-08-02にWixから移管。スマ仕入のサブドメイン運用のため)。メール(MX)はGoogle Workspace — MXレコードには触れないこと。本体サイトのA/CNAMEはプロキシOFF(DNS only)のままにすること(GitHub Pagesの証明書更新のため)
- サブドメイン `sumaden.fukuya-fs.com` = 自社アプリ「スマ仕入」(納品書読み取り・原価計算)。別リポジトリ `terra369369/fukuya-smaden`(ローカル: C:\fukuya-smaden、Cloudflare Workers+OpenNext、デプロイは `npm run deploy:cf`)
- 旧ホスティングはNetlify(2026-07-20まで。クレジット枯渇でデプロイ不能になりGitHub Pagesへ移行した)

## 既知の問題

- Tailwind CDN版は本番利用非推奨(公式警告あり)。将来的にはビルド版への移行を検討

## 履歴メモ

2026-07-20の移行時、`index.html` の `#spots` セクション周辺がタグ破損で消失していたため、本番サイト(fukuya-fs.com)の公開版を参照して復元した。メニュー作成 ¥35,000 / LP作成 ¥59,800〜 という価格は本番版から引き継いだもの。
