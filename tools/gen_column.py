# -*- coding: utf-8 -*-
"""コラム(/column/)の一覧ページと記事ページを生成する。
ヘッダー・フッター・<head> は gen_service_pages.py の部品を再利用し、
サブディレクトリから参照できるようにリンクをルート相対(/...)へ変換する。
記事を追加するときは ARTICLES にデータを足して `python tools/gen_column.py` を実行する
(トップページ index.html の「最新記事カード」も、マーカー間を自動で差し替える)。
FAQPage / Article / BreadcrumbList の JSON-LD は表示と同じデータから生成する。

本文(body)はブロックのリストで書く:
  ("h2", ラベル, 見出しHTML, [ブロック...])  … 見出しつきのまとまり(ラベル SUMMARY のときだけ下余白が小さい)
  ("p", HTML)                                 … 段落
  ("table", (見出し1, 見出し2), [(項目, 数値)...], 注記)   … 2列(右列は数値・右寄せ)
  ("tablen", (見出し...), [(値...)...], 注記)             … 3列以上/長文の表(スマホでは行ごとのカード表示)
  ("label", テキスト)                         … 表の上の小見出し
  ("h3s", [(見出しHTML, 本文HTML)...])        … 金線つきの h3 の並び
  ("checks", [テキスト...])                   … ✓ の箇条書き
  ("note", テキスト)                          … 小さな注記(出典表記など)
一覧・トップページのカードの要約は "card_summary" で個別に指定できる(未指定なら "lead_first")。
"""
import json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_service_pages as g  # noqa: E402  (部品の再利用のみ。import ではページを書き出さない)

OUT = g.OUT
BASE = g.BASE
COLUMN_URL = BASE + "/column/"
LINK = 'class="text-fukuya-dark underline hover:text-fukuya-accent transition"'


def ib(*parts):
    """文節ごとに inline-block で囲み、スマホで語の途中で折り返さないようにする"""
    return "".join(f'<span class="inline-block">{x}</span>' for x in parts)


def rootify(s):
    """サービスページ用の相対リンクを、/column/ 配下でも正しく辿れるルート相対リンクに変換する"""
    s = s.replace('href="index.html#', 'href="/#').replace('href="index.html"', 'href="/"')
    for f in ("sns.html", "lp.html", "app.html", "menu.html", "privacy.html"):
        s = s.replace(f'href="{f}"', f'href="/{f}"')
    s = s.replace('src="images/', 'src="/images/').replace('href="images/', 'href="/images/')
    s = s.replace('src="site.js"', 'src="/site.js"')
    left = re.findall(r'(?:href|src)="(?!/|https?:|mailto:|#)[^"]*"', s)
    assert not left, f"ルート相対に変換できていないリンクがあります: {left}"
    return s


def section_head(label, title, h="h2"):
    cls = "text-2xl md:text-3xl" if h == "h2" else "text-2xl md:text-4xl"
    return f'''
                <div class="inline-flex items-center gap-3 mb-4"><span class="gold-line"></span><span class="label-tag text-fukuya-mid tracking-[0.2em]">{label}</span></div>
                <{h} class="{cls} font-bold text-fukuya-dark mb-6" style="line-height:1.45">{title}</{h}>'''


def p_(text):
    return f'\n                <p class="text-sm md:text-base text-gray-600 font-light leading-relaxed mb-5">{text}</p>'


def note_(text):
    return f'\n                <p class="text-[11px] text-gray-400 font-light mb-6">{text}</p>'


def table(head, rows, caption):
    trs = "".join(f'''
                        <tr class="border-t border-gray-200">
                            <td class="px-4 py-3 text-gray-700">{a}</td>
                            <td class="px-4 py-3 text-right font-bold text-fukuya-dark whitespace-nowrap">{b}</td>
                        </tr>''' for a, b in rows)
    return f'''
                <div class="overflow-x-auto mb-2">
                    <table class="w-full text-sm border border-gray-200 bg-white">
                        <thead class="bg-fukuya-warm">
                            <tr>
                                <th scope="col" class="px-4 py-3 text-left text-xs font-bold text-fukuya-dark tracking-wider">{head[0]}</th>
                                <th scope="col" class="px-4 py-3 text-right text-xs font-bold text-fukuya-dark tracking-wider whitespace-nowrap">{head[1]}</th>
                            </tr>
                        </thead>
                        <tbody>{trs}
                        </tbody>
                    </table>
                </div>
                <p class="text-[11px] text-gray-400 font-light mb-6">{caption}</p>'''


def table_n(heads, rows, caption=""):
    """3列以上や長文の表。PCでは通常の表、スマホでは1行を1枚のカードとして縦に並べる(横スクロールなし)"""
    ths = "".join(f'\n                                <th scope="col" class="px-4 py-3 text-left text-xs font-bold text-fukuya-dark tracking-wider align-bottom">{h}</th>' for h in heads)
    trs = ""
    for row in rows:
        tds = ""
        for i, (h, v) in enumerate(zip(heads, row)):
            if i == 0:
                tds += f'\n                            <th scope="row" class="block md:table-cell px-4 pt-4 pb-1 md:py-3 text-left font-bold text-fukuya-dark align-top">{v}</th>'
            else:
                last = " pb-4" if i == len(heads) - 1 else " pb-1"
                tds += (f'\n                            <td class="block md:table-cell px-4 pt-1{last} md:py-3 text-gray-700 font-light align-top">'
                        f'<span class="md:hidden block text-[10px] text-gray-400 tracking-wider">{h}</span>{v}</td>')
        trs += f'\n                        <tr class="block md:table-row border-t border-gray-200">{tds}\n                        </tr>'
    cap = note_(caption) if caption else '\n                <div class="mb-6"></div>'
    return f'''
                <div class="mb-2">
                    <table class="w-full text-sm border border-gray-200 bg-white">
                        <thead class="hidden md:table-header-group bg-fukuya-warm">
                            <tr>{ths}
                            </tr>
                        </thead>
                        <tbody>{trs}
                        </tbody>
                    </table>
                </div>{cap}'''


def h3s_(items):
    return "".join(f'''
                <div class="border-l-2 pl-5 mb-8" style="border-color:#c8a97e">
                    <h3 class="text-base md:text-lg font-bold text-fukuya-dark mb-3 leading-snug">{t}</h3>
                    <p class="text-sm md:text-base text-gray-600 font-light leading-relaxed">{d}</p>
                </div>''' for t, d in items)


def checks_(items):
    lis = "".join(f'<li class="flex items-start gap-3">{g.CHECK}<span class="text-gray-600 font-light">{i}</span></li>' for i in items)
    return f'\n                <ul class="space-y-3 text-sm md:text-base mb-6">{lis}</ul>'


def render_blocks(blocks):
    out = ""
    for b in blocks:
        kind = b[0]
        if kind == "h2":
            _, label, title, inner = b
            mb = "mb-12" if label == "SUMMARY" else "mb-14"
            out += f'\n                <div class="{mb}">' + section_head(label, title) + render_blocks(inner) + "\n                </div>"
        elif kind == "p":
            out += p_(b[1])
        elif kind == "table":
            out += table(*b[1:])
        elif kind == "tablen":
            out += table_n(*b[1:])
        elif kind == "label":
            out += f'\n                <p class="text-sm font-bold text-fukuya-dark mb-3">{b[1]}</p>'
        elif kind == "h3s":
            out += h3s_(b[1])
        elif kind == "checks":
            out += checks_(b[1])
        elif kind == "note":
            out += note_(b[1])
        else:
            raise ValueError(kind)
    return out


