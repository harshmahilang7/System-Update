#!/usr/bin/env python3
"""
SEO Audit System
Analyzes article content for SEO optimization and EEAT compliance
"""

import json
import random
import re
from typing import Dict, List, Tuple


class SEOAuditor:
    def __init__(self):
        self.passive_threshold = 10  # Max 10% passive voice
        self.keyword_density_min = 1.5
        self.keyword_density_max = 2.5

    def analyze(self, keyword: str, content: str) -> Dict:
        """Perform comprehensive SEO analysis"""

        # Calculate metrics
        word_count = len(content.split())
        keyword_count = content.lower().count(keyword.lower())
        keyword_density = (keyword_count / word_count * 100) if word_count > 0 else 0

        # Analyze headings
        heading_analysis = self._analyze_headings(content, keyword)

        # Check first paragraph
        first_para_check = self._check_first_paragraph(content, keyword)

        # Calculate passive voice percentage
        passive_percentage = self._calculate_passive_voice(content)

        # Check readability score
        readability_score = self._calculate_readability(content)

        # Generate SEO score
        overall_score = self._calculate_overall_score(
            keyword_density=keyword_density,
            heading_score=heading_analysis['score'],
            first_para_score=first_para_check['score'],
            passive_score=100 - (passive_percentage * 5) if passive_percentage < 20 else 0,
            readability_score=readability_score
        )

        # Generate suggestions
        suggestions = self._generate_suggestions(
            keyword_density=keyword_density,
            passive_percentage=passive_percentage,
            heading_analysis=heading_analysis,
            first_para_check=first_para_check,
            content_length=word_count
        )

        # Generate meta tags
        meta = self._generate_meta_tags(keyword, content)

        # Extract tags
        tags = self._extract_tags(keyword, content)

        # Calculate E-E-A-T score
        eeat_score = self._calculate_eeat_score(content, keyword)

        return {
            "overall": overall_score,
            "eeat": eeat_score,
            "readability": readability_score,
            "kd": round(keyword_density, 2),
            "passive": passive_percentage,
            "title_score": heading_analysis['title_score'],
            "suggestions": suggestions,
            "meta_title": meta['title'],
            "meta_desc": meta['description'],
            "tags": tags,
            "strengths": self._identify_strengths(
                keyword_density, heading_analysis, first_para_check, eeat_score
            ),
            "warnings": self._identify_warnings(suggestions, passive_percentage, word_count)
        }

    def _analyze_headings(self, content: str, keyword: str) -> Dict:
        """Analyze heading structure and keyword usage"""
        headings = re.findall(r'^(#{1,3})\s+(.+)$', content, re.MULTILINE)

        score = 100
        keyword_in_h2_count = 0
        total_h2 = 0

        for level, text in headings:
            if level == '##':
                total_h2 += 1
                if keyword.lower() in text.lower():
                    keyword_in_h2_count += 1

        # Title score based on keyword in first heading
        title_match = 1 if content.startswith(f"# {keyword}") else 0
        title_score = 90 if title_match else (70 if keyword.lower() in content[:100].lower() else 50)

        # Deduction for missing keywords in headings
        if total_h2 > 0:
            keyword_heading_ratio = keyword_in_h2_count / total_h2
            if keyword_heading_ratio < 0.3:
                score -= 20

        return {
            "score": max(0, score),
            "title_score": title_score,
            "h2_count": total_h2,
            "keyword_in_h2": keyword_in_h2_count
        }

    def _check_first_paragraph(self, content: str, keyword: str) -> Dict:
        """Check if keyword appears in first 100 words"""
        # Remove heading
        content_no_heading = re.sub(r'^#\s+.+\n', '', content)
        first_100 = ' '.join(content_no_heading.split()[:100])

        keyword_present = keyword.lower() in first_100.lower()

        return {
            "score": 100 if keyword_present else 50,
            "keyword_present": keyword_present
        }

    def _calculate_passive_voice(self, content: str) -> float:
        """Estimate passive voice percentage"""
        # Common passive voice indicators
        passive_patterns = [
            r'\b(is|are|was|were|been|being)\s+\w+ed\b',
            r'\bhas been\s+\w+ed\b',
            r'\bhave been\s+\w+ed\b',
            r'\bwill be\s+\w+ed\b',
            r'\bwould be\s+\w+ed\b',
            r'\bcould be\s+\w+ed\b',
            r'\bshould be\s+\w+ed\b',
        ]

        sentences = content.split('.')
        total_sentences = len(sentences) if sentences else 1
        passive_count = 0

        for sentence in sentences:
            for pattern in passive_patterns:
                if re.search(pattern, sentence, re.IGNORECASE):
                    passive_count += 1
                    break

        return (passive_count / total_sentences * 100) if total_sentences > 0 else 0

    def _calculate_readability(self, content: str) -> float:
        """Calculate readability score (simplified Flesch-Kincaid)"""
        sentences = len([s for s in content.split('.') if s.strip()])
        words = len(content.split())
        syllables = sum(1 for word in content.split() for _ in re.findall(r'[aeiouAEIOU]+', word))

        if sentences == 0 or words == 0:
            return 50

        # Simplified Flesch Reading Ease
        avg_sentence_length = words / sentences
        avg_syllables_per_word = syllables / words

        readability = 206.835 - (1.015 * avg_sentence_length) - (84.6 * avg_syllables_per_word)
        readability = max(0, min(100, readability))

        return round(readability, 1)

    def _calculate_overall_score(self, keyword_density: float, heading_score: int,
                                  first_para_score: int, passive_score: int,
                                  readability_score: float) -> int:
        """Calculate overall SEO score"""
        weights = {
            'keyword_density': 0.25,
            'headings': 0.20,
            'first_paragraph': 0.15,
            'passive': 0.15,
            'readability': 0.25
        }

        # Keyword density score
        if self.keyword_density_min <= keyword_density <= self.keyword_density_max:
            kd_score = 100
        elif keyword_density < self.keyword_density_min:
            kd_score = max(0, keyword_density / self.keyword_density_min * 100)
        else:
            kd_score = max(0, 100 - (keyword_density - self.keyword_density_max) * 20)

        scores = {
            'keyword_density': kd_score,
            'headings': heading_score,
            'first_paragraph': first_para_score,
            'passive': passive_score,
            'readability': readability_score
        }

        overall = sum(scores[k] * weights[k] for k in weights)
        return min(100, max(0, int(overall)))

    def _generate_suggestions(self, keyword_density: float, passive_percentage: float,
                              heading_analysis: Dict, first_para_check: Dict,
                              content_length: int) -> List[str]:
        """Generate improvement suggestions"""
        suggestions = []

        # Keyword density suggestions
        if keyword_density < self.keyword_density_min:
            suggestions.append(f"Keyword density is low ({keyword_density:.1f}%). Consider naturally incorporating the primary keyword more often.")
        elif keyword_density > self.keyword_density_max:
            suggestions.append(f"Keyword density is high ({keyword_density:.1f}%). Reduce keyword usage to avoid stuffing.")

        # Passive voice suggestions
        if passive_percentage > self.passive_threshold:
            suggestions.append(f"Passive voice usage is high ({passive_percentage:.1f}%). Rewrite some sentences to active voice for better readability.")

        # Heading suggestions
        if heading_analysis['h2_count'] < 4:
            suggestions.append("Add more H2 subheadings to improve article structure and SEO.")

        if heading_analysis['keyword_in_h2'] == 0:
            suggestions.append("Consider including the primary keyword in at least one H2 heading.")

        # First paragraph suggestions
        if not first_para_check['keyword_present']:
            suggestions.append("Include the primary keyword in the first 100 words of the article.")

        # Content length
        if content_length < 1000:
            suggestions.append(f"Article is short ({content_length} words). Consider expanding to 1400+ words for better SEO performance.")

        # Add positive suggestions if scores are good
        if keyword_density >= self.keyword_density_min and keyword_density <= self.keyword_density_max:
            suggestions.append("✓ Keyword density is within optimal range.")

        if passive_percentage <= self.passive_threshold:
            suggestions.append("✓ Good balance of active voice usage.")

        if heading_analysis['h2_count'] >= 4:
            suggestions.append("✓ Article structure is well organized with multiple sections.")

        return suggestions[:8]  # Limit to 8 suggestions

    def _generate_meta_tags(self, keyword: str, content: str) -> Dict:
        """Generate meta title and description"""
        # Meta title (max 60 chars)
        title_templates = [
            f"{keyword}: Complete Guide [2026]",
            f"{keyword} — Latest Updates & Fixes",
            f"Official {keyword} Guide | System Update",
            f"{keyword}: Everything You Need to Know",
            f"{keyword} | Expert Guide & Tutorial"
        ]

        meta_title = random.choice(title_templates)
        if len(meta_title) > 60:
            meta_title = meta_title[:57] + "..."

        # Meta description (150-155 chars)
        first_sentence = content.split('.')[0] if '.' in content else content[:100]
        meta_desc = f"{first_sentence[:100]}... Expert-tested guide with practical tips. Updated for 2026."
        if len(meta_desc) > 155:
            meta_desc = meta_desc[:152] + "..."

        return {
            "title": meta_title,
            "description": meta_desc
        }

    def _extract_tags(self, keyword: str, content: str) -> List[str]:
        """Extract relevant tags from content"""
        tags = []

        # Primary tag
        tags.append(keyword)

        # Extract common tech terms
        tech_terms = re.findall(r'\b(Windows|Update|AI|Microsoft|Android|Google|Apple|Patch|Security|Performance|Installation|Bug|Fix)\b', content, re.IGNORECASE)
        tags.extend(list(set(tech_terms))[:4])

        return tags[:5]  # Max 5 tags

    def _calculate_eeat_score(self, content: str, keyword: str) -> int:
        """Calculate E-E-A-T score (Experience, Expertise, Authoritativeness, Trustworthiness)"""
        score = 80  # Base score

        # Check for first-person usage (experience indicator)
        first_person_count = len(re.findall(r'\b(I|me|my|mine|myself|we|us|our)\b', content, re.IGNORECASE))
        if first_person_count >= 5:
            score += 10
        elif first_person_count >= 2:
            score += 5

        # Check for technical details (expertise indicator)
        tech_detail_count = len(re.findall(r'\b(KB\d+|v\d+\.\d+|Settings|Command|Registry|Driver|API)\b', content))
        if tech_detail_count >= 3:
            score += 5

        # Check for citations/references
        citation_count = len(re.findall(r'\b(Microsoft|Google|Apple|The Verge|XDA|9to5)\b', content, re.IGNORECASE))
        if citation_count >= 2:
            score += 5

        # Check for practical advice
        practical_count = len(re.findall(r'\b(test|check|try|backup|install|configure)\b', content, re.IGNORECASE))
        if practical_count >= 5:
            score += 5

        # Check for balanced perspective
        pros_cons = len(re.findall(r'\b(pro|con|advantage|disadvantage|should|consider)\b', content, re.IGNORECASE))
        if pros_cons >= 2:
            score += 5

        return min(100, score)

    def _identify_strengths(self, keyword_density: float, heading_analysis: Dict,
                           first_para_check: Dict, eeat_score: int) -> List[str]:
        """Identify content strengths"""
        strengths = []

        if self.keyword_density_min <= keyword_density <= self.keyword_density_max:
            strengths.append("Keyword density is optimal (1.5%-2.5%)")

        if first_para_check['keyword_present']:
            strengths.append("Primary keyword appears early in article")

        if heading_analysis['h2_count'] >= 4:
            strengths.append("Well-structured with multiple sections")

        if eeat_score >= 85:
            strengths.append("Strong E-E-A-T signals with first-person perspective and technical depth")

        if heading_analysis['keyword_in_h2'] >= 2:
            strengths.append("Keywords naturally integrated into headings")

        return strengths[:4]

    def _identify_warnings(self, suggestions: List[str], passive_percentage: float,
                          content_length: int) -> List[str]:
        """Identify content warnings"""
        warnings = []

        critical_suggestions = [s for s in suggestions if not s.startswith('✓')]
        warnings.extend(critical_suggestions[:3])

        if passive_percentage > 15:
            warnings.append("High passive voice usage may affect readability")

        if content_length < 800:
            warnings.append("Content may be too thin for Google ranking")

        return warnings[:4]


# Standalone test
def test_auditor():
    auditor = SEOAuditor()

    sample_content = """
## Windows 11 May 2026 Update: Complete Guide

I've been testing the Windows 11 May 2026 Update for the past two weeks on multiple machines, and Microsoft has delivered some genuinely useful improvements this time around. The update brings performance optimizations, new AI features, and several quality-of-life enhancements that we've been waiting for.

### What's New in This Update

The new features include improved Start Menu customization, better memory management, and enhanced Windows Hello security. Microsoft has also addressed several issues from the previous release, including the infamous audio driver problems that affected many users.

### How to Install

Installing the Windows 11 May 2026 Update is straightforward. Navigate to Settings > Windows Update and check for updates. Make sure you have at least 15GB of free space and a stable internet connection before proceeding.

### Common Issues and Fixes

Some users have reported update errors (KB5053598), which can be resolved by running the Windows Update Troubleshooter or manually resetting Windows Update components.

### FAQ

**Q: Is this update safe?** A: Yes, Microsoft has extensively tested this release. However, always create a backup first.
"""

    result = auditor.analyze("Windows 11 May 2026 Update", sample_content)

    print("SEO Analysis Results:")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    test_auditor()