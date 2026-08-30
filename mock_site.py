import os
import yaml

CATEGORIES = {
    'カメラ': 'camera',
    '釣り具': 'fishing',
    'コスメ': 'cosmetics',
    'ゲーミングデバイス': 'gaming',
    'ゲームソフト': 'game'
}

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

nav = [{'全体のトップページ': 'index.md'}]

for jp_cat, en_dir in CATEGORIES.items():
    cat_dir = os.path.join('docs', en_dir)
    os.makedirs(cat_dir, exist_ok=True)
    
    with open(os.path.join(cat_dir, 'sample.md'), 'w', encoding='utf-8') as f:
        f.write(article_content)
        
    index_content = f"""---
title: {jp_cat}の最新情報
hide:
  - navigation
---
# 🌟 {jp_cat}の最新ニュース一覧
<div class="grid cards" style="margin-top: 30px;">
  <ul>
    <li>
      <a href="sample.html">
        <strong>【テスト記事】API制限中の表示用サンプル</strong>
        <p>これはテスト記事です...</p>
      </a>
    </li>
  </ul>
</div>
"""
    with open(os.path.join(cat_dir, 'index.md'), 'w', encoding='utf-8') as f:
        f.write(index_content)
        
    nav.append({jp_cat: [
        {f'{jp_cat}のトップページ': f'{en_dir}/index.md'},
        {'【テスト記事】': f'{en_dir}/sample.md'}
    ]})

main_index = """---
title: トレンドナビゲーターへようこそ！
hide:
  - navigation
---
# 🌟 今話題の最新トレンドをいち早くお届け！
<div class="grid cards" style="margin-top: 30px;">
  <ul>
"""
for jp_cat, en_dir in CATEGORIES.items():
    main_index += f'    <li><a href="{en_dir}/index.html"><strong>【{jp_cat}】の最新情報を見る</strong></a></li>\n'
main_index += '  </ul>\n</div>\n'
with open(os.path.join('docs', 'index.md'), 'w', encoding='utf-8') as f:
    f.write(main_index)

with open('mkdocs.yml', 'r', encoding='utf-8') as f:
    config = yaml.safe_load(f)
config['nav'] = nav
with open('mkdocs.yml', 'w', encoding='utf-8') as f:
    yaml.dump(config, f, allow_unicode=True, sort_keys=False)