def faq_html(faq):
    items = "".join(f'''
                <details class="group border-b border-gray-200 py-5">
                    <summary class="flex items-center justify-between cursor-pointer font-bold text-sm md:text-base text-fukuya-dark gap-4">
                        <span>{q}</span>
                        <span class="text-fukuya-orange flex-shrink-0 text-xl font-light transition-transform group-open:rotate-45">＋</span>
                    </summary>
                    <p class="mt-3 text-sm text-gray-500 font-light leading-relaxed">{a}</p>
                </details>''' for q, a in faq)
    return items


def breadcrumb_html(items):
    """items: [(label, href or None), ...]"""
    parts = []
    for label, href in items:
        if href:
            parts.append(f'<a href="{href}" class="hover:text-fukuya-dark transition">{label}</a>')
        else:
            parts.append(f'<span class="text-gray-600">{label}</span>')
    return f'''
    <!-- パンくず -->
    <div class="container mx-auto px-6 max-w-5xl pt-5">
        <nav aria-label="パンくず" class="text-[11px] text-gray-400 tracking-wider">
            {'<span class="mx-2">/</span>'.join(parts)}
        </nav>
    </div>'''


def breadcrumb_ld(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(items)]}


def page_header():
    """gen_service_pages の header() からパンくずを除いた部分(ナビはサービスページと同じ)"""
    h = g.header({"file": "", "short": ""})
    return h[:h.index("    <!-- パンくず -->")].rstrip() + "\n"


PUBLISHER = {
    "@type": "ProfessionalService",
    "@id": BASE + "/#organization",
    "name": "Fukuya Food & SNS Consulting",
    "url": BASE + "/",
    "logo": {"@type": "ImageObject", "url": BASE + "/images/fukuya-logo.png"},
    "image": BASE + "/images/ogp.png",
    "email": "info@fukuya-fs.com",
    "address": {"@type": "PostalAddress", "addressRegion": "東京都", "addressCountry": "JP"},
    "sameAs": ["https://x.com/terajima_fukuya", "https://note.com/long_clover8311"],
}
AUTHOR = {"@type": "Person", "@id": BASE + "/#person", "name": "寺島 久雄", "alternateName": "Hisao Terajima",
          "jobTitle": "代表", "url": BASE + "/#profile",
          "sameAs": ["https://x.com/terajima_fukuya", "https://note.com/long_clover8311"]}

GUIDE_BTN = 'class="inline-flex items-center justify-center border border-fukuya-dark text-fukuya-dark px-5 py-3 text-xs font-medium tracking-widest hover:bg-fukuya-dark hover:text-white transition-all"'
GUIDE_CTA = 'class="inline-flex items-center justify-center bg-fukuya-orange text-white px-5 py-3 text-xs font-medium tracking-widest hover:bg-fukuya-accent transition-all"'
CONTACT_LINK = ("/#contact", "無料診断を予約する →", True)

# ============================================================ 出典
SRC_SOEL_IG = {"text": "SOEL株式会社「Instagramと飲食店の情報に関する調査2026」（調査期間：2026年9月29日〜10月1日、全国の20〜59歳 400名、インターネット調査、2026年10月13日発表）",
               "url": "https://prtimes.jp/main/html/rd/p/000000006.000190796.html",
               "name": "Instagramと飲食店の情報に関する調査2026", "publisher": "SOEL株式会社", "date": "2026-10-13"}
SRC_SOEL_IG_SHORT = dict(SRC_SOEL_IG, text="SOEL株式会社「Instagramと飲食店の情報に関する調査2026」（2026年10月13日発表）")
SRC_SOEL_CAFE = {"text": "SOEL株式会社「ジャンル別 生活者調査シリーズ #04 カフェ・喫茶編」（2026年11月12日発表）",
                 "url": "https://prtimes.jp/main/html/rd/p/000000011.000190796.html",
                 "name": "ジャンル別 生活者調査シリーズ #04 カフェ・喫茶編", "publisher": "SOEL株式会社", "date": "2026-11-12"}
SRC_SOEL_IG_1127 = {"text": "SOEL株式会社「Instagramと飲食店の情報に関する調査2026」（2026年11月27日発表）",
                    "url": "https://prtimes.jp/main/html/rd/p/000000018.000190796.html",
                    "name": "Instagramと飲食店の情報に関する調査2026", "publisher": "SOEL株式会社", "date": "2026-11-27"}
SOEL_NOTE = "出典：SOEL株式会社調べ（2026年）"

# ============================================================ 記事データ
ARTICLES = []

