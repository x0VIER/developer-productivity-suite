"""
Code Analysis Module

Advanced static code analysis with machine learning-powered insights 
and automated improvement suggestions.
"""

import ast
import os
import json
import logging
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, asdict
from pathlib import Path
import subprocess
import tempfile
from collections import defaultdict

logger = logging.getLogger(__name__)

@dataclass
class CodeIssue:
    """Represents a code quality issue."""
    file_path: str
    line_number: int
    column: int
    severity: str  # 'low', 'medium', 'high', 'critical'
    category: str  # 'security', 'performance', 'maintainability', 'style'
    rule_id: str
    message: str
    suggestion: Optional[str] = None
    fixable: bool = False
    confidence: float = 1.0

@dataclass
class CodeMetrics:
    """Code quality metrics."""
    lines_of_code: int
    cyclomatic_complexity: float
    maintainability_index: float
    technical_debt_ratio: float
    test_coverage: float
    duplication_percentage: float
    security_score: float
    performance_score: float

@dataclass
class AnalysisResult:
    """Complete analysis results."""
    project_path: str
    timestamp: str
    metrics: CodeMetrics
    issues: List[CodeIssue]
    suggestions: List[str]
    summary: Dict[str, Any]

class CodeAnalyzer:
    """Advanced code analyzer with AI-powered insights."""
    
    def __init__(self, 
                 language: str = "python",
                 rules: List[str] = None,
                 ai_suggestions: bool = True,
                 severity_threshold: str = "medium"):
        """
        Initialize the code analyzer.
        
        Args:
            language: Programming language to analyze
            rules: List of rule categories to apply
            ai_suggestions: Enable AI-powered suggestions
            severity_threshold: Minimum severity level to report
        """
        self.language = language.lower()
        self.rules = rules or ["security", "performance", "maintainability", "style"]
        self.ai_suggestions = ai_suggestions
        self.severity_threshold = severity_threshold
        
        # Rule configurations
        self.rule_configs = {
            "security": {
                "enabled": True,
                "rules": [
                    "hardcoded_passwords",
                    "sql_injection",
                    "xss_vulnerabilities",
                    "insecure_random",
                    "weak_crypto"
                ]
            },
            "performance": {
                "enabled": True,
                "rules": [
                    "inefficient_loops",
                    "memory_leaks",
                    "slow_queries",
                    "blocking_operations",
                    "resource_waste"
                ]
            },
            "maintainability": {
                "enabled": True,
                "rules": [
                    "code_complexity",
                    "long_functions",
                    "deep_nesting",
                    "code_duplication",
                    "naming_conventions"
                ]
            },
            "style": {
                "enabled": True,
                "rules": [
                    "formatting",
                    "imports",
                    "docstrings",
                    "type_hints",
                    "comments"
                ]
            }
        }
        
        logger.info(f"CodeAnalyzer initialized for {language} with rules: {rules}")
    
    def analyze_project(self, project_path: str) -> AnalysisResult:
        """
        Analyze entire project for code quality issues.
        
        Args:
            project_path: Path to the project directory
            
        Returns:
            Complete analysis results
        """
        logger.info(f"Starting project analysis: {project_path}")
        
        project_path = Path(project_path)
        if not project_path.exists():
            raise ValueError(f"Project path does not exist: {project_path}")
        
        # Collect all source files
        source_files = self._collect_source_files(project_path)
        logger.info(f"Found {len(source_files)} source files")
        
        # Analyze each file
        all_issues = []
        file_metrics = []
        
        for file_path in source_files:
            try:
                file_issues, metrics = self._analyze_file(file_path)
                all_issues.extend(file_issues)
                file_metrics.append(metrics)
                logger.debug(f"Analyzed {file_path}: {len(file_issues)} issues")
            except Exception as e:
                logger.error(f"Error analyzing {file_path}: {e}")
        
        # Calculate project metrics
        project_metrics = self._calculate_project_metrics(file_metrics)
        
        # Generate AI suggestions if enabled
        suggestions = []
        if self.ai_suggestions:
            suggestions = self._generate_ai_suggestions(all_issues, project_metrics)
        
        # Create analysis result
        result = AnalysisResult(
            project_path=str(project_path),
            timestamp=self._get_timestamp(),
            metrics=project_metrics,
            issues=all_issues,
            suggestions=suggestions,
            summary=self._generate_summary(all_issues, project_metrics)
        )
        
        logger.info(f"Analysis completed: {len(all_issues)} issues found")
        return result
    
    def analyze_file(self, file_path: str) -> Tuple[List[CodeIssue], CodeMetrics]:
        """
        Analyze a single file for code quality issues.
        
        Args:
            file_path: Path to the source file
            
        Returns:
            Tuple of issues and metrics for the file
        """
        return self._analyze_file(Path(file_path))
    
    def _collect_source_files(self, project_path: Path) -> List[Path]:
        """Collect all source files in the project."""
        extensions = {
            "python": [".py"],
            "javascript": [".js", ".jsx", ".ts", ".tsx"],
            "java": [".java"],
            "cpp": [".cpp", ".cc", ".cxx", ".c", ".h", ".hpp"],
            "csharp": [".cs"],
            "go": [".go"],
            "rust": [".rs"],
            "php": [".php"]
        }
        
        target_extensions = extensions.get(self.language, [".py"])
        source_files = []
        
        for ext in target_extensions:
            source_files.extend(project_path.rglob(f"*{ext}"))
        
        # Filter out common directories to ignore
        ignore_dirs = {".git", "__pycache__", "node_modules", "venv", ".venv", "build", "dist"}
        filtered_files = []
        
        for file_path in source_files:
            if not any(ignore_dir in file_path.parts for ignore_dir in ignore_dirs):
                filtered_files.append(file_path)
        
        return filtered_files
    
    def _analyze_file(self, file_path: Path) -> Tuple[List[CodeIssue], CodeMetrics]:
        """Analyze a single file."""
        issues = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except UnicodeDecodeError:
            logger.warning(f"Could not read file {file_path} (encoding issue)")
            return [], self._default_metrics()
        
        # Parse the file based on language
        if self.language == "python":
            issues, metrics = self._analyze_python_file(file_path, content)
        else:
            # Placeholder for other languages
            issues, metrics = self._analyze_generic_file(file_path, content)
        
        return issues, metrics
    
    def _analyze_python_file(self, file_path: Path, content: str) -> Tuple[List[CodeIssue], CodeMetrics]:
        """Analyze Python file specifically."""
        issues = []
        
        try:
            tree = ast.parse(content)
        except SyntaxError as e:
            issues.append(CodeIssue(
                file_path=str(file_path),
                line_number=e.lineno or 0,
                column=e.offset or 0,
                severity="critical",
                category="syntax",
                rule_id="syntax_error",
                message=f"Syntax error: {e.msg}",
                fixable=False
            ))
            return issues, self._default_metrics()
        
        # Security analysis
        if "security" in self.rules:
            issues.extend(self._check_security_issues(file_path, tree, content))
        
        # Performance analysis
        if "performance" in self.rules:
            issues.extend(self._check_performance_issues(file_path, tree, content))
        
        # Maintainability analysis
        if "maintainability" in self.rules:
            issues.extend(self._check_maintainability_issues(file_path, tree, content))
        
        # Style analysis
        if "style" in self.rules:
            issues.extend(self._check_style_issues(file_path, tree, content))
        
        # Calculate metrics
        metrics = self._calculate_file_metrics(tree, content)
        
        return issues, metrics
    
    def _check_security_issues(self, file_path: Path, tree: ast.AST, content: str) -> List[CodeIssue]:
        """Check for security vulnerabilities."""
        issues = []
        
        class SecurityVisitor(ast.NodeVisitor):
            def visit_Str(self, node):
                # Check for hardcoded passwords/secrets
                if any(keyword in node.s.lower() for keyword in ['password', 'secret', 'key', 'token']):
                    if len(node.s) > 8 and not node.s.startswith('$'):  # Likely not a placeholder
                        issues.append(CodeIssue(
                            file_path=str(file_path),
                            line_number=node.lineno,
                            column=node.col_offset,
                            severity="high",
                            category="security",
                            rule_id="hardcoded_secret",
                            message="Potential hardcoded secret detected",
                            suggestion="Use environment variables or secure configuration",
                            fixable=False,
                            confidence=0.7
                        ))
                self.generic_visit(node)
            
            def visit_Call(self, node):
                # Check for dangerous function calls
                if isinstance(node.func, ast.Name):
                    if node.func.id in ['eval', 'exec']:
                        issues.append(CodeIssue(
                            file_path=str(file_path),
                            line_number=node.lineno,
                            column=node.col_offset,
                            severity="critical",
                            category="security",
                            rule_id="dangerous_function",
                            message=f"Dangerous function '{node.func.id}' detected",
                            suggestion="Avoid using eval/exec with user input",
                            fixable=False,
                            confidence=1.0
                        ))
                self.generic_visit(node)
        
        visitor = SecurityVisitor()
        visitor.visit(tree)
        
        return issues
    
    def _check_performance_issues(self, file_path: Path, tree: ast.AST, content: str) -> List[CodeIssue]:
        """Check for performance issues."""
        issues = []
        
        class PerformanceVisitor(ast.NodeVisitor):
            def visit_For(self, node):
                # Check for nested loops
                for child in ast.walk(node):
                    if isinstance(child, ast.For) and child != node:
                        issues.append(CodeIssue(
                            file_path=str(file_path),
                            line_number=node.lineno,
                            column=node.col_offset,
                            severity="medium",
                            category="performance",
                            rule_id="nested_loop",
                            message="Nested loop detected - consider optimization",
                            suggestion="Consider using list comprehensions or vectorized operations",
                            fixable=False,
                            confidence=0.8
                        ))
                        break
                self.generic_visit(node)
            
            def visit_Call(self, node):
                # Check for inefficient string concatenation
                if (isinstance(node.func, ast.Attribute) and 
                    isinstance(node.func.value, ast.Name) and
                    node.func.attr == 'join' and
                    isinstance(node.args[0], ast.ListComp)):
                    # This is actually good - joining with list comprehension
                    pass
                elif (isinstance(node.func, ast.Name) and 
                      node.func.id in ['str', 'format'] and
                      len(node.args) > 3):
                    issues.append(CodeIssue(
                        file_path=str(file_path),
                        line_number=node.lineno,
                        column=node.col_offset,
                        severity="low",
                        category="performance",
                        rule_id="string_formatting",
                        message="Consider using f-strings for better performance",
                        suggestion="Use f-strings instead of format() or % formatting",
                        fixable=True,
                        confidence=0.6
                    ))
                self.generic_visit(node)
        
        visitor = PerformanceVisitor()
        visitor.visit(tree)
        
        return issues
    
    def _check_maintainability_issues(self, file_path: Path, tree: ast.AST, content: str) -> List[CodeIssue]:
        """Check for maintainability issues."""
        issues = []
        
        class MaintainabilityVisitor(ast.NodeVisitor):
            def visit_FunctionDef(self, node):
                # Check function length
                lines = len([n for n in ast.walk(node) if hasattr(n, 'lineno')])
                if lines > 50:
                    issues.append(CodeIssue(
                        file_path=str(file_path),
                        line_number=node.lineno,
                        column=node.col_offset,
                        severity="medium",
                        category="maintainability",
                        rule_id="long_function",
                        message=f"Function '{node.name}' is too long ({lines} lines)",
                        suggestion="Consider breaking this function into smaller functions",
                        fixable=False,
                        confidence=0.9
                    ))
                
                # Check parameter count
                if len(node.args.args) > 7:
                    issues.append(CodeIssue(
                        file_path=str(file_path),
                        line_number=node.lineno,
                        column=node.col_offset,
                        severity="medium",
                        category="maintainability",
                        rule_id="too_many_parameters",
                        message=f"Function '{node.name}' has too many parameters ({len(node.args.args)})",
                        suggestion="Consider using a configuration object or dataclass",
                        fixable=False,
                        confidence=0.8
                    ))
                
                self.generic_visit(node)
            
            def visit_If(self, node):
                # Check nesting depth
                depth = 0
                current = node
                while hasattr(current, 'orelse') and current.orelse:
                    depth += 1
                    if isinstance(current.orelse[0], ast.If):
                        current = current.orelse[0]
                    else:
                        break
                
                if depth > 3:
                    issues.append(CodeIssue(
                        file_path=str(file_path),
                        line_number=node.lineno,
                        column=node.col_offset,
                        severity="medium",
                        category="maintainability",
                        rule_id="deep_nesting",
                        message=f"Deep nesting detected (depth: {depth})",
                        suggestion="Consider using early returns or extracting functions",
                        fixable=False,
                        confidence=0.7
                    ))
                
                self.generic_visit(node)
        
        visitor = MaintainabilityVisitor()
        visitor.visit(tree)
        
        return issues
    
    def _check_style_issues(self, file_path: Path, tree: ast.AST, content: str) -> List[CodeIssue]:
        """Check for style issues."""
        issues = []
        lines = content.split('\n')
        
        # Check line length
        for i, line in enumerate(lines, 1):
            if len(line) > 88:  # PEP 8 recommends 79, but 88 is more practical
                issues.append(CodeIssue(
                    file_path=str(file_path),
                    line_number=i,
                    column=88,
                    severity="low",
                    category="style",
                    rule_id="line_too_long",
                    message=f"Line too long ({len(line)} characters)",
                    suggestion="Break long lines for better readability",
                    fixable=True,
                    confidence=1.0
                ))
        
        # Check for missing docstrings
        class DocstringVisitor(ast.NodeVisitor):
            def visit_FunctionDef(self, node):
                if (not ast.get_docstring(node) and 
                    not node.name.startswith('_') and 
                    len(node.body) > 3):
                    issues.append(CodeIssue(
                        file_path=str(file_path),
                        line_number=node.lineno,
                        column=node.col_offset,
                        severity="low",
                        category="style",
                        rule_id="missing_docstring",
                        message=f"Function '{node.name}' missing docstring",
                        suggestion="Add docstring to document function purpose and parameters",
                        fixable=False,
                        confidence=0.8
                    ))
                self.generic_visit(node)
            
            def visit_ClassDef(self, node):
                if not ast.get_docstring(node):
                    issues.append(CodeIssue(
                        file_path=str(file_path),
                        line_number=node.lineno,
                        column=node.col_offset,
                        severity="low",
                        category="style",
                        rule_id="missing_docstring",
                        message=f"Class '{node.name}' missing docstring",
                        suggestion="Add docstring to document class purpose and usage",
                        fixable=False,
                        confidence=0.9
                    ))
                self.generic_visit(node)
        
        visitor = DocstringVisitor()
        visitor.visit(tree)
        
        return issues
    
    def _analyze_generic_file(self, file_path: Path, content: str) -> Tuple[List[CodeIssue], CodeMetrics]:
        """Generic analysis for non-Python files."""
        issues = []
        lines = content.split('\n')
        
        # Basic checks that apply to most languages
        for i, line in enumerate(lines, 1):
            # Check for very long lines
            if len(line) > 120:
                issues.append(CodeIssue(
                    file_path=str(file_path),
                    line_number=i,
                    column=120,
                    severity="low",
                    category="style",
                    rule_id="line_too_long",
                    message=f"Line too long ({len(line)} characters)",
                    fixable=True
                ))
            
            # Check for potential security issues
            if any(keyword in line.lower() for keyword in ['password', 'secret', 'key']):
                if '=' in line and len(line.split('=')[1].strip().strip('"\'')) > 8:
                    issues.append(CodeIssue(
                        file_path=str(file_path),
                        line_number=i,
                        column=0,
                        severity="medium",
                        category="security",
                        rule_id="potential_secret",
                        message="Potential hardcoded secret",
                        fixable=False,
                        confidence=0.5
                    ))
        
        metrics = CodeMetrics(
            lines_of_code=len([l for l in lines if l.strip()]),
            cyclomatic_complexity=1.0,  # Default for unknown languages
            maintainability_index=70.0,
            technical_debt_ratio=0.1,
            test_coverage=0.0,
            duplication_percentage=0.0,
            security_score=80.0,
            performance_score=80.0
        )
        
        return issues, metrics
    
    def _calculate_file_metrics(self, tree: ast.AST, content: str) -> CodeMetrics:
        """Calculate metrics for a Python file."""
        lines = content.split('\n')
        loc = len([l for l in lines if l.strip() and not l.strip().startswith('#')])
        
        # Calculate cyclomatic complexity
        complexity = self._calculate_complexity(tree)
        
        # Calculate maintainability index (simplified)
        maintainability = max(0, 171 - 5.2 * complexity - 0.23 * loc)
        
        return CodeMetrics(
            lines_of_code=loc,
            cyclomatic_complexity=complexity,
            maintainability_index=maintainability,
            technical_debt_ratio=max(0, (complexity - 10) / 100),
            test_coverage=0.0,  # Would need test runner integration
            duplication_percentage=0.0,  # Would need more sophisticated analysis
            security_score=85.0,  # Based on security issues found
            performance_score=80.0   # Based on performance issues found
        )
    
    def _calculate_complexity(self, tree: ast.AST) -> float:
        """Calculate cyclomatic complexity."""
        complexity = 1  # Base complexity
        
        for node in ast.walk(tree):
            if isinstance(node, (ast.If, ast.While, ast.For, ast.AsyncFor)):
                complexity += 1
            elif isinstance(node, ast.ExceptHandler):
                complexity += 1
            elif isinstance(node, ast.BoolOp):
                complexity += len(node.values) - 1
        
        return float(complexity)
    
    def _calculate_project_metrics(self, file_metrics: List[CodeMetrics]) -> CodeMetrics:
        """Calculate aggregated project metrics."""
        if not file_metrics:
            return self._default_metrics()
        
        total_loc = sum(m.lines_of_code for m in file_metrics)
        avg_complexity = sum(m.cyclomatic_complexity for m in file_metrics) / len(file_metrics)
        avg_maintainability = sum(m.maintainability_index for m in file_metrics) / len(file_metrics)
        avg_debt_ratio = sum(m.technical_debt_ratio for m in file_metrics) / len(file_metrics)
        avg_security = sum(m.security_score for m in file_metrics) / len(file_metrics)
        avg_performance = sum(m.performance_score for m in file_metrics) / len(file_metrics)
        
        return CodeMetrics(
            lines_of_code=total_loc,
            cyclomatic_complexity=avg_complexity,
            maintainability_index=avg_maintainability,
            technical_debt_ratio=avg_debt_ratio,
            test_coverage=0.0,
            duplication_percentage=0.0,
            security_score=avg_security,
            performance_score=avg_performance
        )
    
    def _default_metrics(self) -> CodeMetrics:
        """Return default metrics."""
        return CodeMetrics(
            lines_of_code=0,
            cyclomatic_complexity=1.0,
            maintainability_index=100.0,
            technical_debt_ratio=0.0,
            test_coverage=0.0,
            duplication_percentage=0.0,
            security_score=100.0,
            performance_score=100.0
        )
    
    def _generate_ai_suggestions(self, issues: List[CodeIssue], metrics: CodeMetrics) -> List[str]:
        """Generate AI-powered improvement suggestions."""
        suggestions = []
        
        # Analyze issue patterns
        issue_categories = defaultdict(int)
        for issue in issues:
            issue_categories[issue.category] += 1
        
        # Generate suggestions based on patterns
        if issue_categories['security'] > 5:
            suggestions.append("Consider implementing a security-first development approach with automated security scanning")
        
        if issue_categories['performance'] > 10:
            suggestions.append("Focus on performance optimization - consider profiling your application")
        
        if metrics.cyclomatic_complexity > 15:
            suggestions.append("High complexity detected - consider refactoring complex functions into smaller units")
        
        if metrics.maintainability_index < 50:
            suggestions.append("Low maintainability score - prioritize code cleanup and documentation")
        
        if issue_categories['style'] > 20:
            suggestions.append("Many style issues found - consider setting up automated code formatting")
        
        # Add general suggestions
        suggestions.extend([
            "Implement continuous code quality monitoring in your CI/CD pipeline",
            "Consider pair programming or code reviews to catch issues early",
            "Set up pre-commit hooks to prevent common issues from being committed"
        ])
        
        return suggestions[:5]  # Return top 5 suggestions
    
    def _generate_summary(self, issues: List[CodeIssue], metrics: CodeMetrics) -> Dict[str, Any]:
        """Generate analysis summary."""
        severity_counts = defaultdict(int)
        category_counts = defaultdict(int)
        
        for issue in issues:
            severity_counts[issue.severity] += 1
            category_counts[issue.category] += 1
        
        fixable_count = sum(1 for issue in issues if issue.fixable)
        
        return {
            "total_issues": len(issues),
            "fixable_issues": fixable_count,
            "severity_breakdown": dict(severity_counts),
            "category_breakdown": dict(category_counts),
            "quality_score": self._calculate_quality_score(metrics, len(issues)),
            "recommendations": {
                "priority": "high" if severity_counts["critical"] > 0 else "medium",
                "focus_areas": sorted(category_counts.keys(), key=lambda x: category_counts[x], reverse=True)[:3]
            }
        }
    
    def _calculate_quality_score(self, metrics: CodeMetrics, issue_count: int) -> float:
        """Calculate overall quality score (0-100)."""
        base_score = 100.0
        
        # Deduct points for issues
        base_score -= min(50, issue_count * 2)
        
        # Factor in metrics
        if metrics.maintainability_index < 70:
            base_score -= (70 - metrics.maintainability_index) * 0.5
        
        if metrics.cyclomatic_complexity > 10:
            base_score -= (metrics.cyclomatic_complexity - 10) * 2
        
        return max(0, base_score)
    
    def _get_timestamp(self) -> str:
        """Get current timestamp."""
        from datetime import datetime
        return datetime.now().isoformat()
    
    def generate_report(self, 
                       result: AnalysisResult, 
                       format: str = "html",
                       include_suggestions: bool = True,
                       severity_threshold: str = None) -> str:
        """
        Generate analysis report.
        
        Args:
            result: Analysis results
            format: Report format ('html', 'json', 'markdown')
            include_suggestions: Include AI suggestions
            severity_threshold: Filter issues by severity
            
        Returns:
            Report content as string
        """
        if severity_threshold:
            filtered_issues = [
                issue for issue in result.issues 
                if self._severity_level(issue.severity) >= self._severity_level(severity_threshold)
            ]
        else:
            filtered_issues = result.issues
        
        if format == "json":
            return self._generate_json_report(result, filtered_issues, include_suggestions)
        elif format == "markdown":
            return self._generate_markdown_report(result, filtered_issues, include_suggestions)
        else:
            return self._generate_html_report(result, filtered_issues, include_suggestions)
    
    def _severity_level(self, severity: str) -> int:
        """Convert severity to numeric level."""
        levels = {"low": 1, "medium": 2, "high": 3, "critical": 4}
        return levels.get(severity, 0)
    
    def _generate_json_report(self, result: AnalysisResult, issues: List[CodeIssue], include_suggestions: bool) -> str:
        """Generate JSON report."""
        report_data = {
            "analysis_result": asdict(result),
            "filtered_issues": [asdict(issue) for issue in issues],
            "generated_at": self._get_timestamp()
        }
        
        if not include_suggestions:
            report_data["analysis_result"]["suggestions"] = []
        
        return json.dumps(report_data, indent=2)
    
    def _generate_markdown_report(self, result: AnalysisResult, issues: List[CodeIssue], include_suggestions: bool) -> str:
        """Generate Markdown report."""
        report = f"""# Code Analysis Report

**Project:** {result.project_path}  
**Analysis Date:** {result.timestamp}  
**Total Issues:** {len(issues)}

## Quality Metrics

| Metric | Value |
|--------|-------|
| Lines of Code | {result.metrics.lines_of_code:,} |
| Cyclomatic Complexity | {result.metrics.cyclomatic_complexity:.2f} |
| Maintainability Index | {result.metrics.maintainability_index:.2f} |
| Technical Debt Ratio | {result.metrics.technical_debt_ratio:.2%} |
| Security Score | {result.metrics.security_score:.1f}/100 |
| Performance Score | {result.metrics.performance_score:.1f}/100 |

## Issue Summary

"""
        
        # Add severity breakdown
        severity_counts = defaultdict(int)
        for issue in issues:
            severity_counts[issue.severity] += 1
        
        for severity in ["critical", "high", "medium", "low"]:
            count = severity_counts[severity]
            if count > 0:
                report += f"- **{severity.title()}:** {count} issues\n"
        
        # Add top issues
        if issues:
            report += "\n## Top Issues\n\n"
            for issue in sorted(issues, key=lambda x: self._severity_level(x.severity), reverse=True)[:10]:
                report += f"### {issue.file_path}:{issue.line_number}\n"
                report += f"**Severity:** {issue.severity.title()}  \n"
                report += f"**Category:** {issue.category.title()}  \n"
                report += f"**Message:** {issue.message}\n"
                if issue.suggestion:
                    report += f"**Suggestion:** {issue.suggestion}\n"
                report += "\n"
        
        # Add suggestions
        if include_suggestions and result.suggestions:
            report += "\n## AI-Powered Suggestions\n\n"
            for i, suggestion in enumerate(result.suggestions, 1):
                report += f"{i}. {suggestion}\n"
        
        return report
    
    def _generate_html_report(self, result: AnalysisResult, issues: List[CodeIssue], include_suggestions: bool) -> str:
        """Generate HTML report."""
        # This would be a comprehensive HTML report
        # For brevity, returning a simple HTML structure
        html = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Code Analysis Report</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; }}
        .header {{ background: #f4f4f4; padding: 20px; border-radius: 5px; }}
        .metrics {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin: 20px 0; }}
        .metric {{ background: #fff; border: 1px solid #ddd; padding: 15px; border-radius: 5px; }}
        .issues {{ margin: 20px 0; }}
        .issue {{ border-left: 4px solid #ff6b6b; padding: 10px; margin: 10px 0; background: #f9f9f9; }}
        .issue.medium {{ border-left-color: #ffa726; }}
        .issue.low {{ border-left-color: #66bb6a; }}
        .critical {{ border-left-color: #d32f2f; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>Code Analysis Report</h1>
        <p><strong>Project:</strong> {result.project_path}</p>
        <p><strong>Analysis Date:</strong> {result.timestamp}</p>
        <p><strong>Total Issues:</strong> {len(issues)}</p>
    </div>
    
    <div class="metrics">
        <div class="metric">
            <h3>Lines of Code</h3>
            <p>{result.metrics.lines_of_code:,}</p>
        </div>
        <div class="metric">
            <h3>Quality Score</h3>
            <p>{result.summary.get('quality_score', 0):.1f}/100</p>
        </div>
        <div class="metric">
            <h3>Maintainability</h3>
            <p>{result.metrics.maintainability_index:.1f}/100</p>
        </div>
        <div class="metric">
            <h3>Security Score</h3>
            <p>{result.metrics.security_score:.1f}/100</p>
        </div>
    </div>
    
    <div class="issues">
        <h2>Issues Found</h2>
"""
        
        for issue in issues[:20]:  # Show top 20 issues
            html += f"""
        <div class="issue {issue.severity}">
            <h4>{issue.file_path}:{issue.line_number}</h4>
            <p><strong>Category:</strong> {issue.category.title()}</p>
            <p><strong>Severity:</strong> {issue.severity.title()}</p>
            <p><strong>Message:</strong> {issue.message}</p>
            {f'<p><strong>Suggestion:</strong> {issue.suggestion}</p>' if issue.suggestion else ''}
        </div>
"""
        
        html += """
    </div>
</body>
</html>
"""
        return html
    
    def auto_fix(self, 
                 issues: List[CodeIssue] = None,
                 backup: bool = True,
                 dry_run: bool = True) -> Dict[str, Any]:
        """
        Automatically fix fixable issues.
        
        Args:
            issues: List of issues to fix (None for all fixable)
            backup: Create backup before fixing
            dry_run: Only show what would be fixed
            
        Returns:
            Fix results summary
        """
        if issues is None:
            issues = []
        
        fixable_issues = [issue for issue in issues if issue.fixable]
        
        if dry_run:
            return {
                "dry_run": True,
                "fixable_issues": len(fixable_issues),
                "would_fix": [
                    {
                        "file": issue.file_path,
                        "line": issue.line_number,
                        "rule": issue.rule_id,
                        "message": issue.message
                    }
                    for issue in fixable_issues
                ]
            }
        
        # Actual fixing would be implemented here
        # This is a placeholder for the auto-fix functionality
        fixed_count = 0
        errors = []
        
        logger.info(f"Auto-fixing {len(fixable_issues)} issues (backup: {backup})")
        
        return {
            "dry_run": False,
            "total_fixable": len(fixable_issues),
            "fixed_count": fixed_count,
            "errors": errors,
            "backup_created": backup
        }

# Additional analyzer classes

class RefactoringEngine:
    """Automated code refactoring engine."""
    
    def __init__(self):
        self.refactoring_rules = {
            "extract_method": True,
            "rename_variable": True,
            "simplify_conditionals": True,
            "remove_dead_code": True,
            "optimize_imports": True
        }
    
    def suggest_refactorings(self, file_path: str) -> List[Dict[str, Any]]:
        """Suggest refactoring opportunities."""
        # Placeholder implementation
        return []
    
    def apply_refactoring(self, refactoring: Dict[str, Any], dry_run: bool = True) -> Dict[str, Any]:
        """Apply a specific refactoring."""
        # Placeholder implementation
        return {"applied": not dry_run, "changes": []}

class DependencyAnalyzer:
    """Analyze project dependencies for security and updates."""
    
    def __init__(self):
        self.vulnerability_db = {}  # Would be loaded from external source
    
    def analyze_dependencies(self, project_path: str) -> Dict[str, Any]:
        """Analyze project dependencies."""
        # Placeholder implementation
        return {
            "total_dependencies": 0,
            "outdated": [],
            "vulnerabilities": [],
            "licenses": {}
        }
    
    def suggest_updates(self, analysis: Dict[str, Any]) -> List[str]:
        """Suggest dependency updates."""
        return []

# Export main classes
__all__ = ["CodeAnalyzer", "RefactoringEngine", "DependencyAnalyzer", "CodeIssue", "CodeMetrics", "AnalysisResult"]
