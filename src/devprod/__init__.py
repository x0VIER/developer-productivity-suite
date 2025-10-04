"""
Developer Productivity Suite

A comprehensive suite of intelligent automation tools, productivity enhancers, 
and development utilities designed to maximize developer efficiency and code quality.

Author: Developer Productivity Community
License: MIT
Version: 3.0.0
"""

__version__ = "3.0.0"
__author__ = "Developer Productivity Community"
__license__ = "MIT"
__email__ = "support@developer-productivity-suite.com"

# Core modules
from .code_analyzer import CodeAnalyzer, RefactoringEngine, DependencyAnalyzer
from .auto_tester import AutoTester, TestGenerator, CoverageAnalyzer
from .deployment import DeploymentAutomator, PipelineManager, EnvironmentManager
from .ai import CodeSuggestionEngine, BugPredictor, DocumentationGenerator
from .integrations import GitIntegration, ProjectManagementIntegration, CommunicationIntegration

# Utilities
from .utils import Logger, ConfigManager, MetricsCollector, ReportGenerator

__all__ = [
    # Core analysis tools
    "CodeAnalyzer",
    "RefactoringEngine", 
    "DependencyAnalyzer",
    
    # Testing automation
    "AutoTester",
    "TestGenerator",
    "CoverageAnalyzer",
    
    # Deployment automation
    "DeploymentAutomator",
    "PipelineManager",
    "EnvironmentManager",
    
    # AI-powered features
    "CodeSuggestionEngine",
    "BugPredictor",
    "DocumentationGenerator",
    
    # Integrations
    "GitIntegration",
    "ProjectManagementIntegration",
    "CommunicationIntegration",
    
    # Utilities
    "Logger",
    "ConfigManager",
    "MetricsCollector",
    "ReportGenerator"
]

# Suite configuration
SUITE_CONFIG = {
    "name": "Developer Productivity Suite",
    "version": __version__,
    "description": "Intelligent automation tools for maximum developer productivity",
    "homepage": "https://developer-productivity-suite.com",
    "repository": "https://github.com/username/developer-productivity-suite",
    "documentation": "https://docs.developer-productivity-suite.com",
    "support": "https://support.developer-productivity-suite.com"
}

# Feature flags
FEATURE_FLAGS = {
    "ai_suggestions": True,
    "predictive_analysis": True,
    "automated_refactoring": True,
    "intelligent_testing": True,
    "smart_deployment": True,
    "advanced_integrations": True,
    "real_time_metrics": True,
    "collaborative_features": True
}

def get_suite_info():
    """Get comprehensive suite information."""
    return {
        "config": SUITE_CONFIG,
        "features": FEATURE_FLAGS,
        "version_info": {
            "version": __version__,
            "author": __author__,
            "license": __license__,
            "email": __email__
        },
        "system_requirements": {
            "python": "3.11+",
            "node": "18.x+",
            "memory": "4GB+",
            "disk": "2GB+",
            "network": "Required for integrations"
        }
    }

def print_banner():
    """Print the Developer Productivity Suite banner."""
    banner = f"""
╔══════════════════════════════════════════════════════════════════════════════╗
║                        DEVELOPER PRODUCTIVITY SUITE                         ║
║                                                                              ║
║  🚀 Supercharge Your Development Workflow                                   ║
║  🤖 AI-Powered Code Analysis & Optimization                                 ║
║  ⚡ Intelligent Automation & Testing                                        ║
║  🔗 Seamless Tool Integration                                               ║
║                                                                              ║
║  Version: {__version__:<10} | License: {__license__:<10} | Python 3.11+              ║
║                                                                              ║
║  Documentation: https://docs.developer-productivity-suite.com               ║
║  Support: {__email__:<30}                    ║
╚══════════════════════════════════════════════════════════════════════════════╝
    """
    print(banner)

def check_system_requirements():
    """Check if system meets minimum requirements."""
    import sys
    import platform
    import psutil
    
    requirements_met = True
    issues = []
    
    # Check Python version
    if sys.version_info < (3, 11):
        requirements_met = False
        issues.append(f"Python 3.11+ required, found {sys.version}")
    
    # Check available memory
    memory_gb = psutil.virtual_memory().total / (1024**3)
    if memory_gb < 4:
        requirements_met = False
        issues.append(f"4GB+ RAM required, found {memory_gb:.1f}GB")
    
    # Check available disk space
    disk_gb = psutil.disk_usage('/').free / (1024**3)
    if disk_gb < 2:
        requirements_met = False
        issues.append(f"2GB+ free disk space required, found {disk_gb:.1f}GB")
    
    return {
        "requirements_met": requirements_met,
        "issues": issues,
        "system_info": {
            "python_version": sys.version,
            "platform": platform.platform(),
            "memory_gb": round(memory_gb, 1),
            "disk_free_gb": round(disk_gb, 1)
        }
    }