# ---------------------------------------------------------------- 1本目
ARTICLES.append({
    "seq": 1,
    "slug": "instagram-only.html",
    "date": "2026-12-02",
    "date_ja": "2026年12月2日",
    "title": "飲食店はInstagramだけで十分？来店前の最後の確認は8割超が「Instagramの外」 | Fukuya Food & SNS Consulting",
    "description": "SOEL株式会社の2026年調査では、Instagramで見つけた店の来店前の最終確認先は82%がInstagramの外。情報がInstagramだけの店を見送った人は84%。理由と、お金をかけずにできる対策を飲食店向けに解説します。",
    "h1_text": "飲食店はInstagramだけで十分？来店前の「最後の確認」は8割超がInstagramの外",
    "h1": ib("飲食店は", "Instagramだけで十分？") + "<br class=\"hidden md:inline\">" + ib("来店前の「最後の確認」は", "8割超がInstagramの外"),
    "card_title": "飲食店はInstagramだけで十分？来店前の「最後の確認」は8割超がInstagramの外",
    "card_title_html": ib("飲食店は", "Instagramだけで十分？", "来店前の", "「最後の確認」は", "8割超がInstagramの外"),
    "lead_first": "結論から言うと、Instagramはお店を「見つけてもらう」入口としては強い一方で、「行くと決める」前の最後の確認は、8割以上の人がInstagramの外で行っています。",
    "lead_rest": "情報がInstagramにしかないお店は、値段や営業時間が分からないという理由で、来店を見送られていることが調査で分かっています。対策は、価格・営業時間・場所の3つを、Instagramの外にもそろえておくことです。",
    "body": [
        ("h2", "DATA 01", ib("来店前の", "「最後の確認先」は、", "82%がInstagramの外"), [
            ("p", "SOEL株式会社が2026年9〜10月に行った調査（20〜59歳の400人、Instagramで飲食店の投稿を見た人が対象）では、Instagramで見つけたお店に行く前に「最後に確認する場所」は次のとおりでした。"),
            ("table", ("確認先", "割合"), [("お店の公式サイト", "32%"), ("グルメサイト", "28%"), ("Googleマップ", "22%"), ("お店の公式Instagram", "10%")], SOEL_NOTE),
            ("p", "Instagramの外で確認する人は、合計で82%。お店のInstagramで最終確認する人は1割にとどまります。お客様は「Instagramで見つけて、ほかの場所で確かめてから行く」という動き方をしているということです。"),
        ]),
        ("h2", "DATA 02", ib("情報がInstagramだけの", "お店は、", "見送られている"), [
            ("p", "同じ調査では、「情報がInstagramにしかないお店」に出会ったことがある人が69%。そのうち84%が、そのお店への来店を見送った経験があると答えています（回答者全体の58%）。"),
            ("label", "見送った理由"),
            ("table", ("理由", "割合"), [("値段が分からない", "27%"), ("営業時間・定休日が分からない", "23%"), ("情報が古い", "19%"), ("場所が分からない", "17%")], SOEL_NOTE),
            ("p", "上位4つで86%。つまり見送りの理由のほとんどは、料理の魅力ではなく「行くために必要な情報が見つからない」ことです。せっかく投稿で興味を持ってもらえても、最後のひと押しで取りこぼしている可能性があります。"),
        ]),
        ("h2", "WHY", ib("なぜ、Instagramだけでは", "足りないのか"), [
            ("p", "Instagramは、写真や動画でお店の魅力を伝えるのは得意ですが、価格や営業時間のような「確認したい情報」を探すのは得意ではありません。情報が過去の投稿に散らばっていたり、臨時休業のお知らせが流れて見つからなかったりします。お客様は確実な情報を求めて、Googleで店名を検索したり、Googleマップやグルメサイトを開いたりします。そのときに情報が見つからない、または古いと、「やめておこう」となってしまうのです。"),
        ]),
        ("h2", "ACTION", ib("今日からできる対策", "（お金をかけない順に）"), [
            ("h3s", [
                (ib("① Googleマップ", "（Googleビジネスプロフィール）の", "情報を埋め切る"),
                 "無料で使えて、最終確認の22%を占める場所です。営業時間・定休日・メニューと価格・予約方法を、すべて入力しておきましょう。臨時休業や営業時間の変更も、その日のうちに反映するのが理想です。"),
                (ib("② Instagramの", "プロフィールとハイライトを", "「確認用」に整える"),
                 "プロフィールの1行目に「◯◯駅徒歩◯分｜ジャンル｜予算◯円」と書き、ハイライトに「メニューと価格」「アクセス」「予約」をまとめておくと、投稿をさかのぼらなくても必要な情報にたどり着けます。"),
                (ib("③ 価格・営業時間・定休日を、", "すべての場所でそろえる"),
                 "Instagram・Googleマップ・グルメサイト・公式サイトで情報が食い違っていると、お客様は不安になります。「情報が古い」は見送り理由の19%。値上げや営業時間の変更をしたら、すべての場所を一度に直す習慣をつけましょう。"),
                (ib("④ 1ページだけでも、", "公式サイトを用意する"),
                 "最後の確認先で最も多かったのは公式サイト（32%）でした。凝ったものでなくても、メニューと価格・営業時間・アクセス・予約方法がまとまった1ページがあるだけで、「ちゃんとしたお店」という安心感につながります。"),
            ]),
        ]),
        ("h2", "SUMMARY", "まとめ", [
            ("p", "Instagramは、お店を知ってもらう入口として今も欠かせません。ただ、来店を決めるのはInstagramの外です。「見つけてもらう（Instagram）」と「確かめてもらう（Googleマップ・公式サイト）」をセットで整えることで、投稿の努力を来店につなげることができます。"),
        ]),
    ],
    "guide": {"text": "Fukuyaでは、Googleマップの整備を含むInstagram運用のご相談や、1ページの公式サイト（LP）制作を承っています。「うちの場合はどこから直せばいい？」という段階でも、無料の店舗デジタル力診断で一緒に整理できます。",
              "links": [("/sns.html", "SNS運用代行について", False), ("/lp.html", "ホームページ（LP）制作について", False), CONTACT_LINK]},
    "faq": [
        ("ホームページがないと、お客様は来ませんか？", "ホームページがなくても来店はあります。ただし調査では、来店前の最終確認先として最も多いのが公式サイト（32%）でした。まずは無料のGoogleビジネスプロフィールを整え、余裕があれば1ページの公式サイトを用意するのがおすすめです。"),
        ("Googleビジネスプロフィールだけでも効果はありますか？", "あります。最終確認の22%はGoogleマップで行われており、無料で始められます。営業時間・メニューと価格・予約方法をすべて埋めておくことが第一歩です。"),
        ("Instagramの更新はやめてもいいですか？", "おすすめしません。Instagramはお店を見つけてもらう入口です。Instagramで興味を持ってもらい、Instagramの外で安心して確認してもらう、という役割分担で考えるのが効果的です。"),
    ],
    "sources": [SRC_SOEL_IG],
    "related": ["sns-agency-cost.html", "google-maps-4-steps.html"],
})

