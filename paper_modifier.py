#!/usr/bin/env python3
"""
论文修改指令工具集
提供多种论文修改功能：语法检查、格式调整、引用格式化等
"""

import re
import argparse
from typing import List, Dict, Tuple
from dataclasses import dataclass


@dataclass
class ModificationResult:
    """修改结果数据类"""
    original: str
    modified: str
    description: str
    line_number: int


class PaperModifier:
    """论文修改器类"""
    
    def __init__(self):
        self.modifications: List[ModificationResult] = []
    
    def check_passive_voice(self, text: str) -> List[ModificationResult]:
        """检查并标记被动语态"""
        results = []
        passive_patterns = [
            r'\b(is|are|was|were|be|been|being)\s+\w+ed\b',
            r'\b(was|were)\s+\w+en\b',
        ]
        
        lines = text.split('\n')
        for line_num, line in enumerate(lines, 1):
            for pattern in passive_patterns:
                matches = re.finditer(pattern, line, re.IGNORECASE)
                for match in matches:
                    results.append(ModificationResult(
                        original=match.group(),
                        modified="[建议改为主动语态]",
                        description="检测到被动语态，建议改为主动语态以增强可读性",
                        line_number=line_num
                    ))
        return results
    
    def fix_article_usage(self, text: str) -> List[ModificationResult]:
        """检查和修正冠词使用 (a/an/the)"""
        results = []
        lines = text.split('\n')
        
        for line_num, line in enumerate(lines, 1):
            # 检查元音前使用 'a' 而不是 'an'
            vowel_pattern = r'\ba\s+([aeiouAEIOU]\w*)\b'
            matches = re.finditer(vowel_pattern, line)
            for match in matches:
                results.append(ModificationResult(
                    original=match.group(),
                    modified=f"an {match.group(1)}",
                    description="元音前应使用 'an' 而不是 'a'",
                    line_number=line_num
                ))
            
            # 检查特指名词前缺少 'the'
            # 这里简化处理，实际应用中需要更复杂的逻辑
        
        return results
    
    def standardize_abbreviations(self, text: str) -> List[ModificationResult]:
        """标准化缩写格式（首次出现时给出全称）"""
        results = []
        abbreviations = {
            'AI': 'Artificial Intelligence',
            'ML': 'Machine Learning',
            'DL': 'Deep Learning',
            'NN': 'Neural Network',
            'CNN': 'Convolutional Neural Network',
            'RNN': 'Recurrent Neural Network',
            'SOTA': 'State-of-the-Art',
        }
        
        lines = text.split('\n')
        defined_abbrevs = set()
        
        for line_num, line in enumerate(lines, 1):
            for abbrev, full_name in abbreviations.items():
                if abbrev in line and abbrev not in defined_abbrevs:
                    # 检查是否已经有全称定义
                    pattern = rf'{full_name}\s*\({abbrev}\)|{abbrev}\s*\(.*?\)'
                    if not re.search(pattern, line):
                        results.append(ModificationResult(
                            original=abbrev,
                            modified=f"{full_name} ({abbrev})",
                            description=f"首次出现缩写 {abbrev}，建议添加全称",
                            line_number=line_num
                        ))
                        defined_abbrevs.add(abbrev)
        
        return results
    
    def improve_transition_words(self, text: str) -> List[ModificationResult]:
        """建议添加或改进过渡词"""
        results = []
        transition_suggestions = {
            r'^\s*(However),': "考虑使用更具体的过渡词，如 'Nevertheless' 或 'In contrast'",
            r'^\s*(Therefore),': "可以考虑 'Consequently' 或 'Thus'",
            r'^\s*(Moreover),': "可以使用 'Furthermore' 或 'Additionally'",
            r'^\s*(In addition),': "可以替换为 'Furthermore' 以避免重复",
        }
        
        lines = text.split('\n')
        for line_num, line in enumerate(lines, 1):
            for pattern, suggestion in transition_suggestions.items():
                if re.search(pattern, line):
                    results.append(ModificationResult(
                        original=line.strip()[:50],
                        modified=suggestion,
                        description="过渡词优化建议",
                        line_number=line_num
                    ))
        
        return results
    
    def check_citation_format(self, text: str, style: str = "APA") -> List[ModificationResult]:
        """检查引用格式是否符合指定风格"""
        results = []
        lines = text.split('\n')
        
        if style == "APA":
            # APA 格式：(Author, Year)
            citation_pattern = r'\[?\d+\]?'  # IEEE 风格的数字引用
            for line_num, line in enumerate(lines, 1):
                if re.search(citation_pattern, line) and '(' not in line:
                    results.append(ModificationResult(
                        original=line.strip()[:60],
                        modified="应使用 (Author, Year) 格式",
                        description=f"检测到非 APA 格式的引用，请转换为 APA 风格",
                        line_number=line_num
                    ))
        
        elif style == "IEEE":
            # IEEE 格式：[1], [2], [3]
            citation_pattern = r'\([A-Za-z]+,\s*\d{4}\)'  # APA 风格的引用
            for line_num, line in enumerate(lines, 1):
                if re.search(citation_pattern, line):
                    results.append(ModificationResult(
                        original=line.strip()[:60],
                        modified="应使用 [数字] 格式",
                        description=f"检测到非 IEEE 格式的引用，请转换为 IEEE 风格",
                        line_number=line_num
                    ))
        
        return results
    
    def remove_redundant_phrases(self, text: str) -> List[ModificationResult]:
        """识别并建议删除冗余短语"""
        results = []
        redundant_phrases = {
            'in order to': 'to',
            'due to the fact that': 'because',
            'in the event that': 'if',
            'at this point in time': 'now',
            'it is important to note that': '',
            'it should be noted that': '',
            'the fact of the matter is': '',
            'for all intents and purposes': '',
        }
        
        lines = text.split('\n')
        for line_num, line in enumerate(lines, 1):
            line_lower = line.lower()
            for phrase, replacement in redundant_phrases.items():
                if phrase in line_lower:
                    results.append(ModificationResult(
                        original=phrase,
                        modified=replacement if replacement else "[建议删除]",
                        description=f"冗余短语 '{phrase}'，建议简化为 '{replacement}'",
                        line_number=line_num
                    ))
        
        return results
    
    def analyze_sentence_length(self, text: str, max_length: int = 40) -> List[ModificationResult]:
        """分析过长的句子"""
        results = []
        lines = text.split('\n')
        
        for line_num, line in enumerate(lines, 1):
            sentences = re.split(r'[.!?]+', line)
            for sentence in sentences:
                words = sentence.split()
                if len(words) > max_length:
                    results.append(ModificationResult(
                        original=sentence.strip()[:80] + "...",
                        modified=f"[共 {len(words)} 词，建议拆分为多个句子]",
                        description=f"句子过长（{len(words)} 个单词），建议拆分以提高可读性",
                        line_number=line_num
                    ))
        
        return results
    
    def generate_report(self, all_results: Dict[str, List[ModificationResult]]) -> str:
        """生成修改报告"""
        report = []
        report.append("=" * 80)
        report.append("论文修改报告")
        report.append("=" * 80)
        
        total_issues = sum(len(results) for results in all_results.values())
        report.append(f"\n共发现 {total_issues} 处需要修改的地方\n")
        
        for category, results in all_results.items():
            if results:
                report.append(f"\n{'-' * 40}")
                report.append(f"{category} ({len(results)} 处)")
                report.append('-' * 40)
                
                for result in results:
                    report.append(f"\n第 {result.line_number} 行:")
                    report.append(f"  原文：{result.original}")
                    report.append(f"  建议：{result.modified}")
                    report.append(f"  说明：{result.description}")
        
        report.append("\n" + "=" * 80)
        return "\n".join(report)


