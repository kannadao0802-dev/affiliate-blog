import os
import re

for root, _, files in os.walk('docs'):
    for file in files:
        if file.endswith('.md'):
            filepath = os.path.join(root, file)
            with open(filepath, 'r', encoding='utf-16le', errors='ignore') as f:
                content = f.read()
            # If it's mostly empty or corrupted, try utf-8
            if not 'title:' in content:
                with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                    
            content = re.sub(r'https://source\.unsplash\.com/[^\s"]+', 'https://picsum.photos/1000/450', content)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)

import generate_article_ai
generate_article_ai.create_category_index()
generate_article_ai.create_main_index()