# ---------------------------------------------------------------- 2本目
ARTICLES.append({
    "seq": 2,
    "slug": "sns-agency-cost.html",
    "date": "2026-12-02",
    "date_ja": "2026年12月2日",
    "title": "飲食店のInstagram運用代行、費用相場はいくら？「自分でやる・相談だけ・丸ごと任せる」を比較 | Fukuya Food & SNS Consulting",
    # 出典照合(2026-12-02): STOCK SUN の記事に「小規模事業者向け 月5万〜15万円」「1投稿あたり3千円〜5万円」は見当たらず、
    # 同記事に記載のある「一部業務のみ依頼 月額5〜20万円」「個人・フリーランス 月額3〜10万円程度」に置き換えた
    "description": "SNS運用代行の相場は月10万〜30万円が中心、一部の業務だけを頼むなら月5万〜20万円の価格帯もあります。飲食店が「自分でやる」「相談だけ頼む」「丸ごと任せる」から選ぶときの費用と、契約前に確認したい5つのポイントを解説します。",
    "h1_text": "飲食店のInstagram運用代行、費用相場はいくら？「自分でやる・相談だけ・丸ごと任せる」を比較",
    "h1": ib("飲食店の", "Instagram運用代行、", "費用相場はいくら？") + "<br class=\"hidden md:inline\">" + ib("「自分でやる・", "相談だけ・", "丸ごと任せる」を比較"),
    "card_title": "飲食店のInstagram運用代行、費用相場はいくら？「自分でやる・相談だけ・丸ごと任せる」を比較",
    "card_title_html": ib("飲食店の", "Instagram運用代行、", "費用相場はいくら？", "「自分でやる・", "相談だけ・", "丸ごと任せる」を比較"),
    "lead_first": "SNS運用代行の費用は、戦略づくりや分析まで含む一般的なプランで月10万〜30万円が中心です。",
    "lead_rest": "投稿づくりなど一部の業務だけを頼むなら、月5万〜20万円の価格帯もあります。飲食店の場合は、金額だけで比べるより「何を任せて、何を自分でやるか」を先に決めると、払ったお金がきちんと来店につながりやすくなります。",
    "body": [
        ("h2", "PRICE", ib("SNS運用代行の", "費用相場"), [
            ("p", "比較サイト「Web幹事」の2026年8月の記事では、依頼する範囲によって月額の目安が次のように整理されています。"),
            ("tablen", ("月額の目安", "主に含まれる業務"), [
                ("10万円未満", "投稿作成の代行、簡単な画像編集、投稿作業"),
                ("10万〜30万円", "戦略づくり、競合調査、投稿づくり、毎月の分析レポート"),
                ("30万円以上", "広告の運用、キャンペーン企画、動画制作、手厚いコンサルティング"),
            ], "出典：Web幹事（2026年8月21日更新）をもとに作成"),
            ("p", "このほか、初期費用は0〜30万円程度、最低契約期間は半年程度の会社が多いとされています。また、Web制作会社のSTOCK SUNは、投稿画像や投稿文の作成など一部の業務だけを頼む場合の相場を月5万〜20万円、個人・フリーランスに頼む場合を月3万〜10万円程度としています。撮影が料金に含まれるかどうかでも、総額は大きく変わります。"),
        ]),
        ("h2", "OPTIONS", ib("飲食店の選び方は", "3つ"), [
            ("p", "飲食店のInstagramの任せ方は、大きく3つに分かれます。"),
            ("tablen", ("選び方", "費用の目安", "お店でやること", "向いているお店"), [
                ("自分でやる", "0円", "撮影・投稿・分析のすべて", "スタッフにSNSが得意な人がいて、時間も取れるお店"),
                ("相談だけ頼む（コンサル）", "月数万円〜", "撮影と投稿はお店、方向性と数字の見方を教わる", "撮影はできるが「何を投稿すればいいか」で迷っているお店"),
                ("丸ごと任せる（運用代行）", "月10万円前後〜（撮影は別料金のことも）", "確認と撮影日の段取りだけ", "営業で手一杯で、SNSに時間を割けないお店"),
            ]),
            ("p", "いきなり丸ごと任せるより、まず相談から始めて、お店で続けられる部分と任せたい部分を見極めるのも一つの方法です。"),
        ]),
        ("h2", "CHECK", ib("契約前に確認したい", "5つのポイント"), [
            ("h3s", [
                (ib("① 撮影は", "料金に含まれているか"),
                 "撮影が別料金だと、月額は安く見えても総額が膨らむことがあります。月に何回、何カットまで撮ってもらえるのかを確認しましょう。"),
                (ib("② 最低契約期間と", "解約の条件"),
                 "半年程度の最低契約期間を設けている会社が多いため、「月額×契約期間」で予算を考えておくと安心です。"),
                (ib("③ 毎月のレポートで", "「どの数字」を見るか"),
                 "フォロワー数やいいね数だけでは、来店につながっているかは分かりません。保存数・シェア（送信）数のほか、Googleマップでのルート検索や電話の数など、来店に近い数字まで一緒に見てくれるかを確認しましょう。"),
                (ib("④ Googleマップまで", "見てくれるか"),
                 f'Instagramで見つけたお店に行く前の最後の確認は、8割以上がInstagramの外で行われています（詳しくは<a href="/column/instagram-only.html" {LINK}>「飲食店はInstagramだけで十分？」の記事</a>へ）。Instagramだけでなく、Googleマップの情報や口コミまで含めて見てくれるかは、来店を増やすうえで大きな差になります。'),
                (ib("⑤ 飲食店の現場を", "分かっているか"),
                 "仕込みやピークの時間帯を避けた撮影の段取り、原価や客単価を踏まえた投稿の考え方など、現場を知っているかどうかで、お店の負担と成果は大きく変わります。"),
            ]),
        ]),
        ("h2", "SUMMARY", "まとめ", [
            ("p", "運用代行の費用は、任せる範囲で大きく変わります。「撮影込みか」「何の数字を見るか」「Googleマップまで含むか」の3点を確認すると、金額だけでは見えない違いが分かります。"),
        ]),
    ],
    "guide": {"text": "Fukuyaでは、相談・分析に特化したライトプラン（月額40,000円・税抜、全国オンライン）と、店舗での撮影から投稿まで任せられるスタンダードプラン（月額59,800円・税抜、撮影月1〜2回・投稿週2〜3回）をご用意しています。どちらもInstagramとGoogleマップの分析を含みます。ご契約は原則6か月以上です。まずは無料の店舗デジタル力診断で、どちらが合うか一緒に整理できます。",
              "links": [("/sns.html", "SNS運用代行について", False), CONTACT_LINK]},
    "faq": [
        ("月いくらから頼めますか？", "一般的には、相談やレポート中心なら月数万円から、撮影や投稿まで任せる場合は月10万円前後からが目安です。Fukuyaでは、相談・分析中心のライトプランが月額40,000円（税抜）からです。"),
        ("自分でやるのと頼むのは、どちらが得ですか？", "スタッフに時間と得意な人がいれば、自分でやるのが一番費用はかかりません。一方、営業後に投稿を考える時間が取れない場合や、続けても来店につながっている実感がない場合は、相談だけでも頼むと方向性がはっきりします。"),
        ("契約期間はどのくらいが一般的ですか？", "半年程度の最低契約期間を設けている会社が多いとされています。Instagramは効果が出るまで数か月かかることが多いため、ある程度の期間を前提に考えておくのがおすすめです。"),
    ],
    "sources": [
        {"text": "Web幹事「SNS運用代行会社おすすめ18選を比較！費用相場や失敗しない選び方も解説」（2026年8月21日更新）",
         "url": "https://web-kanji.com/posts/sns-operating-price",
         "name": "SNS運用代行会社おすすめ18選を比較！費用相場や失敗しない選び方も解説", "publisher": "Web幹事", "modified": "2026-08-21"},
        {"text": "STOCK SUN「Instagram運用代行おすすめ23選｜費用相場・選び方を同業者が徹底解説【2026年最新】」（2026年11月11日更新）",
         "url": "https://stock-sun.com/column/instagram-management-agency/",
         "name": "Instagram運用代行おすすめ23選｜費用相場・選び方を同業者が徹底解説【2026年最新】", "publisher": "STOCK SUN", "modified": "2026-11-11"},
    ],
    "related": ["instagram-only.html", "google-maps-4-steps.html"],
})