def main():
    parser = argparse.ArgumentParser(description='论文修改指令工具')
    parser.add_argument('file', help='输入的论文文件 (.txt)')
    parser.add_argument('--output', '-o', help='输出报告文件')
    parser.add_argument('--citation-style', choices=['APA', 'IEEE'], default='APA',
                       help='引用格式风格 (默认: APA)')
    parser.add_argument('--max-sentence-length', type=int, default=40,
                       help='最大句子长度阈值 (默认: 40)')
    
    args = parser.parse_args()
    
    # 读取文件
    with open(args.file, 'r', encoding='utf-8') as f:
        text = f.read()
    
    # 创建修改器实例
    modifier = PaperModifier()
    
    # 执行所有检查
    all_results = {
        "被动语态检查": modifier.check_passive_voice(text),
        "冠词使用检查": modifier.fix_article_usage(text),
        "缩写标准化": modifier.standardize_abbreviations(text),
        "过渡词优化": modifier.improve_transition_words(text),
        f"引用格式检查 ({args.citation_style})": modifier.check_citation_format(text, args.citation_style),
        "冗余短语检查": modifier.remove_redundant_phrases(text),
        "句子长度分析": modifier.analyze_sentence_length(text, args.max_sentence_length),
    }
    
    # 生成报告
    report = modifier.generate_report(all_results)
    
    # 输出报告
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(report)
        print(f"报告已保存到：{args.output}")
    else:
        print(report)


if __name__ == "__main__":
    main()
