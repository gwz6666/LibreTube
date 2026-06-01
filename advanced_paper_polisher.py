#!/usr/bin/env python3
"""
高级论文润色指令工具
基于规则的学术写作优化建议系统
"""

import re
from typing import List, Dict, Optional
from dataclasses import dataclass
from enum import Enum


class IssueType(Enum):
    """问题类型枚举"""
    GRAMMAR = "语法"
    STYLE = "风格"
    CLARITY = "清晰度"
    FORMATTING = "格式"
    CITATION = "引用"
    VOCABULARY = "词汇"


@dataclass
class Suggestion:
    """修改建议数据类"""
    issue_type: IssueType
    severity: int  # 1-5, 5 最严重
    original_text: str
    suggestion: str
    explanation: str
    position: tuple  # (line, column)
    category: str


class AdvancedPaperPolisher:
    """高级论文润色器"""
    
    def __init__(self):
        self.suggestions: List[Suggestion] = []
        
        # 学术写作常用弱动词短语
        self.weak_phrases = {
            'make use of': 'use',
            'take into account': 'consider',
            'give rise to': 'cause',
            'come to the conclusion': 'conclude',
            'arrive at the conclusion': 'conclude',
            'conduct an investigation': 'investigate',
            'perform an analysis': 'analyze',
            'carry out experiments': 'experiment',
            'provide a description': 'describe',
            'demonstrate that': 'show that',
        }
        
        # 模糊限定词（应适度使用）
        self.hedging_words = [
            'very', 'really', 'quite', 'rather', 'somewhat',
            'basically', 'essentially', 'actually', 'literally'
        ]
        
        # 主观性词汇（学术写作应避免）
        self.subjective_words = [
            'obviously', 'clearly', 'undoubtedly', 'certainly',
            'perfect', 'terrible', 'amazing', 'horrible',
            'I think', 'I believe', 'in my opinion', 'we feel'
        ]
        
        # 常见拼写混淆
        self.common_confusions = {
            'affect': 'effect (名词) / affect (动词)',
            'effect': 'affect (动词) / effect (名词)',
            'their': 'there / their',
            'there': 'their / there',
            'its': 'it\'s (it is)',
            'it\'s': 'its (所有格)',
            'which': 'that (限制性从句)',
            'that': 'which (非限制性从句)',
        }
    
    def suggest_stronger_verbs(self, text: str) -> List[Suggestion]:
        """建议使用更强的动词"""
        suggestions = []
        lines = text.split('\n')
        
        weak_verb_patterns = {
            r'\bis\s+used\s+to\b': 'utilizes / employs / leverages',
            r'\bhas\s+the\s+ability\s+to\b': 'can',
            r'\bis\s+able\s+to\b': 'can',
            r'\bmakes\s+it\s+possible\s+to\b': 'enables',
            r'\bplays\s+an\s+important\s+role\b': 'is crucial for',
            r'\bis\s+of\s+great\s+importance\b': 'is crucial',
        }
        
        for line_num, line in enumerate(lines, 1):
            for pattern, replacement in weak_verb_patterns.items():
                if re.search(pattern, line, re.IGNORECASE):
                    match = re.search(pattern, line, re.IGNORECASE)
                    suggestions.append(Suggestion(
                        issue_type=IssueType.STYLE,
                        severity=3,
                        original_text=match.group(),
                        suggestion=replacement,
                        explanation="使用更直接、有力的动词表达",
                        position=(line_num, match.start()),
                        category="动词强化"
                    ))
        
        return suggestions
    
    def detect_weak_phrases(self, text: str) -> List[Suggestion]:
        """检测并建议替换弱短语"""
        suggestions = []
        lines = text.split('\n')
        
        for line_num, line in enumerate(lines, 1):
            line_lower = line.lower()
            for weak, strong in self.weak_phrases.items():
                if weak in line_lower:
                    match = re.search(re.escape(weak), line, re.IGNORECASE)
                    if match:
                        suggestions.append(Suggestion(
                            issue_type=IssueType.STYLE,
                            severity=2,
                            original_text=match.group(),
                            suggestion=strong,
                            explanation=f"简化冗长表达，'{weak}' → '{strong}'",
                            position=(line_num, match.start()),
                            category="简洁表达"
                        ))
        
        return suggestions
    
    def flag_hedging_words(self, text: str) -> List[Suggestion]:
        """标记过度使用的模糊限定词"""
        suggestions = []
        lines = text.split('\n')
        
        for line_num, line in enumerate(lines, 1):
            words = re.findall(r'\b\w+\b', line)
            for word in words:
                if word.lower() in self.hedging_words:
                    match = re.search(r'\b' + re.escape(word) + r'\b', line, re.IGNORECASE)
                    if match:
                        suggestions.append(Suggestion(
                            issue_type=IssueType.CLARITY,
                            severity=2,
                            original_text=match.group(),
                            suggestion="考虑删除或使用更精确的描述",
                            explanation=f"'{word}' 可能削弱论点的力度",
                            position=(line_num, match.start()),
                            category="模糊限定"
                        ))
        
        return suggestions
    
    def identify_subjective_language(self, text: str) -> List[Suggestion]:
        """识别主观性语言"""
        suggestions = []
        lines = text.split('\n')
        
        for line_num, line in enumerate(lines, 1):
            for subj_word in self.subjective_words:
                if subj_word.lower() in line.lower():
                    match = re.search(re.escape(subj_word), line, re.IGNORECASE)
                    if match:
                        suggestions.append(Suggestion(
                            issue_type=IssueType.STYLE,
                            severity=4,
                            original_text=match.group(),
                            suggestion="使用客观、中立的表述",
                            explanation=f"学术写作应避免主观性词汇 '{subj_word}'",
                            position=(line_num, match.start()),
                            category="客观性"
                        ))
        
        return suggestions
    
    def check_parallel_structure(self, text: str) -> List[Suggestion]:
        """检查平行结构"""
        suggestions = []
        lines = text.split('\n')
        
        # 检测并列连词前后的结构是否一致
        conjunctions = ['and', 'or', 'but', 'nor', 'yet']
        
        for line_num, line in enumerate(lines, 1):
            for conj in conjunctions:
                pattern = rf'\b(\w+ing)\s+{conj}\s+(\w+ed)\b|\b(\w+ed)\s+{conj}\s+(\w+ing)\b'
                matches = re.finditer(pattern, line, re.IGNORECASE)
                for match in matches:
                    suggestions.append(Suggestion(
                        issue_type=IssueType.GRAMMAR,
                        severity=3,
                        original_text=match.group(),
                        suggestion="保持平行结构（前后动词形式应一致）",
                        explanation="并列结构中动词形式应保持一致",
                        position=(line_num, match.start()),
                        category="平行结构"
                    ))
        
        return suggestions
    
    def analyze_paragraph_coherence(self, text: str) -> List[Suggestion]:
        """分析段落连贯性"""
        suggestions = []
        paragraphs = text.split('\n\n')
        
        transition_words = [
            'however', 'therefore', 'moreover', 'furthermore',
            'consequently', 'nevertheless', 'additionally',
            'in contrast', 'on the other hand', 'similarly'
        ]
        
        for para_num, para in enumerate(paragraphs, 1):
            if para.strip():
                first_sentence = para.split('.')[0].lower()
                has_transition = any(tw in first_sentence for tw in transition_words)
                
                # 检查段落是否有主题句
                words = para.split()
                if len(words) > 5 and not has_transition:
                    # 这里只是简单检查，实际需要更复杂的逻辑
                    pass
        
        return suggestions
    
    def suggest_precise_vocabulary(self, text: str) -> List[Suggestion]:
        """建议使用更精确的词汇"""
        suggestions = []
        lines = text.split('\n')
        
        vague_words = {
            'good': ['effective', 'beneficial', 'advantageous', 'robust'],
            'bad': ['problematic', 'ineffective', 'detrimental', 'suboptimal'],
            'big': ['significant', 'substantial', 'considerable', 'extensive'],
            'small': ['minimal', 'negligible', 'marginal', 'slight'],
            'many': ['numerous', 'multiple', 'abundant', 'extensive'],
            'few': ['limited', 'scarce', 'sparse', 'minimal'],
            'show': ['demonstrate', 'illustrate', 'reveal', 'indicate'],
            'get': ['obtain', 'acquire', 'achieve', 'derive'],
        }
        
        for line_num, line in enumerate(lines, 1):
            words = re.findall(r'\b\w+\b', line)
            for word in words:
                if word.lower() in vague_words:
                    alternatives = vague_words[word.lower()]
                    match = re.search(r'\b' + re.escape(word) + r'\b', line, re.IGNORECASE)
                    if match:
                        suggestions.append(Suggestion(
                            issue_type=IssueType.VOCABULARY,
                            severity=2,
                            original_text=match.group(),
                            suggestion=f"考虑使用：{', '.join(alternatives[:3])}",
                            explanation=f"'{word}' 过于笼统，建议使用更精确的学术词汇",
                            position=(line_num, match.start()),
                            category="词汇精确性"
                        ))
        
        return suggestions
    
    def check_nominalization(self, text: str) -> List[Suggestion]:
        """检查过度名词化"""
        suggestions = []
        lines = text.split('\n')
        
        nominalization_patterns = {
            r'\b(make|perform|conduct)\s+(an?\s+)?(analysis|investigation|examination|study)\b': 
                '直接使用动词形式 (analyze, investigate, examine, study)',
            r'\b(provide|give)\s+(an?\s+)?(description|explanation|discussion)\b':
                '直接使用动词形式 (describe, explain, discuss)',
        }
        
        for line_num, line in enumerate(lines, 1):
            for pattern, suggestion in nominalization_patterns.items():
                if re.search(pattern, line, re.IGNORECASE):
                    match = re.search(pattern, line, re.IGNORECASE)
                    suggestions.append(Suggestion(
                        issue_type=IssueType.STYLE,
                        severity=3,
                        original_text=match.group(),
                        suggestion=suggestion,
                        explanation="避免过度名词化，直接使用动词更简洁",
                        position=(line_num, match.start()),
                        category="名词化"
                    ))
        
        return suggestions
    
    def generate_detailed_report(self, all_suggestions: List[Suggestion]) -> str:
        """生成详细报告"""
        report = []
        report.append("=" * 80)
        report.append("高级论文润色报告")
        report.append("=" * 80)
        
        if not all_suggestions:
            report.append("\n✓ 未发现明显问题")
            return "\n".join(report)
        
        # 按严重程度排序
        sorted_suggestions = sorted(all_suggestions, key=lambda x: x.severity, reverse=True)
        
        # 按类别分组
        by_category: Dict[str, List[Suggestion]] = {}
        for sug in sorted_suggestions:
            if sug.category not in by_category:
                by_category[sug.category] = []
            by_category[sug.category].append(sug)
        
        report.append(f"\n共发现 {len(all_suggestions)} 处可优化的地方")
        report.append(f"最高严重级别：{max(s.severity for s in all_suggestions)}/5")
        
        for category, suggestions in by_category.items():
            report.append(f"\n{'-' * 60}")
            report.append(f"【{category}】({len(suggestions)} 处)")
            report.append('-' * 60)
            
            for i, sug in enumerate(suggestions[:10], 1):  # 每个类别最多显示 10 条
                severity_stars = "★" * sug.severity + "☆" * (5 - sug.severity)
                report.append(f"\n{i}. 第 {sug.position[0]} 行 | 严重度：{severity_stars}")
                report.append(f"   类型：{sug.issue_type.value}")
                report.append(f"   原文：\"{sug.original_text}\"")
                report.append(f"   建议：{sug.suggestion}")
                report.append(f"   说明：{sug.explanation}")
            
            if len(suggestions) > 10:
                report.append(f"\n   ... 还有 {len(suggestions) - 10} 条未显示")
        
        report.append("\n" + "=" * 80)
        report.append("提示：严重度 5=必须修改，4=强烈建议，3=建议，2=可选，1=提示")
        report.append("=" * 80)
        
        return "\n".join(report)


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='高级论文润色工具')
    parser.add_argument('file', help='输入的论文文件 (.txt)')
    parser.add_argument('--output', '-o', help='输出报告文件')
    parser.add_argument('--min-severity', type=int, default=1, choices=[1,2,3,4,5],
                       help='最小严重度阈值 (默认: 1)')
    
    args = parser.parse_args()
    
    with open(args.file, 'r', encoding='utf-8') as f:
        text = f.read()
    
    polisher = AdvancedPaperPolisher()
    
    # 收集所有建议
    all_suggestions = []
    all_suggestions.extend(polisher.suggest_stronger_verbs(text))
    all_suggestions.extend(polisher.detect_weak_phrases(text))
    all_suggestions.extend(polisher.flag_hedging_words(text))
    all_suggestions.extend(polisher.identify_subjective_language(text))
    all_suggestions.extend(polisher.check_parallel_structure(text))
    all_suggestions.extend(polisher.suggest_precise_vocabulary(text))
    all_suggestions.extend(polisher.check_nominalization(text))
    
    # 过滤严重度
    filtered = [s for s in all_suggestions if s.severity >= args.min_severity]
    
    # 生成报告
    report = polisher.generate_detailed_report(filtered)
    
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(report)
        print(f"报告已保存到：{args.output}")
    else:
        print(report)


if __name__ == "__main__":
    main()