# ---------------------------------------------------------------- 3本目
ARTICLES.append({
    "seq": 3,
    "slug": "menu-renewal-signs.html",
    "date": "2026-12-02",
    "date_ja": "2026年12月2日",
    "title": "メニュー表を作り直すべき5つのサイン｜注文が増えるメニューの条件 | Fukuya Food & SNS Consulting",
    "description": "値上げを修正テープで直している、写真が暗い、おすすめが分からない——当てはまれば作り直しどきです。カフェに行く前に確かめる情報の1位は「コース・メニュー」（26.5%、SOEL調べ）。作り直しのサインと、注文が増えるメニューの条件を解説します。",
    "h1_text": "メニュー表を作り直すべき5つのサイン｜注文が増えるメニューの条件",
    "h1": ib("メニュー表を", "作り直すべき", "5つのサイン｜") + "<br class=\"hidden md:inline\">" + ib("注文が増える", "メニューの条件"),
    "card_title": "メニュー表を作り直すべき5つのサイン｜注文が増えるメニューの条件",
    "card_title_html": ib("メニュー表を", "作り直すべき", "5つのサイン｜", "注文が増える", "メニューの条件"),
    "lead_first": "メニュー表は、お店に来る前から見られています。",
    # カードの要約(未指定なら lead_first を使う)。記事本文の結論ボックスには影響しない
    "card_summary": "カフェに行く前に確かめる情報の1位は「コース・メニュー」（26.5%）。値上げの手直しや暗い写真など、メニュー表を作り直すべき5つのサインと、注文が増えるメニューの条件を解説します。",
    "lead_rest": "調査では、カフェに行く前に確かめた情報の1位は「コース・メニュー」でした。値上げを手書きで直している、写真が暗い、おすすめが分からない——こうしたサインが2つ以上当てはまったら、作り直しを考えるタイミングです。",
    "body": [
        ("h2", "DATA", ib("メニューは「来店前」から", "見られている"), [
            ("p", "SOEL株式会社の調査（2026年、20〜59歳の400人）では、カフェ・喫茶に行く前に確かめたことの1位は「コース・メニュー」（26.5%）で、「営業時間」（22.8%）、「料理・店内の写真」（21.8%）、「料金・予算」（20.8%）を上回りました。"),
            ("p", "また別の調査では、Instagramで行くお店を決めた人のうち18.3%が、「メニュー表や値段が分かる投稿」を決め手に挙げています。メニュー表は、店内で注文を決めるためだけでなく、お店を選んでもらうための材料にもなっています。"),
            ("note", SOEL_NOTE),
        ]),
        ("h2", "SIGNS", ib("作り直すべき", "5つのサイン"), [
            ("h3s", [
                (ib("① 値上げを修正テープや", "手書きで直している"),
                 "価格を手直ししたメニューは、お客様に「値上げした」という印象だけを残しがちです。価格改定は、見せ方ごと整え直す良い機会です。"),
                (ib("② 料理の写真がない、", "または暗い・小さい"),
                 "Instagramで店を決めた人の決め手で最も多かったのは「お店が載せた料理の写真」（34.3%）でした。写真の印象は、メニュー表でも同じように効きます。"),
                (ib("③ 「おすすめ」がどれか、", "ひと目で分からない"),
                 "すべての料理が同じ大きさで並んでいると、お客様は迷い、結局いつもの無難な一品を選びがちです。売りたい一品が、開いた瞬間に目に入る配置になっているかを見直しましょう。"),
                (ib("④ スタッフが毎回、", "同じ説明をしている"),
                 "「これは何ですか？」と毎回聞かれる料理があるなら、メニューの言葉が足りていません。産地や調理法、量の目安を一行添えるだけで、説明の手間も減り、注文も決まりやすくなります。"),
                (ib("⑤ メニュー表をInstagramや", "Googleマップに載せていない", "（載せても読めない）"),
                 "来店前にメニューを確かめたい人は多いのに、ネット上で見られなかったり、スマホで文字が読めなかったりすると、比較の段階で外れてしまいます。紙のメニューと同じ内容を、スマホでも読める形で載せておきましょう。"),
            ]),
        ]),
        ("h2", "POINT", ib("作り直すときの", "3つのポイント"), [
            ("p", f'作り直す際は、「売りたい一品を最初に目が行く場所に置く」「価格を比べやすく、選びやすく見せる」「食べたくなる理由を一行添える」の3点を意識すると、注文につながるメニューになります。詳しくは<a href="/menu.html" {LINK}>メニュー作成のページ</a>で紹介しています。'),
        ]),
        ("h2", "SUMMARY", "まとめ", [
            ("p", "メニュー表は、店内の注文だけでなく、来店前のお店選びにも使われています。5つのサインのうち2つ以上当てはまったら、作り直しを検討してみてください。作り直したメニューと写真は、InstagramやGoogleマップにもそのまま活用できます。"),
        ]),
    ],
    "guide": {"text": "Fukuyaでは、料理の撮影込みのメニュー作成を35,000円（税抜、A4両面1枚・撮影10品前後が目安）で承っています。撮影した写真は、InstagramやGoogleマップなどお店の販促に自由にお使いいただけます。",
              "links": [("/menu.html", "メニュー作成について", False), CONTACT_LINK]},
    "faq": [
        ("メニュー表は、どのくらいの頻度で作り直すものですか？", "決まった周期はありませんが、価格改定や季節メニューの入れ替え、看板メニューが変わったときが見直しのタイミングです。手直しが増えてきたら、作り直しを考えましょう。"),
        ("写真はスマホで撮ったものでも大丈夫ですか？", "明るさと構図に気をつければ、スマホでも十分な写真は撮れます。ただ、看板メニューのように「選ばれる理由」になる料理は、プロに撮ってもらうと印象が大きく変わります。"),
        ("自分で作るのと、プロに頼むのとでは何が違いますか？", "大きな違いは、写真の質と「どこに何を置くか」という構成です。プロに頼む場合は、デザインだけでなく撮影が料金に含まれているかを確認すると、総額を比べやすくなります。"),
    ],
    "sources": [SRC_SOEL_CAFE, SRC_SOEL_IG_1127],
    "related": ["instagram-only.html", "google-maps-4-steps.html"],
})