# Initialize logging
import logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)
logger.info(f"Developer Productivity Suite v{__version__} initialized")

# Perform system check on import
system_check = check_system_requirements()
if not system_check["requirements_met"]:
    logger.warning("System requirements not fully met:")
    for issue in system_check["issues"]:
        logger.warning(f"  - {issue}")
else:
    logger.info("System requirements check passed")

# Welcome message
def welcome():
    """Display welcome message and quick start guide."""
    print_banner()
    print("\n🎯 Quick Start Guide:")
    print("  1. Initialize your project: devprod init")
    print("  2. Analyze your code: devprod analyze --project ./src")
    print("  3. Generate tests: devprod test generate --coverage 90")
    print("  4. Setup CI/CD: devprod deploy setup --provider github-actions")
    print("  5. Start dashboard: devprod dashboard --port 3000")
    print("\n📚 Documentation: https://docs.developer-productivity-suite.com")
    print("💬 Support: https://support.developer-productivity-suite.com")
    print("🐛 Issues: https://github.com/username/developer-productivity-suite/issues")
    print()

# Productivity metrics tracking
class ProductivityMetrics:
    """Track and analyze productivity metrics."""
    
    def __init__(self):
        self.metrics = {
            "code_analysis_runs": 0,
            "tests_generated": 0,
            "deployments_automated": 0,
            "bugs_prevented": 0,
            "time_saved_hours": 0.0,
            "quality_improvements": 0
        }
    
    def record_metric(self, metric_name: str, value: float = 1.0):
        """Record a productivity metric."""
        if metric_name in self.metrics:
            self.metrics[metric_name] += value
            logger.debug(f"Recorded metric: {metric_name} = {value}")
    
    def get_metrics(self):
        """Get current productivity metrics."""
        return self.metrics.copy()
    
    def generate_report(self):
        """Generate productivity report."""
        total_time_saved = self.metrics["time_saved_hours"]
        total_improvements = sum([
            self.metrics["bugs_prevented"],
            self.metrics["quality_improvements"],
            self.metrics["tests_generated"] // 10  # Normalize test count
        ])
        
        return {
            "summary": {
                "total_time_saved_hours": total_time_saved,
                "total_improvements": total_improvements,
                "productivity_score": min(100, total_improvements * 2)
            },
            "detailed_metrics": self.metrics,
            "recommendations": self._generate_recommendations()
        }
    
    def _generate_recommendations(self):
        """Generate productivity improvement recommendations."""
        recommendations = []
        
        if self.metrics["code_analysis_runs"] < 10:
            recommendations.append("Run code analysis more frequently for better quality insights")
        
        if self.metrics["tests_generated"] < 50:
            recommendations.append("Generate more automated tests to improve coverage")
        
        if self.metrics["deployments_automated"] < 5:
            recommendations.append("Automate more deployment processes to reduce manual work")
        
        return recommendations

# Global metrics instance
productivity_metrics = ProductivityMetrics()

# Export commonly used functions
def analyze_code(project_path: str, **kwargs):
    """Quick code analysis function."""
    analyzer = CodeAnalyzer(**kwargs)
    results = analyzer.analyze_project(project_path)
    productivity_metrics.record_metric("code_analysis_runs")
    return results

def generate_tests(project_path: str, **kwargs):
    """Quick test generation function."""
    tester = AutoTester(project_path=project_path, **kwargs)
    tests = tester.generate_unit_tests()
    productivity_metrics.record_metric("tests_generated", len(tests))
    return tests

def setup_deployment(config_path: str, **kwargs):
    """Quick deployment setup function."""
    automator = DeploymentAutomator(**kwargs)
    pipeline = automator.setup_pipeline(config_path)
    productivity_metrics.record_metric("deployments_automated")
    return pipeline

# Suite health check
def health_check():
    """Perform comprehensive suite health check."""
    health_status = {
        "overall_status": "healthy",
        "components": {},
        "warnings": [],
        "errors": []
    }
    
    # Check system requirements
    system_check = check_system_requirements()
    health_status["components"]["system"] = {
        "status": "healthy" if system_check["requirements_met"] else "warning",
        "details": system_check
    }
    
    # Check feature availability
    for feature, enabled in FEATURE_FLAGS.items():
        health_status["components"][feature] = {
            "status": "enabled" if enabled else "disabled",
            "enabled": enabled
        }
    
    # Check integrations (placeholder)
    health_status["components"]["integrations"] = {
        "status": "healthy",
        "available": ["git", "github", "slack", "jira"]
    }
    
    return health_status

# Cleanup function
def cleanup():
    """Cleanup suite resources."""
    logger.info("Cleaning up Developer Productivity Suite resources...")
    # Add cleanup logic here
    logger.info("Cleanup completed")

# Register cleanup function
import atexit
atexit.register(cleanup)
