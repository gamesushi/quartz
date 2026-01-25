#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
最终清理和润色
"""

import re
from pathlib import Path

def final_cleanup(text):
    """最终清理"""
    
    # 清理重复词
    text = re.sub(r'但但在', '但在', text)
    text = re.sub(r'这在很大程度上是因为我们', '这是因为我们', text)
    text = re.sub(r'，，', '，', text)
    text = re.sub(r'。。', '。', text)
    text = re.sub(r'　　', '  ', text)  # 统一空格
    
    # 其他微调
    text = re.sub(r'(\w)，而是(\w)', r'\1，而是\2', text)
    
    return text

def process_file(file_path):
    """处理单个文件"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        if ':::lang zh' not in content:
            return False
        
        original_content = content
        cleaned = final_cleanup(content)
        
        if cleaned != original_content:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(cleaned)
            return True
        
        return False
        
    except Exception as e:
        print(f"❌ 错误: {file_path}: {e}")
        return False

def main():
    """主函数"""
    base_dir = Path(r'd:\wiki\game')
    md_files = list(base_dir.rglob('*.md'))
    
    print(f"📚 找到 {len(md_files)} 个MD文件\n")
    
    processed = 0
    for md_file in md_files:
        if process_file(md_file):
            processed += 1
            rel_path = md_file.relative_to(base_dir)
            print(f"✓ 清理: {rel_path}")
    
    print(f"\n{'='*60}")
    print(f"✅ 完成! 最终清理了 {processed} 个文件")
    print(f"{'='*60}")

if __name__ == '__main__':
    main()