# ---------------------------------------------------------------- 4本目
ARTICLES.append({
    "seq": 4,
    "slug": "google-maps-4-steps.html",
    "date": "2026-12-02",
    "date_ja": "2026年12月2日",
    "title": "Googleマップで選ばれる飲食店の「4つの手入れ」｜無料でできるMEO対策 | Fukuya Food & SNS Consulting",
    "description": "Googleマップの検索順位は「関連性・距離・知名度」で決まり、お金で上げることはできません（Google公式）。だからこそ差がつく、飲食店が無料でできる4つの手入れ（情報・口コミ返信・写真・情報の一致）を解説します。",
    "h1_text": "Googleマップで選ばれる飲食店の「4つの手入れ」｜無料でできるMEO対策",
    "h1": ib("Googleマップで", "選ばれる飲食店の", "「4つの手入れ」｜") + "<br class=\"hidden md:inline\">" + ib("無料でできる", "MEO対策"),
    "card_title": "Googleマップで選ばれる飲食店の「4つの手入れ」｜無料でできるMEO対策",
    "card_title_html": ib("Googleマップで", "選ばれる飲食店の", "「4つの手入れ」｜", "無料でできる", "MEO対策"),
    "lead_first": "Googleによると、Googleマップなどの地図の検索結果は「関連性」「距離」「知名度」の3つで決まり、お金を払って順位を上げることはできません。",
    "lead_rest": "つまり、差がつくのは日々の手入れです。情報を埋め切る、口コミに返信する、写真を足す、ほかの媒体と情報をそろえる——この4つは、どれも無料で今日から始められます。",
    "body": [
        ("h2", "RANKING", ib("Googleマップの順位は、", "何で決まる？"), [
            ("p", "Googleのヘルプでは、地図の検索結果の順位は主に次の3つで決まると説明されています。"),
            ("tablen", ("要素", "意味"), [
                ("関連性", "検索された言葉と、お店の情報がどれだけ合っているか"),
                ("距離", "検索した人の場所から、お店までの距離"),
                ("知名度", "お店がどれだけ知られているか（口コミの数や、お店を紹介しているウェブサイトなども関係）"),
            ], "出典：Google ビジネス プロフィール ヘルプをもとに作成"),
            ("p", "距離は変えられませんが、関連性と知名度は、お店の手入れで高めることができます。また同じヘルプには、「Googleでは、ランキングを上げるためのリクエストや金銭の受け取りには一切応じておりません」と明記されています。"),
        ]),
        ("h2", "DATA", ib("Googleマップは、", "来店前の", "「確認の場所」になっている"), [
            ("p", "SOEL株式会社の調査では、Instagramで見つけたお店に行く前に、最後の確認をGoogleマップで行う人が22%いました。カフェ・喫茶の調査では、口コミを見た場所としてGoogleマップ（34.0%）がグルメサイト（36.8%）とほぼ並んでいます。"),
            ("note", SOEL_NOTE),
            ("p", "さらに2026年8月からは、Googleマップに話しかけるように質問できる「マップに相談」が日本でも始まりました。Googleは、この機能がクチコミや場所の情報を分析して答えると説明しています。口コミの中身やお店の情報が、これまで以上に「選ばれる材料」になっていきます。"),
        ]),
        ("h2", "ACTION", ib("選ばれるための", "4つの手入れ"), [
            ("h3s", [
                ("① 情報を埋め切る",
                 "住所・営業時間（祝日や年末年始などの特別営業時間も）・業種に加えて、個室・テラス席・予約可・Wi-Fiなどの「属性」、メニューと価格まで入力しましょう。Googleも、情報が充実して正確なほど表示されやすくなるとしています。臨時休業や営業時間の変更は、その日のうちに反映するのが理想です。"),
                ("② 口コミに返信する",
                 "Googleは、口コミへの返信がフィードバックを大切にしている姿勢を伝えるとしています。毎日でなくても、週に1回まとめて返信すれば十分です。返信の中に、料理名や「記念日」「女子会」などの利用シーンを自然に入れると、お店の特徴が伝わりやすくなります。"),
                (ib("③ 写真・動画を", "定期的に足す"),
                 "料理・店内・外観の写真や短い動画を、月に数回でも追加しましょう。Instagramのために撮った写真や動画を、Googleマップにもそのまま使えば、手間はほとんど増えません。"),
                (ib("④ Instagram・公式サイトと", "情報をそろえる"),
                 "価格・営業時間・定休日が、Googleマップ・Instagram・公式サイト・グルメサイトで食い違っていると、お客様は不安になって来店を見送ります。何かを変えたら、すべての場所を一度に直す習慣をつけましょう。"),
            ]),
        ]),
        ("h2", "CAUTION", "やってはいけないこと", [
            ("p", "「お金を払えば順位を上げます」という営業には注意しましょう。前述のとおり、Googleはお金で順位を上げることには応じていません。また、お客様にお礼を渡して高評価の口コミを書いてもらうことや、自作自演の口コミは、Googleのポリシーで禁止されています。"),
        ]),
        ("h2", "SUMMARY", "まとめ", [
            ("p", "Googleマップの順位は、お金ではなく日々の手入れで決まります。まずは①の「情報を埋め切る」から始めて、②〜④を少しずつ習慣にしていきましょう。"),
        ]),
    ],
    "guide": {"text": "Fukuyaでは、InstagramとGoogleマップをセットで毎月分析し、改善点をご提案しています。相談・分析中心のライトプラン（月額40,000円・税抜）は全国オンラインで対応しています。「うちのGoogleマップ、何から直せばいい？」という段階でも、無料の店舗デジタル力診断で一緒に確認できます。",
              "links": [("/sns.html", "SNS運用代行・MEO対策について", False), CONTACT_LINK]},
    "faq": [
        ("Googleマップの手入れは、自分でもできますか？", "できます。Googleビジネスプロフィールは無料で使え、情報の入力・口コミへの返信・写真の追加は、すべてスマホからでも行えます。"),
        ("口コミには、すべて返信したほうがいいですか？", "できる範囲で返信するのがおすすめです。毎日でなくても、週に1回まとめて返信するだけで、お店の姿勢は十分に伝わります。"),
        ("悪い口コミには、どう返信すればいいですか？", "まずは来店へのお礼を伝え、事実と違う点があっても感情的にならず、改善できることがあれば具体的に書きましょう。その返信は、これから来るお客様も読んでいます。"),
    ],
    "sources": [
        {"text": "Google ビジネス プロフィール ヘルプ「Google のローカル検索結果のランキングを改善するヒント」",
         "url": "https://support.google.com/business/answer/7091?hl=ja",
         "name": "Google のローカル検索結果のランキングを改善するヒント", "publisher": "Google"},
        {"text": "Google Japan ブログ「Google マップの新機能「マップに相談」を日本で提供開始」（2026年8月7日）",
         "url": "https://blog.google/intl/ja-jp/products/connect-communicate/japanese-ask-maps/",
         "name": "Google マップの新機能「マップに相談」を日本で提供開始", "publisher": "Google", "date": "2026-08-07"},
        {"text": "Google マップ ユーザー投稿コンテンツのポリシー「禁止または制限されているコンテンツ」",
         "url": "https://support.google.com/contributionpolicy/answer/7400114?hl=ja",
         "name": "禁止または制限されているコンテンツ", "publisher": "Google"},
        SRC_SOEL_IG_SHORT,
        SRC_SOEL_CAFE,
    ],
    "related": ["instagram-only.html", "sns-agency-cost.html"],
})

