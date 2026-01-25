#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成中文内容总结报告
"""

import re
from pathlib import Path
from collections import defaultdict

class ChapterSummarizer:
    """章节总结器"""
    
    def __init__(self, base_dir):
        self.base_dir = Path(base_dir)
        self.chapters = defaultdict(list)
        
    def extract_chinese_content(self, file_path):
        """提取文件中的中文内容"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 查找中文部分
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
            print(f"❌ 读取错误 {file_path}: {e}")
            return None
    
    def extract_title(self, content):
        """从内容中提取标题"""
        if not content:
            return "未命名"
        
        # 查找第一个标题
        match = re.search(r'^#\s+(.+?)(?:\s+\([^)]+\))?\s*$', content, re.MULTILINE)
        if match:
            return match.group(1).strip()
        
        return "未命名"
    
    def extract_description(self, content):
        """提取描述部分"""
        if not content:
            return ""
        
        # 查找"# 描述"或"# Description"后的内容
        desc_match = re.search(r'#\s+描述\s*\n\s*\n(.+?)(?=\n\s*#|\Z)', content, re.DOTALL)
        if desc_match:
            desc = desc_match.group(1).strip()
            # 限制长度
            if len(desc) > 200:
                desc = desc[:200] + '...'
            return desc
        
        # 如果没有描述部分，返回前200个字符
        lines = [line for line in content.split('\n') if line.strip() and not line.strip().startswith('#') and not line.strip().startswith('![[')]
        if lines:
            text = ' '.join(lines)
            if len(text) > 200:
                text = text[:200] + '...'
            return text
        
        return ""
    
    def categorize_file(self, file_path):
        """将文件归类到章节"""
        rel_path = file_path.relative_to(self.base_dir)
        parts = rel_path.parts
        
        # 确定章节
        if len(parts) == 1:
            # 根目录文件
            filename = parts[0]
            if filename.startswith('0'):
                return '前言部分'
            elif filename.startswith('1'):
                return '简介'
            else:
                return '主要章节'
        else:
            # 子目录文件
            chapter = parts[0]
            return chapter
    
    def scan_all_files(self):
        """扫描所有MD文件"""
        md_files = list(self.base_dir.rglob('*.md'))
        
        # 排除特殊文件
        exclude_patterns = ['润色', 'polish', 'debug', 'log', 'untranslated', 'remaining']
        md_files = [f for f in md_files if not any(p in f.name.lower() for p in exclude_patterns)]
        
        print(f"📚 扫描 {len(md_files)} 个MD文件...\n")
        
        for md_file in sorted(md_files):
            content = self.extract_chinese_content(md_file)
            if content:
                title = self.extract_title(content)
                description = self.extract_description(content)
                chapter = self.categorize_file(md_file)
                
                self.chapters[chapter].append({
                    'file': md_file.relative_to(self.base_dir),
                    'title': title,
                    'description': description,
                    'content_length': len(content)
                })
    
    def generate_report(self, output_file):
        """生成报告"""
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write("# 桌游设计积木 - 中文内容总结报告\n\n")
            f.write(f"**生成时间**: 2026-01-24\n\n")
            f.write("---\n\n")
            
            # 目录
            f.write("## 📑 目录\n\n")
            chapter_order = self.get_chapter_order()
            for i, chapter in enumerate(chapter_order, 1):
                if chapter in self.chapters:
                    f.write(f"{i}. [{chapter}](#{self.make_anchor(chapter)}) ({len(self.chapters[chapter])} 项)\n")
            f.write("\n---\n\n")
            
            # 统计信息
            total_files = sum(len(items) for items in self.chapters.values())
            total_content = sum(item['content_length'] for items in self.chapters.values() for item in items)
            
            f.write("## 📊 统计信息\n\n")
            f.write(f"- **章节总数**: {len(self.chapters)}\n")
            f.write(f"- **文件总数**: {total_files}\n")
            f.write(f"- **总字符数**: {total_content:,}\n\n")
            f.write("---\n\n")
            
            # 各章节详细内容
            for chapter in chapter_order:
                if chapter not in self.chapters:
                    continue
                
                items = self.chapters[chapter]
                f.write(f"## {chapter}\n\n")
                f.write(f"本章节共 {len(items)} 个主题\n\n")
                
                for item in sorted(items, key=lambda x: str(x['file'])):
                    f.write(f"### {item['title']}\n\n")
                    f.write(f"**文件**: `{item['file']}`\n\n")
                    
                    if item['description']:
                        f.write(f"**内容摘要**:\n\n{item['description']}\n\n")
                    
                    f.write("---\n\n")
        
        print(f"✅ 报告已生成: {output_file}")
    
    def get_chapter_order(self):
        """获取章节顺序"""
        # 定义章节顺序
        predefined_order = [
            '前言部分',
            '简介',
            'Game Structure',
            'Turn Order and Structure',
            'Actions',
            'Movement',
            'Resolution',
            'Area Control',
            'Set Collection',
            'Card Mechanisms',
            'Worker Placement',
            'Auctions',
            'Economics',
            'Uncertainty',
            'Game End and Victory',
            '主要章节'
        ]
        
        # 收集所有章节
        all_chapters = set(self.chapters.keys())
        
        # 按预定义顺序排序，未定义的放在最后
        ordered = []
        for chapter in predefined_order:
            if chapter in all_chapters:
                ordered.append(chapter)
                all_chapters.remove(chapter)
        
        # 添加剩余章节
        ordered.extend(sorted(all_chapters))
        
        return ordered
    
    def make_anchor(self, text):
        """生成锚点链接"""
        # 简化版本，移除特殊字符
        anchor = text.lower().replace(' ', '-')
        anchor = re.sub(r'[^\w\-\u4e00-\u9fff]', '', anchor)
        return anchor

def main():
    """主函数"""
    base_dir = Path(r'd:\wiki\game')
    output_file = base_dir / '中文内容总结报告.md'
    
    summarizer = ChapterSummarizer(base_dir)
    summarizer.scan_all_files()
    summarizer.generate_report(output_file)
    
    print(f"\n📖 报告位置: {output_file}")
    print(f"🎉 完成!")

if __name__ == '__main__':
    main()
