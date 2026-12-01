# -*- coding: utf-8 -*-
"""コラム(/column/)の一覧ページと記事ページを生成する。
ヘッダー・フッター・<head> は gen_service_pages.py の部品を再利用し、
サブディレクトリから参照できるようにリンクをルート相対(/...)へ変換する。
記事を追加するときは ARTICLES にデータを足して `python tools/gen_column.py` を実行する。
FAQPage / Article / BreadcrumbList の JSON-LD は表示と同じデータから生成する。"""
import json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_service_pages as g  # noqa: E402  (部品の再利用のみ。import ではページを書き出さない)

OUT = g.OUT
BASE = g.BASE
COLUMN_URL = BASE + "/column/"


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

# ============================================================ 記事データ
ARTICLES = []

A1_SOURCE_CAPTION = "出典：SOEL株式会社調べ（2026年）"
ARTICLES.append({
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
    "faq": [
        ("ホームページがないと、お客様は来ませんか？", "ホームページがなくても来店はあります。ただし調査では、来店前の最終確認先として最も多いのが公式サイト（32%）でした。まずは無料のGoogleビジネスプロフィールを整え、余裕があれば1ページの公式サイトを用意するのがおすすめです。"),
        ("Googleビジネスプロフィールだけでも効果はありますか？", "あります。最終確認の22%はGoogleマップで行われており、無料で始められます。営業時間・メニューと価格・予約方法をすべて埋めておくことが第一歩です。"),
        ("Instagramの更新はやめてもいいですか？", "おすすめしません。Instagramはお店を見つけてもらう入口です。Instagramで興味を持ってもらい、Instagramの外で安心して確認してもらう、という役割分担で考えるのが効果的です。"),
    ],
    "source": {
        "text": "SOEL株式会社「Instagramと飲食店の情報に関する調査2026」（調査期間：2026年9月29日〜10月1日、全国の20〜59歳 400名、インターネット調査、2026年10月13日発表）",
        "url": "https://prtimes.jp/main/html/rd/p/000000006.000190796.html",
        "name": "Instagramと飲食店の情報に関する調査2026",
        "publisher": "SOEL株式会社",
        "date": "2026-10-13",
    },
})