# ---------------------------------------------------------------- 5本目
ARTICLES.append({
    "seq": 5,
    "slug": "app-development-cost.html",
    "date": "2026-12-02",
    "date_ja": "2026年12月2日",
    "title": "飲食店のアプリ開発、費用はいくら？既製サービスとオーダーメイドの選び方 | Fukuya Food & SNS Consulting",
    "description": "飲食店のアプリは、クラウド型の既製サービスなら初期0〜10万円・月1万〜5万円、オーダーメイドは初期数十万〜数百万円が目安です。既製サービスで十分なケース、オーダーメイドが向くケースと、依頼前に決めておく3つのことを解説します。",
    "h1_text": "飲食店のアプリ開発、費用はいくら？既製サービスとオーダーメイドの選び方",
    "h1": ib("飲食店のアプリ開発、", "費用はいくら？") + "<br class=\"hidden md:inline\">" + ib("既製サービスと", "オーダーメイドの選び方"),
    "card_title": "飲食店のアプリ開発、費用はいくら？既製サービスとオーダーメイドの選び方",
    "card_title_html": ib("飲食店のアプリ開発、", "費用はいくら？", "既製サービスと", "オーダーメイドの選び方"),
    "lead_first": "飲食店向けのアプリは、クラウド型の既製サービスなら初期0〜10万円・月1万〜5万円程度、一から作るオーダーメイドは初期数十万円〜数百万円が目安です。",
    "lead_rest": "まずは既製サービスで足りるかを確かめ、お店の流れに合わないところだけを作る——これが、費用をかけすぎない順番です。",
    "body": [
        ("h2", "PRICE", ib("開発方法ごとの", "費用の目安"), [
            ("p", "マネーフォワードの飲食店向け記事（2025年9月）では、開発方法ごとの費用が次のように整理されています。"),
            ("tablen", ("開発方法", "初期費用", "月額費用"), [
                ("クラウド（SaaS）型の既製サービス", "0〜10万円程度", "1万〜5万円程度"),
                ("パッケージ開発", "50万〜300万円程度", "数万円〜（保守費用）"),
                ("フルスクラッチ開発（一から作る）", "300万円〜", "数万円〜（保守費用）"),
            ], "出典：マネーフォワード クラウド（2025年9月22日）をもとに作成"),
            # 出典照合(2026-12-02): swooo の記事に「2026年11月更新」の表記は確認できなかったため、日付は記載しない
            ("p", "また、システム開発の情報サイト「swooo」では、在庫・原価などの業務管理システムの目安を、ノーコードで50万〜200万円、一から作る場合で500万〜1,000万円としています。作り方によって、費用は大きく変わります。"),
        ]),
        ("h2", "CASE 01", ib("既製サービスで", "十分なケース"), [
            ("p", "予約台帳・POSレジ・シフト管理など、多くのお店に共通する業務は、既製サービスが充実しています。機能がお店の流れに合っていて、スタッフが無理なく使えるなら、まずは既製サービスを選ぶのが近道です。"),
        ]),
        ("h2", "CASE 02", ib("オーダーメイドが", "向いているケース"), [
            ("p", "次のような場合は、お店に合わせて作るほうが結果的に安くつくことがあります。"),
            ("checks", [
                "紙やExcel、手書きの伝票など、お店独自のやり方が根づいている",
                "既製サービスは機能が多すぎて、結局使われていない",
                "複数のサービスや表計算に、同じ数字を何度も手で入力している",
                "「この作業だけ自動にしたい」という、ピンポイントの困りごとがある",
            ]),
        ]),
        ("h2", "PREPARE", ib("依頼する前に", "決めておく3つのこと"), [
            ("h3s", [
                ("① 誰が、いつ使うか",
                 "営業中にキッチンで片手で使うのか、営業後に事務所で使うのかで、必要な画面や操作はまったく変わります。"),
                (ib("② 今、どんな手順で", "やっているか"),
                 "紙の書式やExcelのファイルなど、今のやり方をそのまま見せるのが一番の近道です。現場の流れに沿って作ることで、スタッフに使ってもらえるアプリになります。"),
                (ib("③ どの作業を、", "どれだけ減らしたいか"),
                 "「納品書の転記をなくしたい」「棚卸の集計を10分で終わらせたい」のように、やめたい作業と目標を決めておくと、必要な機能が絞れて費用も抑えられます。"),
            ]),
        ]),
        ("h2", "EXAMPLE", ib("Fukuyaの", "自社アプリの例"), [
            # 自社アプリの掲載ポリシー(CLAUDE.md)に沿って、モニター提供中である旨を添える
            ("p", "Fukuyaでは、飲食店の現場の困りごとから生まれた自社アプリを、実際の店舗で使いながら改善しています。たとえば「スマ仕入」は、納品書をスマホで撮るだけでAIが読み取り、業者の管理や原価計算までまとめて行えるアプリです。「スマ売上」は、手書きの売上伝票をスマホで撮るだけで、売上の集計や分析までできるようにしています。どちらも、既製サービスでは手が届かなかった「紙と手作業」の部分を置き換えるために作りました（いずれも現在はクライアント店舗向けにモニター提供中で、一般提供は準備中です）。"),
        ]),
        ("h2", "SUMMARY", "まとめ", [
            ("p", "アプリ開発の費用は、作り方と範囲で大きく変わります。まずは既製サービスで足りるかを確かめ、合わない部分だけをオーダーメイドで補うのが、費用をかけすぎないコツです。依頼する前に「誰が・いつ使うか」「今の手順」「減らしたい作業」の3つを整理しておきましょう。"),
        ]),
    ],
    "guide": {"text": "Fukuyaでは、飲食店向けのオーダーメイドアプリ開発を、初期300,000円〜（税抜・個別見積）、月額の運用・保守15,000円〜で承っています。最新のAIを活用した開発体制で、一般的な受託開発より費用を抑えています。全国からオンラインでご依頼いただけます。「こんなことできる？」の段階からご相談ください。",
              "links": [("/app.html", "アプリ開発について", False), CONTACT_LINK]},
    "faq": [
        ("小さな機能ひとつだけでも頼めますか？", "はい。「この作業だけ自動にしたい」というご相談こそ、オーダーメイドが向いています。内容と規模に合わせて個別にお見積りします。"),
        ("既製サービスとオーダーメイド、どちらがいいか分かりません。", "まずは今の作業の流れを伺い、既製サービスで足りるかどうかから一緒に確認します。既製サービスで十分な場合は、そちらをおすすめします。"),
        ("作ったあとに、使いながら直すことはできますか？", "できます。月額の運用・保守で、使いながら見つかった改善点に対応します。"),
    ],
    "sources": [
        {"text": "マネーフォワード クラウド「飲食店のアプリ開発をするには？サービス比較や費用、機能を解説」（2025年9月22日）",
         "url": "https://biz.moneyforward.com/restaurant/basic/2824/",
         "name": "飲食店のアプリ開発をするには？サービス比較や費用、機能を解説", "publisher": "マネーフォワード クラウド", "date": "2025-09-22"},
        {"text": "swooo「業務システム開発の費用相場と発注ガイド【2026年】SaaS・パッケージとの使い分け」",
         "url": "https://swooo.net/dev/nocode/business-application-development/",
         "name": "業務システム開発の費用相場と発注ガイド【2026年】SaaS・パッケージとの使い分け", "publisher": "swooo"},
    ],
    "related": ["sns-agency-cost.html", "instagram-only.html"],
})

BY_SLUG = {a["slug"]: a for a in ARTICLES}


def guide_html(gd):
    links = "".join(f'\n                        <a href="{h}" {GUIDE_CTA if primary else GUIDE_BTN}>{t}</a>' for h, t, primary in gd["links"])
    return f'''
                <aside class="bg-fukuya-warm border border-gray-200 p-6 md:p-8">
                    <p class="label-tag mb-3" style="color:#9a8060">FUKUYA</p>
                    <p class="text-sm md:text-base text-gray-700 font-light leading-relaxed mb-6">{gd["text"]}</p>
                    <div class="flex flex-col sm:flex-row flex-wrap gap-3">{links}
                    </div>
                </aside>'''


def article_body(a):
    b = f'''
                <div class="bg-fukuya-warm border border-gray-200 p-6 md:p-8 mb-14">
                    <p class="label-tag mb-3" style="color:#9a8060">CONCLUSION</p>
                    <p class="text-sm md:text-base text-fukuya-dark leading-relaxed">{a["lead_first"]}{a["lead_rest"]}</p>
                </div>'''
    return b + render_blocks(a["body"]) + guide_html(a["guide"])


def citation_ld(src):
    c = {"@type": "CreativeWork", "name": src["name"], "url": src["url"]}
    if src.get("date"):
        c["datePublished"] = src["date"]
    if src.get("modified"):
        c["dateModified"] = src["modified"]
    c["publisher"] = {"@type": "Organization", "name": src["publisher"]}
    return c


def sources_html(sources):
    lis = "".join(f'''
                    <li>{s["text"]}<br><a href="{s["url"]}" target="_blank" rel="noopener" class="text-fukuya-blue underline break-all hover:text-fukuya-dark transition">{s["url"]}</a></li>''' for s in sources)
    space = " space-y-3" if len(sources) > 1 else ""
    return f'''
                <ul class="text-sm text-gray-600 font-light leading-relaxed list-disc pl-5{space}">{lis}
                </ul>'''


def related_card(a):
    return f'''
                    <a href="/column/{a["slug"]}" class="block bg-white border border-gray-200 p-5 hover:shadow-lg hover:-translate-y-0.5 transition-all group">
                        <p class="label-tag text-gray-400 mb-2"><time datetime="{a["date"]}">{a["date"].replace("-", ".")}</time></p>
                        <h3 class="text-sm md:text-base font-bold text-fukuya-dark leading-snug mb-3">{a["card_title_html"]}</h3>
                        <span class="text-xs font-medium tracking-widest text-fukuya-dark group-hover:text-fukuya-accent transition">記事を読む →</span>
                    </a>'''


def related_html(a):
    if not a.get("related"):
        return ""
    cards = "".join(related_card(BY_SLUG[s]) for s in a["related"])
    return f'''
            <div class="mb-12">{section_head("RELATED", "関連するコラム")}
                <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">{cards}
                </div>
            </div>'''


