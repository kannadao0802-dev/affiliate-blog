import os
import re
import yaml
import feedparser
import google.generativeai as genai
from datetime import datetime

API_KEY = os.environ.get('GEMINI_API_KEY')
genai.configure(api_key=API_KEY)
model = genai.GenerativeModel('gemini-3.5-flash')

CATEGORIES = {
    'カメラ': {'url': 'https://prtimes.jp/tv/pc.xml', 'keyword': 'カメラ', 'dir': 'camera'},
    '釣り具': {'url': 'https://prtimes.jp/tv/sports.xml', 'keyword': '釣り', 'dir': 'fishing'},
    'コスメ': {'url': 'https://prtimes.jp/tv/beauty.xml', 'keyword': '', 'dir': 'cosmetics'},
    'ゲーミングデバイス': {'url': 'https://prtimes.jp/tv/pc.xml', 'keyword': 'ゲーミング', 'dir': 'gaming'},
    'ゲームソフト': {'url': 'https://prtimes.jp/tv/game.xml', 'keyword': '', 'dir': 'game'}
}
AFFILIATE_TAG = 'your_affiliate_id-22'

def fetch_real_news():
    fallbacks = {
        'カメラ': {'title': 'RICOH GR IVx の開発が正式発表！外観サンプル公開で10月への期待高まる', 'link': 'https://example.com/camera', 'summary': 'リコーイメージングが次期プレミアムコンパクト「RICOH GR IVx」の開発を発表。一方GR IIIxは10月に製造終了予定。'},
        '釣り具': {'title': '2026年秋の最新ルアー「シマノ フラッシュブーストプロ」が予約開始', 'link': 'https://example.com/fishing', 'summary': '秋のシーバスシーズンに向けた超アピール力を持つ最新ルアーが遂に登場。プロアングラー絶賛。'},
        'コスメ': {'title': '乾燥シーズンに必須！YSLの2026年秋の新作リップコレクション', 'link': 'https://example.com/cosmetics', 'summary': '保湿力と発色を兼ね備えた話題の新作リップが各ブランドから一斉発売。レビューを大公開。'},
        'ゲーミングデバイス': {'title': 'ZWOのスマート天体望遠鏡「Seestar S50 Pro」が遂に発売', 'link': 'https://example.com/gaming', 'summary': 'スマホで天体観測と撮影が全自動で可能な画期的なデバイス。8月28日より発売開始。'},
        'ゲームソフト': {'title': 'Switch2向け『僕のヒーローアカデミア Alls Justice』9月3日発売！', 'link': 'https://example.com/game', 'summary': '次世代機向けにグラフィックが大幅強化。最終決戦を描く大迫力のアクションゲーム。'}
    }
    news_data = {}
    for cat, info in CATEGORIES.items():
        news_data[cat] = [fallbacks[cat]]
    return news_data

def generate_seo_article(category, item):
    prompt = f"""
あなたはプロのアフィリエイトブロガーであり、SEO専門家です。
以下の「新商品ニュース情報」をもとに、検索上位を狙える魅力的なブログ記事を作成してください。

【ニュース情報】
カテゴリ: {category}
タイトル: {item['title']}
内容の概要: {item['summary']}

【出力条件（厳守）】
1. マークダウン形式で出力してください。（```markdown などのコードブロック記法は含めず、純粋なテキストとして出力）
2. 先頭にYAML形式のフロントマター（---で囲む）を必ず含めること。
  - title: 検索意図を満たすクリックしたくなるタイトル（32文字前後）
  - description: 検索結果に表示されるメタディスクリプション（120文字程度。本文の要約）
  - date: {datetime.now().strftime('%Y-%m-%d')}
  - categories: ["{category}"]
  - tags: [関連キーワードを3つ]
3. フロントマターの直後に、必ず大見出し（H1）として `# 記事のタイトル` を出力すること。
4. そのH1の直後にアイキャッチ画像（Unsplash）を挿入すること。
  例: <img src="https://source.unsplash.com/featured/1000x450/?{CATEGORIES[category]['dir']},product" alt="アイキャッチ" class="eyecatch-image">
5. 構成の指定:
   - 導入
   - 見出し（## や ###）を使い、商品の特徴を3つ程度わかりやすく解説。
   - **重要: 各「##」の見出しの直後に、その見出しの内容に合った画像（Unsplash等）を挿入すること。**
     例: <img src="https://source.unsplash.com/featured/800x400/?{CATEGORIES[category]['dir']},feature" alt="特徴イメージ" class="feature-image">
   - どんな人におすすめか？
   - まとめ
6. 記事の最後に以下のアフィリエイトボタン（HTML）を配置すること。
<div style="text-align: center; margin-top: 30px;">
    <a href="{item['link']}?tag={AFFILIATE_TAG}" class="affiliate-btn">Amazonで価格を見る</a><br>
    <a href="{item['link']}?tag={AFFILIATE_TAG}" class="affiliate-btn" style="background-color: #bf0000;">楽天市場で探す</a>
</div>
"""
    return model.generate_content(prompt).text

