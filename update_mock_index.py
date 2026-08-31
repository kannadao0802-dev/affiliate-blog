import os
import re
import yaml

CATEGORIES = {
    'カメラ': 'camera',
    '釣り具': 'fishing',
    'コスメ': 'cosmetics',
    'ゲーミングデバイス': 'gaming',
    'ゲームソフト': 'game'
}

def extract_image(filepath):
    # マークダウンから最初のimgタグのsrcを抽出する
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
        m = re.search(r'<img\s+[^>]*src="([^"]+)"', content)
        if m:
            return m.group(1)
    return "https://source.unsplash.com/featured/800x400/?tech"

def generate_mock():
    # 記事ごとのモックデータ再生成
    article_content = """---
title: 【テスト記事】API制限中の表示用サンプル
description: これはAPI制限中のためのテスト記事です。明日になれば自動更新が再開されます。
categories: ["テスト"]
tags: ["テスト"]
---

# 記事のタイトル
<img src="https://source.unsplash.com/featured/1000x450/?product" alt="アイキャッチ" class="eyecatch-image">

## 見出し1
<img src="https://source.unsplash.com/featured/800x400/?feature" alt="特徴イメージ" class="feature-image">
テスト記事の本文です。

<div style="text-align: center; margin-top: 30px;">
    <a href="#" class="affiliate-btn">Amazonで価格を見る</a><br>
    <a href="#" class="affiliate-btn" style="background-color: #bf0000;">楽天市場で探す</a>
</div>
"""

    for jp_cat, en_dir in CATEGORIES.items():
        cat_dir = os.path.join('docs', en_dir)
        os.makedirs(cat_dir, exist_ok=True)
        # サンプル記事を2個くらい作る（リスト表示確認用）
        with open(os.path.join(cat_dir, 'sample1.md'), 'w', encoding='utf-8') as f:
            f.write(article_content.replace('?product', f'?{en_dir},1').replace('記事のタイトル', f'{jp_cat}の最新情報1'))
        with open(os.path.join(cat_dir, 'sample2.md'), 'w', encoding='utf-8') as f:
            f.write(article_content.replace('?product', f'?{en_dir},2').replace('記事のタイトル', f'{jp_cat}の最新情報2'))

        # カテゴリページのHTML生成（2カラム、広告、左画像右テキストリスト）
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
        for i in range(1, 3):
            file = f"sample{i}.md"
            img_src = extract_image(os.path.join(cat_dir, file))
            cat_index += f"""      <a href="{file.replace('.md', '.html')}" class="media-list-item">
        <div class="thumbnail"><img src="{img_src}" alt="サムネイル"></div>
        <div class="info">
          <span class="badge badge-{en_dir}">{jp_cat}</span>
          <h3>{jp_cat}の最新情報{i}</h3>
          <p>これはAPI制限中のためのテスト記事です。明日になれば自動更新が再開されます...</p>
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
        with open(os.path.join(cat_dir, 'index.md'), 'w', encoding='utf-8') as f:
            f.write(cat_index)

    # トップページのHTML生成（カルーセル + 2カラムリスト + 広告）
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
    # カルーセル部分の生成
    for jp_cat, en_dir in CATEGORIES.items():
        main_index += f"""  <a href="{en_dir}/sample1.html" class="carousel-item">
    <img src="https://source.unsplash.com/featured/400x300/?{en_dir},product" alt="ピックアップ">
    <div class="title-overlay">【{jp_cat}】最新記事ピックアップ！</div>
  </a>\n"""

    main_index += """</div>

<div class="media-layout">
  <div class="media-main">
    <h2>📌 注目コンテンツ</h2>
    <div class="media-list">
"""
    # 最新リスト部分の生成
    for jp_cat, en_dir in CATEGORIES.items():
        img_src = extract_image(os.path.join('docs', en_dir, 'sample1.md'))
        main_index += f"""      <a href="{en_dir}/sample1.html" class="media-list-item">
        <div class="thumbnail"><img src="{img_src}" alt="サムネイル"></div>
        <div class="info">
          <span class="badge badge-{en_dir}">{jp_cat}</span>
          <h3>{jp_cat}の最新情報1</h3>
          <p>これはAPI制限中のためのテスト記事です。最新のニュースと徹底レビューをお届けします。</p>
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

if __name__ == '__main__':
    generate_mock()