def build_article(a):
    url = COLUMN_URL + a["slug"]
    crumbs = [("トップ", BASE + "/"), ("コラム", COLUMN_URL), (a["h1_text"], url)]
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": ans}} for q, ans in a["faq"]]}
    cites = [citation_ld(s) for s in a["sources"]]
    article_ld = {
        "@context": "https://schema.org", "@type": "Article",
        "headline": a["h1_text"], "description": a["description"],
        "image": BASE + "/images/ogp.png",
        "datePublished": a["date"], "dateModified": a.get("modified", a["date"]),
        "author": AUTHOR, "publisher": PUBLISHER,
        "mainEntityOfPage": {"@type": "WebPage", "@id": url},
        "inLanguage": "ja",
        "citation": cites[0] if len(cites) == 1 else cites,
    }
    meta = {"file": "column/" + a["slug"], "title": a["title"], "description": a["description"],
            "og_title": a["title"], "og_type": "article", "ld": [article_ld, faq_ld, breadcrumb_ld(crumbs)]}
    body = f'''
    <!-- 記事 -->
    <section class="bg-white" style="padding-top:3rem">
        <div class="container mx-auto px-6 max-w-3xl">
            <article>
                <div class="inline-flex items-center gap-3 mb-5"><span class="gold-line"></span><span class="label-tag text-fukuya-mid tracking-[0.2em]">COLUMN</span></div>
                <h1 class="text-2xl md:text-4xl font-bold text-fukuya-dark mb-6" style="line-height:1.45">{a["h1"]}</h1>
                <p class="text-xs text-gray-400 font-light border-l-2 pl-3 mb-10 leading-relaxed" style="border-color:#9a8060"><span class="inline-block mr-4">公開日：<time datetime="{a["date"]}">{a["date_ja"]}</time></span><span class="inline-block">執筆：寺島 久雄（Fukuya Food &amp; SNS Consulting 代表）</span></p>{article_body(a)}
            </article>
        </div>
    </section>

    <!-- FAQ -->
    <section class="bg-fukuya-warm">
        <div class="container mx-auto px-6 max-w-3xl">
            <div class="text-center mb-10">
                <span class="label-tag text-gray-400 block mb-3">FAQ</span>
                <h2 class="text-2xl md:text-3xl font-bold text-fukuya-dark">よくある質問</h2>
            </div>
            <div>{faq_html(a["faq"])}
            </div>
        </div>
    </section>

    <!-- 出典・関連・著者 -->
    <section class="bg-white">
        <div class="container mx-auto px-6 max-w-3xl">
            <div class="mb-12">{section_head("SOURCE", "出典")}{sources_html(a["sources"])}
            </div>{related_html(a)}
            <div class="bg-fukuya-warm border border-gray-200 p-6 md:p-8 flex flex-col sm:flex-row items-start gap-5">
                <div class="flex-shrink-0 w-20 h-20 border border-gray-200 overflow-hidden bg-white">
                    <img src="/images/profile-avatar.png" alt="代表 寺島久雄のイラスト" class="w-full h-full object-cover" loading="lazy" width="80" height="80">
                </div>
                <div>
                    <p class="label-tag text-fukuya-mid mb-2">ABOUT THE AUTHOR</p>
                    <p class="font-bold text-fukuya-dark">寺島 久雄</p>
                    <p class="text-xs text-gray-500 mb-3">（Fukuya Food &amp; SNS Consulting 代表）</p>
                    <p class="text-sm text-gray-600 font-light leading-relaxed">飲食業界で20年、国内外の店舗で店長・販促責任者を経験。現在も飲食店の現場に立ちながら、飲食店専門のInstagram運用・Googleマップ対策・ホームページ制作を手がける。</p>
                    <a href="/#profile" class="inline-block mt-3 text-xs text-gray-500 underline hover:text-fukuya-dark transition">運営者について詳しく見る</a>
                </div>
            </div>
            <p class="mt-12 text-center"><a href="/column/" class="text-sm text-gray-500 underline hover:text-fukuya-dark transition">← コラム一覧へ戻る</a></p>
        </div>
    </section>'''
    page = (g.head(meta) + page_header()
            + breadcrumb_html([("トップ", "/"), ("コラム", "/column/"), (a["card_title"], None)])
            + body + g.footer())
    return rootify(page)


def article_card(a, heading="h2"):
    """一覧ページ・トップページ共通の記事カード(リンク先はルート相対)"""
    return f'''
                <a href="/column/{a["slug"]}" class="block bg-white border border-gray-200 p-6 md:p-8 hover:shadow-lg hover:-translate-y-0.5 transition-all group">
                    <p class="label-tag text-gray-400 mb-3"><time datetime="{a["date"]}">{a["date"].replace("-", ".")}</time></p>
                    <{heading} class="text-base md:text-lg font-bold text-fukuya-dark leading-snug mb-3">{a["card_title_html"]}</{heading}>
                    <p class="text-sm text-gray-500 font-light leading-relaxed mb-4">{a.get("card_summary", a["lead_first"])}</p>
                    <span class="text-xs font-medium tracking-widest text-fukuya-dark group-hover:text-fukuya-accent transition">記事を読む →</span>
                </a>'''


def newest_first():
    return sorted(ARTICLES, key=lambda x: (x["date"], x["seq"]), reverse=True)


def build_index():
    crumbs = [("トップ", BASE + "/"), ("コラム", COLUMN_URL)]
    meta = {"file": "column/", "title": "飲食店の集客コラム｜Instagram・Googleマップ・ホームページ | Fukuya Food & SNS Consulting",
            "description": "飲食の現場を20年歩いた代表が、Instagram・Googleマップ・ホームページ・メニューの「よくある疑問」に、調査データと現場目線で答えるコラムです。",
            "og_title": "飲食店の集客コラム｜Instagram・Googleマップ・ホームページ | Fukuya Food & SNS Consulting",
            "og_type": "website", "ld": [breadcrumb_ld(crumbs)]}
    cards = "".join(article_card(a) for a in newest_first())
    body = f'''
    <!-- コラム一覧 -->
    <section class="bg-white" style="padding-top:3rem">
        <div class="container mx-auto px-6 max-w-3xl">
            <div class="inline-flex items-center gap-3 mb-5"><span class="gold-line"></span><span class="label-tag text-fukuya-mid tracking-[0.2em]">COLUMN</span></div>
            <h1 class="text-2xl md:text-4xl font-bold text-fukuya-dark mb-5" style="line-height:1.4">飲食店の集客コラム</h1>
            <p class="text-sm md:text-base text-gray-600 font-light leading-relaxed mb-10">{ib("「Instagramだけで大丈夫？」", "「何から手をつければいい？」——")}オーナー様からよくいただく質問に、調査データと現場目線でお答えします。</p>
            <div class="space-y-6">{cards}
            </div>
        </div>
    </section>'''
    page = (g.head(meta) + page_header() + breadcrumb_html([("トップ", "/"), ("コラム", None)]) + body + g.footer())
    return rootify(page)


TOP_START, TOP_END = "<!-- column-latest:start -->", "<!-- column-latest:end -->"


def update_top_page():
    """index.html のコラム欄の「最新記事カード」をマーカー間で差し替える"""
    path = os.path.join(OUT, "index.html")
    s = open(path, encoding="utf-8").read()
    i, j = s.index(TOP_START), s.index(TOP_END)
    card = article_card(newest_first()[0], heading="h3")
    s = s[:i + len(TOP_START)] + card + "\n                " + s[j:]
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)


if __name__ == "__main__":
    os.makedirs(os.path.join(OUT, "column"), exist_ok=True)
    for a in ARTICLES:
        for s in a.get("related", []):
            assert s in BY_SLUG and s != a["slug"], f"関連記事の指定が不正です: {a['slug']} -> {s}"
        out = build_article(a)
        with open(os.path.join(OUT, "column", a["slug"]), "w", encoding="utf-8", newline="\n") as f:
            f.write(out)
        print("column/" + a["slug"], len(out), "bytes")
    out = build_index()
    with open(os.path.join(OUT, "column", "index.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(out)
    print("column/index.html", len(out), "bytes")
    update_top_page()
    print("index.html の最新記事カードを更新:", newest_first()[0]["slug"])