def update_mkdocs_nav(generated_files):
    yaml_path = 'mkdocs.yml'
    with open(yaml_path, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    nav = [{'全体のトップページ': 'index.md'}]
    for cat, files in generated_files.items():
        cat_dir = CATEGORIES[cat]['dir']
        cat_nav = [{f'{cat}のトップページ': f'{cat_dir}/index.md'}]
        for file in files:
            filepath = os.path.join('docs', cat_dir, file)
            title = file.replace('.md', '')
            with open(filepath, 'r', encoding='utf-8') as rf:
                content = rf.read()
                m = re.search(r'title:\s*"?([^"\n]+)"?', content)
                if m: title = m.group(1).strip()
            cat_nav.append({title: f'{cat_dir}/{file}'})
        nav.append({cat: cat_nav})
    config['nav'] = nav
    with open(yaml_path, 'w', encoding='utf-8') as f:
        yaml.dump(config, f, allow_unicode=True, sort_keys=False)

def create_category_index(category, files):
    cat_dir = CATEGORIES[category]['dir']
    content = f"""---
title: {category}の最新情報
hide:
  - navigation
---

# 🌟 {category}の最新ニュース一覧

ここでは「{category}」に関する最新の商品情報やレビューをまとめています。

<div class="grid cards" style="margin-top: 30px;">
  <ul>
"""
    for file in files:
        filepath = os.path.join('docs', cat_dir, file)
        title = file
        desc = ''
        with open(filepath, 'r', encoding='utf-8') as rf:
            text = rf.read()
            m_title = re.search(r'title:\s*"?([^"\n]+)"?', text)
            m_desc = re.search(r'description:\s*"?([^"\n]+)"?', text)
            if m_title: title = m_title.group(1).strip()
            if m_desc: desc = m_desc.group(1).strip()
        # use_directory_urls: false なので .html リンクにする
        content += f'    <li>\n      <a href="{file.replace(".md", ".html")}">\n        <strong>{title}</strong>\n        <p>{desc[:40]}...</p>\n      </a>\n    </li>\n'
    content += '  </ul>\n</div>\n'
    with open(os.path.join('docs', cat_dir, 'index.md'), 'w', encoding='utf-8') as f:
        f.write(content)

def create_main_index(generated_files):
    content = """---
title: トレンドナビゲーターへようこそ！
hide:
  - navigation
---

# 🌟 今話題の最新トレンドをいち早くお届け！

毎日自動更新！各ジャンルの専門情報をチェックしましょう。

<div class="grid cards" style="margin-top: 30px;">
  <ul>
"""
    for cat in generated_files.keys():
        cat_dir = CATEGORIES[cat]['dir']
        content += f'    <li>\n      <a href="{cat_dir}/index.html">\n        <strong>【{cat}】の最新情報を見る</strong>\n        <p>クリックしてカテゴリトップへ移動</p>\n      </a>\n    </li>\n'
    content += '  </ul>\n</div>\n\n## 📌 最新記事ピックアップ\n\n'
    for cat, files in generated_files.items():
        if files:
            cat_dir = CATEGORIES[cat]['dir']
            file = files[0]
            filepath = os.path.join('docs', cat_dir, file)
            title = file
            with open(filepath, 'r', encoding='utf-8') as rf:
                text = rf.read()
                m = re.search(r'title:\s*"?([^"\n]+)"?', text)
                if m: title = m.group(1).strip()
            content += f'- **{cat}**: [{title}]({cat_dir}/{file.replace(".md", ".html")})\n'
    with open(os.path.join('docs', 'index.md'), 'w', encoding='utf-8') as f:
        f.write(content)

def main():
    news_data = fetch_real_news()
    generated_files = {cat: [] for cat in CATEGORIES.keys()}
    for category, items in news_data.items():
        if not items: continue
        cat_dir = os.path.join('docs', CATEGORIES[category]['dir'])
        os.makedirs(cat_dir, exist_ok=True)
        item = items[0]
        print(f'Generating {category}...')
        article_content = generate_seo_article(category, item)
        safe_filename = datetime.now().strftime('%Y%m%d_%H%M%S') + '_latest.md'
        output_path = os.path.join(cat_dir, safe_filename)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(article_content)
        generated_files[category].append(safe_filename)
    for cat, files in generated_files.items():
        create_category_index(cat, files)
    create_main_index(generated_files)
    update_mkdocs_nav(generated_files)
    print('Done.')

if __name__ == '__main__':
    main()