def article_body(a):
    b = ""
    # 結論ボックス
    b += f'''
                <div class="bg-fukuya-warm border border-gray-200 p-6 md:p-8 mb-14">
                    <p class="label-tag mb-3" style="color:#9a8060">CONCLUSION</p>
                    <p class="text-sm md:text-base text-fukuya-dark leading-relaxed">{a["lead_first"]}{a["lead_rest"]}</p>
                </div>'''
    # 1
    b += '\n                <div class="mb-14">' + section_head("DATA 01", ib("来店前の", "「最後の確認先」は、", "82%がInstagramの外"))
    b += p_("SOEL株式会社が2026年9〜10月に行った調査（20〜59歳の400人、Instagramで飲食店の投稿を見た人が対象）では、Instagramで見つけたお店に行く前に「最後に確認する場所」は次のとおりでした。")
    b += table(("確認先", "割合"), [("お店の公式サイト", "32%"), ("グルメサイト", "28%"), ("Googleマップ", "22%"), ("お店の公式Instagram", "10%")], A1_SOURCE_CAPTION)
    b += p_("Instagramの外で確認する人は、合計で82%。お店のInstagramで最終確認する人は1割にとどまります。お客様は「Instagramで見つけて、ほかの場所で確かめてから行く」という動き方をしているということです。")
    b += "\n                </div>"
    # 2
    b += '\n                <div class="mb-14">' + section_head("DATA 02", ib("情報がInstagramだけの", "お店は、", "見送られている"))
    b += p_("同じ調査では、「情報がInstagramにしかないお店」に出会ったことがある人が69%。そのうち84%が、そのお店への来店を見送った経験があると答えています（回答者全体の58%）。")
    b += '\n                <p class="text-sm font-bold text-fukuya-dark mb-3">見送った理由</p>'
    b += table(("理由", "割合"), [("値段が分からない", "27%"), ("営業時間・定休日が分からない", "23%"), ("情報が古い", "19%"), ("場所が分からない", "17%")], A1_SOURCE_CAPTION)
    b += p_("上位4つで86%。つまり見送りの理由のほとんどは、料理の魅力ではなく「行くために必要な情報が見つからない」ことです。せっかく投稿で興味を持ってもらえても、最後のひと押しで取りこぼしている可能性があります。")
    b += "\n                </div>"
    # 3
    b += '\n                <div class="mb-14">' + section_head("WHY", ib("なぜ、Instagramだけでは", "足りないのか"))
    b += p_("Instagramは、写真や動画でお店の魅力を伝えるのは得意ですが、価格や営業時間のような「確認したい情報」を探すのは得意ではありません。情報が過去の投稿に散らばっていたり、臨時休業のお知らせが流れて見つからなかったりします。お客様は確実な情報を求めて、Googleで店名を検索したり、Googleマップやグルメサイトを開いたりします。そのときに情報が見つからない、または古いと、「やめておこう」となってしまうのです。")
    b += "\n                </div>"
    # 4
    actions = [
        (ib("① Googleマップ", "（Googleビジネスプロフィール）の", "情報を埋め切る"),
         "無料で使えて、最終確認の22%を占める場所です。営業時間・定休日・メニューと価格・予約方法を、すべて入力しておきましょう。臨時休業や営業時間の変更も、その日のうちに反映するのが理想です。"),
        (ib("② Instagramの", "プロフィールとハイライトを", "「確認用」に整える"),
         "プロフィールの1行目に「◯◯駅徒歩◯分｜ジャンル｜予算◯円」と書き、ハイライトに「メニューと価格」「アクセス」「予約」をまとめておくと、投稿をさかのぼらなくても必要な情報にたどり着けます。"),
        (ib("③ 価格・営業時間・定休日を、", "すべての場所でそろえる"),
         "Instagram・Googleマップ・グルメサイト・公式サイトで情報が食い違っていると、お客様は不安になります。「情報が古い」は見送り理由の19%。値上げや営業時間の変更をしたら、すべての場所を一度に直す習慣をつけましょう。"),
        (ib("④ 1ページだけでも、", "公式サイトを用意する"),
         "最後の確認先で最も多かったのは公式サイト（32%）でした。凝ったものでなくても、メニューと価格・営業時間・アクセス・予約方法がまとまった1ページがあるだけで、「ちゃんとしたお店」という安心感につながります。"),
    ]
    b += '\n                <div class="mb-14">' + section_head("ACTION", ib("今日からできる対策", "（お金をかけない順に）"))
    for t, d in actions:
        b += f'''
                <div class="border-l-2 pl-5 mb-8" style="border-color:#c8a97e">
                    <h3 class="text-base md:text-lg font-bold text-fukuya-dark mb-3 leading-snug">{t}</h3>
                    <p class="text-sm md:text-base text-gray-600 font-light leading-relaxed">{d}</p>
                </div>'''
    b += "\n                </div>"
    # 5 まとめ
    b += '\n                <div class="mb-12">' + section_head("SUMMARY", "まとめ")
    b += p_("Instagramは、お店を知ってもらう入口として今も欠かせません。ただ、来店を決めるのはInstagramの外です。「見つけてもらう（Instagram）」と「確かめてもらう（Googleマップ・公式サイト）」をセットで整えることで、投稿の努力を来店につなげることができます。")
    b += "\n                </div>"
    # ご案内ボックス(押し売りにしない)
    b += '''
                <aside class="bg-fukuya-warm border border-gray-200 p-6 md:p-8">
                    <p class="label-tag mb-3" style="color:#9a8060">FUKUYA</p>
                    <p class="text-sm md:text-base text-gray-700 font-light leading-relaxed mb-6">Fukuyaでは、Googleマップの整備を含むInstagram運用のご相談や、1ページの公式サイト（LP）制作を承っています。「うちの場合はどこから直せばいい？」という段階でも、無料の店舗デジタル力診断で一緒に整理できます。</p>
                    <div class="flex flex-col sm:flex-row flex-wrap gap-3">
                        <a href="/sns.html" class="inline-flex items-center justify-center border border-fukuya-dark text-fukuya-dark px-5 py-3 text-xs font-medium tracking-widest hover:bg-fukuya-dark hover:text-white transition-all">SNS運用代行について</a>
                        <a href="/lp.html" class="inline-flex items-center justify-center border border-fukuya-dark text-fukuya-dark px-5 py-3 text-xs font-medium tracking-widest hover:bg-fukuya-dark hover:text-white transition-all">ホームページ（LP）制作について</a>
                        <a href="/#contact" class="inline-flex items-center justify-center bg-fukuya-orange text-white px-5 py-3 text-xs font-medium tracking-widest hover:bg-fukuya-accent transition-all">無料診断を予約する →</a>
                    </div>
                </aside>'''
    return b


