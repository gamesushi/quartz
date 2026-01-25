#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成详细的章节概述报告
"""

import re
from pathlib import Path
from collections import defaultdict

def extract_full_content(file_path):
    """提取完整的中文内容"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        if ':::lang zh' not in content:
            return None
        
        parts = content.split(':::lang zh')
        if len(parts) < 2:
            return None
        
        rest = ':::lang zh'.join(parts[1:])
        
        if '\n:::' in rest:
            chinese_part, _ = rest.split('\n:::', 1)
            return chinese_part.strip()
        
        return None
        
    except Exception as e:
        return None

def extract_sections(content):
    """从内容中提取各个部分"""
    if not content:
        return {}
    
    sections = {}
    
    # 提取标题
    title_match = re.search(r'^#\s+(.+?)(?:\s+\([^)]+\))?\s*$', content, re.MULTILINE)
    if title_match:
        sections['title'] = title_match.group(1).strip()
    
    # 提取描述
    desc_match = re.search(r'#\s+描述\s*\n\s*\n(.+?)(?=\n\s*#|$)', content, re.DOTALL)
    if desc_match:
        sections['description'] = desc_match.group(1).strip()
    
    # 提取讨论
    disc_match = re.search(r'#\s+讨论\s*\n\s*\n(.+?)(?=\n\s*#|$)', content, re.DOTALL)
    if disc_match:
        # 限制长度
        disc = disc_match.group(1).strip()
        if len(disc) > 500:
            disc = disc[:500] + '...'
        sections['discussion'] = disc
    
    # 提取游戏范例
    games_match = re.search(r'#\s+游戏范例\s*\n\s*\n(.+?)(?=\n\s*#|!\[\[|$)', content, re.DOTALL)
    if games_match:
        games_text = games_match.group(1).strip()
        # 提取游戏列表
        games = re.findall(r'(?:^|\n)(.+?)\s*-\s*《(.+?)》', games_text, re.MULTILINE)
        if games:
            sections['games'] = games[:5]  # 只显示前5个
    
    return sections

def generate_detailed_report(base_dir, output_file):
    """生成详细报告"""
    md_files = list(Path(base_dir).rglob('*.md'))
    
    # 排除特殊文件
    exclude_patterns = ['润色', 'polish', 'debug', 'log', 'untranslated', 'remaining', '总结报告']
    md_files = [f for f in md_files if not any(p in f.name.lower() for p in exclude_patterns)]
    
    # 按章节组织
    chapters = defaultdict(list)
    
    for md_file in sorted(md_files):
        content = extract_full_content(md_file)
        if not content:
            continue
        
        sections = extract_sections(content)
        if not sections:
            continue
        
        rel_path = md_file.relative_to(base_dir)
        parts = rel_path.parts
        
        # 确定章节
        if len(parts) == 1:
            filename = parts[0]
            if filename.startswith('0'):
                chapter = '前言部分'
            elif filename.startswith('1'):
                chapter = '简介'
            else:
                chapter = '主要章节'
        else:
            chapter = parts[0]
        
        chapters[chapter].append({
            'file': rel_path,
            'sections': sections
        })
    
    # 写入报告
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("# 桌游设计积木 - 详细章节概述\n\n")
        f.write("**生成时间**: 2026-01-24\n\n")
        f.write("本报告提供各章节主要机制的详细说明和游戏示例。\n\n")
        f.write("---\n\n")
        
        # 章节顺序
        chapter_order = [
            '前言部分', '简介',
            'Game Structure', 'Turn Order and Structure', 'Actions',
            'Movement', 'Resolution', 'Area Control', 'Set Collection',
            'Card Mechanisms', 'Worker Placement', 'Auctions',
            'Economics', 'Uncertainty', 'Game End and Victory',
            '主要章节'
        ]
        
        for chapter in chapter_order:
            if chapter not in chapters:
                continue
            
            items = chapters[chapter]
            f.write(f"## {chapter}\n\n")
            
            # 统计
            total_items = len(items)
            items_with_desc = sum(1 for item in items if 'description' in item['sections'])
            items_with_disc = sum(1 for item in items if 'discussion' in item['sections'])
            
            f.write(f"**概览**: 本章节包含 {total_items} 个主题，")
            f.write(f"其中 {items_with_desc} 个有描述，{items_with_disc} 个有详细讨论。\n\n")
            
            # 显示前10个重要项目
            important_items = [item for item in items if 'discussion' in item['sections']][:10]
            
            if important_items:
                f.write("### 重点机制\n\n")
                
                for item in important_items:
                    secs = item['sections']
                    title = secs.get('title', '未命名')
                    
                    f.write(f"#### {title}\n\n")
                    
                    if 'description' in secs:
                        f.write(f"**定义**: {secs['description']}\n\n")
                    
                    if 'discussion' in secs:
                        f.write(f"**说明**: {secs['discussion']}\n\n")
                    
                    if 'games' in secs:
                        f.write("**代表游戏**:\n")
                        for eng_name, cn_name in secs['games']:
                            f.write(f"- {cn_name}\n")
                        f.write("\n")
                    
                    f.write("---\n\n")
            
            # 列出所有机制
            f.write("### 所有机制列表\n\n")
            for item in items:
                title = item['sections'].get('title', '未命名')
                f.write(f"- {title}\n")
            
            f.write(f"\n---\n\n")
    
    print(f"✅ 详细报告已生成: {output_file}")

def main():
    """主函数"""
    base_dir = Path(r'd:\wiki\game')
    output_file = base_dir / '详细章节概述.md'
    
    print("📚 正在生成详细章节概述...\n")
    generate_detailed_report(base_dir, output_file)
    
    print(f"\n📖 报告位置: {output_file}")
    print(f"🎉 完成!")

if __name__ == '__main__':
    main()
