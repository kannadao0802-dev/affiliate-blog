import os
import re
import yaml
import feedparser
import google.generativeai as genai
from datetime import datetime
from duckduckgo_search import DDGS
import time
import urllib.parse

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

def fetch_product_image(query, fallback_category):
    try:
        with DDGS() as ddgs:
            results = ddgs.images(query, max_results=1)
            for r in results:
                if 'image' in r:
                    return r['image']
    except Exception as e:
        print(f"画像検索エラー ({query}): {e}")
    return f"https://placehold.co/1000x450/EEE/31343C?text=Product+Image"

def extract_image(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
        m = re.search(r'<img\s+[^>]*src="([^"]+)"', content)
        if m:
            return m.group(1)
    return "https://placehold.co/800x400/EEE/31343C?text=Feature+Image"

def generate_seo_article(category, item):
    keyword = urllib.parse.quote(item['title'])
    amazon_link = f"https://www.amazon.co.jp/s?k={keyword}&tag={AFFILIATE_TAG}"
    rakuten_link = f"https://search.rakuten.co.jp/search/mall/{keyword}/"
    
    search_query = item['title'].replace('【新製品】', '').replace('の最新情報', '')
    product_image_url = fetch_product_image(search_query, CATEGORIES[category]['dir'])
    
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
4. そのH1の直後に以下の画像タグ（検索取得した公式画像）をそのまま挿入すること。
  <img src="{product_image_url}" alt="{item['title']}" class="eyecatch-image">
5. 構成の指定:
   - 導入
   - 見出し（## や ###）を使い、商品の特徴を3つ程度わかりやすく解説。
   - **重要: 各「##」の見出しの直後に、その見出しの内容に合った画像（Unsplash等）を挿入すること。**
     例: <img src="https://placehold.co/800x400/EEE/31343C?text=Feature+Image" alt="特徴イメージ" class="feature-image">
   - どんな人におすすめか？
   - まとめ
6. 記事の最後に以下のアフィリエイトボタン（HTML）を配置すること。
<div style="text-align: center; margin-top: 30px;">
    <a href="{amazon_link}" class="affiliate-btn" target="_blank" rel="sponsored">Amazonで価格を見る</a><br>
    <a href="{rakuten_link}" class="affiliate-btn" style="background-color: #bf0000;" target="_blank" rel="sponsored">楽天市場で探す</a>
</div>
"""
    return model.generate_content(prompt).text

def update_mkdocs_nav(generated_files):
    yaml_path = 'mkdocs.yml'
    with open(yaml_path, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    nav = [{'全体のトップページ': 'index.md'}]
    
    # 既存の全mdファイルを取得してナビゲーションを構築する
    for jp_cat, info in CATEGORIES.items():
        cat_dir = info['dir']
        cat_nav = [{f'{jp_cat}のトップページ': f'{cat_dir}/index.md'}]
        cat_path = os.path.join('docs', cat_dir)
        if os.path.exists(cat_path):
            files = [f for f in os.listdir(cat_path) if f.endswith('.md') and f != 'index.md']
            # 新しい順にソート（ファイル名がタイムスタンプ前提）
            files.sort(reverse=True)
            for file in files:
                filepath = os.path.join(cat_path, file)
                title = file.replace('.md', '')
                with open(filepath, 'r', encoding='utf-8') as rf:
                    content = rf.read()
                    m = re.search(r'title:\s*"?([^"\n]+)"?', content)
                    if m: title = m.group(1).strip()
                cat_nav.append({title: f'{cat_dir}/{file}'})
        nav.append({jp_cat: cat_nav})
        
    config['nav'] = nav
    with open(yaml_path, 'w', encoding='utf-8') as f:
        yaml.dump(config, f, allow_unicode=True, sort_keys=False)

def create_category_index():
    for jp_cat, info in CATEGORIES.items():
        cat_dir = info['dir']
        cat_path = os.path.join('docs', cat_dir)
        if not os.path.exists(cat_path): continue
        
        files = [f for f in os.listdir(cat_path) if f.endswith('.md') and f != 'index.md']
        files.sort(reverse=True)
        
        cat_index = f"""---
title: {jp_cat}の最新情報
hide:
  - navigation
  - toc
---
<div class="ad-space ad-horizontal">ここにGoogle Adsense等の広告バナーが入ります</div>
<h1>🌟 {jp_cat}の最新ニュース</h1>
<div class="media-layout">
  <div class="media-main">
    <div class="media-list">
"""
        for file in files:
            filepath = os.path.join(cat_path, file)
            img_src = extract_image(filepath)
            title = file
            desc = ""
            with open(filepath, 'r', encoding='utf-8') as rf:
                text = rf.read()
                m_title = re.search(r'title:\s*"?([^"\n]+)"?', text)
                m_desc = re.search(r'description:\s*"?([^"\n]+)"?', text)
                if m_title: title = m_title.group(1).strip()
                if m_desc: desc = m_desc.group(1).strip()
                
            cat_index += f"""      <a href="{file.replace('.md', '.html')}" class="media-list-item">
        <div class="thumbnail"><img src="{img_src}" alt="サムネイル"></div>
        <div class="info">
          <span class="badge badge-{cat_dir}">{jp_cat}</span>
          <h3>{title}</h3>
          <p>{desc[:60]}...</p>
        </div>
      </a>\n"""
        
        cat_index += f"""    </div>
  </div>
  <div class="media-sidebar">
    <div style="text-align: center; margin-bottom: 20px;">
      <!-- A8.net Ad -->
      <a href="https://px.a8.net/svt/ejp?a8mat=4BAITJ+DT4YWI+1SOW+1NL9XT" rel="nofollow">
      <img border="0" width="300" height="250" alt="" src="https://www25.a8.net/svt/bgt?aid=260831431835&wid=001&eno=01&mid=s00000008384010009000&mc=1" style="max-width: 100%; height: auto; border-radius: 4px; box-shadow: 0 4px 8px rgba(0,0,0,0.1);"></a>
      <img border="0" width="1" height="1" src="https://www14.a8.net/0.gif?a8mat=4BAITJ+DT4YWI+1SOW+1NL9XT" alt="">
    </div>
    <div class="ad-space ad-sidebar">関連リンクや<br>別のアフィリエイトバナー</div>
  </div>
</div>
"""
        with open(os.path.join(cat_path, 'index.md'), 'w', encoding='utf-8') as f:
            f.write(cat_index)

def create_main_index():
    main_index = """---
title: トレンドナビゲーターへようこそ！
hide:
  - navigation
  - toc
---
<div class="ad-space ad-horizontal">ここに上部バナー広告が入ります</div>
<h2>🔥 ピックアップタイトル</h2>
<div class="carousel-container">
"""
    # 各カテゴリの最新記事1件をピックアップ
    for jp_cat, info in CATEGORIES.items():
        cat_dir = info['dir']
        cat_path = os.path.join('docs', cat_dir)
        if not os.path.exists(cat_path): continue
        files = [f for f in os.listdir(cat_path) if f.endswith('.md') and f != 'index.md']
        if files:
            files.sort(reverse=True)
            file = files[0]
            img_src = extract_image(os.path.join(cat_path, file))
            title = jp_cat
            with open(os.path.join(cat_path, file), 'r', encoding='utf-8') as rf:
                m_title = re.search(r'title:\s*"?([^"\n]+)"?', rf.read())
                if m_title: title = m_title.group(1).strip()
            
            main_index += f"""  <a href="{cat_dir}/{file.replace('.md', '.html')}" class="carousel-item">
    <img src="{img_src}" alt="ピックアップ">
    <div class="title-overlay">【{jp_cat}】{title[:15]}...</div>
  </a>\n"""

    main_index += """</div>\n<div class="media-layout">\n  <div class="media-main">\n    <h2>📌 注目コンテンツ</h2>\n    <div class="media-list">\n"""
    
    # 注目コンテンツ（全カテゴリの最新記事を列挙）
    for jp_cat, info in CATEGORIES.items():
        cat_dir = info['dir']
        cat_path = os.path.join('docs', cat_dir)
        if not os.path.exists(cat_path): continue
        files = [f for f in os.listdir(cat_path) if f.endswith('.md') and f != 'index.md']
        if files:
            files.sort(reverse=True)
            file = files[0]
            img_src = extract_image(os.path.join(cat_path, file))
            title = jp_cat
            desc = ""
            with open(os.path.join(cat_path, file), 'r', encoding='utf-8') as rf:
                text = rf.read()
                m_title = re.search(r'title:\s*"?([^"\n]+)"?', text)
                m_desc = re.search(r'description:\s*"?([^"\n]+)"?', text)
                if m_title: title = m_title.group(1).strip()
                if m_desc: desc = m_desc.group(1).strip()
                
            main_index += f"""      <a href="{cat_dir}/{file.replace('.md', '.html')}" class="media-list-item">
        <div class="thumbnail"><img src="{img_src}" alt="サムネイル"></div>
        <div class="info">
          <span class="badge badge-{cat_dir}">{jp_cat}</span>
          <h3>{title}</h3>
          <p>{desc[:60]}...</p>
        </div>
      </a>\n"""

    main_index += """    </div>
  </div>
  <div class="media-sidebar">
    <div style="text-align: center; margin-bottom: 20px;">
      <!-- A8.net Ad -->
      <a href="https://px.a8.net/svt/ejp?a8mat=4BAITJ+DT4YWI+1SOW+1NL9XT" rel="nofollow">
      <img border="0" width="300" height="250" alt="" src="https://www25.a8.net/svt/bgt?aid=260831431835&wid=001&eno=01&mid=s00000008384010009000&mc=1" style="max-width: 100%; height: auto; border-radius: 4px; box-shadow: 0 4px 8px rgba(0,0,0,0.1);"></a>
      <img border="0" width="1" height="1" src="https://www14.a8.net/0.gif?a8mat=4BAITJ+DT4YWI+1SOW+1NL9XT" alt="">
    </div>
    <div class="ad-space ad-sidebar">関連リンクや<br>別のアフィリエイトバナー</div>
  </div>
</div>
"""
    with open(os.path.join('docs', 'index.md'), 'w', encoding='utf-8') as f:
        f.write(main_index)

def main():
    news_data = fetch_real_news()
    for category, items in news_data.items():
        if not items: continue
        cat_dir = os.path.join('docs', CATEGORIES[category]['dir'])
        os.makedirs(cat_dir, exist_ok=True)
        item = items[0]
        print(f'Generating {category}...')
        try:
            article_content = generate_seo_article(category, item)
            safe_filename = datetime.now().strftime('%Y%m%d_%H%M%S') + '_latest.md'
            output_path = os.path.join(cat_dir, safe_filename)
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(article_content)
        except Exception as e:
            print(f"Skipping {category} due to error: {e}")
            
    # 全ファイルを走査してインデックス再構築
    create_category_index()
    create_main_index()
    update_mkdocs_nav(None)
    print('Done.')

if __name__ == '__main__':
    main()