def build_article(a):
    url = COLUMN_URL + a["slug"]
    crumbs = [("トップ", BASE + "/"), ("コラム", COLUMN_URL), (a["h1_text"], url)]
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": ans}} for q, ans in a["faq"]]}
    src = a["source"]
    article_ld = {
        "@context": "https://schema.org", "@type": "Article",
        "headline": a["h1_text"], "description": a["description"],
        "image": BASE + "/images/ogp.png",
        "datePublished": a["date"], "dateModified": a["date"],
        "author": AUTHOR, "publisher": PUBLISHER,
        "mainEntityOfPage": {"@type": "WebPage", "@id": url},
        "inLanguage": "ja",
        "citation": {"@type": "CreativeWork", "name": src["name"], "url": src["url"], "datePublished": src["date"],
                     "publisher": {"@type": "Organization", "name": src["publisher"]}},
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

    <!-- 出典・著者 -->
    <section class="bg-white">
        <div class="container mx-auto px-6 max-w-3xl">
            <div class="mb-12">{section_head("SOURCE", "出典")}
                <ul class="text-sm text-gray-600 font-light leading-relaxed list-disc pl-5">
                    <li>{src["text"]}<br><a href="{src["url"]}" target="_blank" rel="noopener" class="text-fukuya-blue underline break-all hover:text-fukuya-dark transition">{src["url"]}</a></li>
                </ul>
            </div>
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
                    <p class="text-sm text-gray-500 font-light leading-relaxed mb-4">{a["lead_first"]}</p>
                    <span class="text-xs font-medium tracking-widest text-fukuya-dark group-hover:text-fukuya-accent transition">記事を読む →</span>
                </a>'''


def build_index():
    crumbs = [("トップ", BASE + "/"), ("コラム", COLUMN_URL)]
    meta = {"file": "column/", "title": "飲食店の集客コラム｜Instagram・Googleマップ・ホームページ | Fukuya Food & SNS Consulting",
            "description": "飲食の現場を20年歩いた代表が、Instagram・Googleマップ・ホームページ・メニューの「よくある疑問」に、調査データと現場目線で答えるコラムです。",
            "og_title": "飲食店の集客コラム｜Instagram・Googleマップ・ホームページ | Fukuya Food & SNS Consulting",
            "og_type": "website", "ld": [breadcrumb_ld(crumbs)]}
    cards = "".join(article_card(a) for a in sorted(ARTICLES, key=lambda x: x["date"], reverse=True))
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


if __name__ == "__main__":
    os.makedirs(os.path.join(OUT, "column"), exist_ok=True)
    for a in ARTICLES:
        out = build_article(a)
        with open(os.path.join(OUT, "column", a["slug"]), "w", encoding="utf-8", newline="\n") as f:
            f.write(out)
        print("column/" + a["slug"], len(out), "bytes")
    out = build_index()
    with open(os.path.join(OUT, "column", "index.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(out)
    print("column/index.html", len(out), "bytes")
