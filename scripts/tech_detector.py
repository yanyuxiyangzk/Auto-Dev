#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
项目技术栈自动检测脚本 - Auto-Dev
自动检测项目类型并返回正确的质量门禁配置
"""

import argparse
import json
import os
import sys
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Optional


class ProjectType(Enum):
    FRONTEND_VUE = "frontend_vue"
    FRONTEND_REACT = "frontend_react"
    FRONTEND_VANILLA = "frontend_vanilla"
    BACKEND_JAVA_MAVEN = "backend_java_maven"
    BACKEND_JAVA_GRADLE = "backend_java_gradle"
    BACKEND_NODE = "backend_node"
    UNKNOWN = "unknown"


@dataclass
class ProjectInfo:
    type: ProjectType
    language: str
    framework: str
    build_tool: str
    has_tests: bool
    confidence: float


class TechDetector:
    """项目技术栈检测器"""

    # 检测规则：优先级从高到低
    DETECTION_RULES = [
        # 前端 Vue
        {
            "type": ProjectType.FRONTEND_VUE,
            "files": ["package.json", "vite.config.ts", "vite.config.js"],
            "package_patterns": ["vue", "vite"],
            "confidence": 0.95,
        },
        # 前端 React
        {
            "type": ProjectType.FRONTEND_REACT,
            "files": ["package.json"],
            "package_patterns": ["react", "next"],
            "confidence": 0.90,
        },
        # 后端 Java Maven
        {
            "type": ProjectType.BACKEND_JAVA_MAVEN,
            "files": ["pom.xml"],
            "package_patterns": [],
            "confidence": 0.95,
        },
        # 后端 Java Gradle
        {
            "type": ProjectType.BACKEND_JAVA_GRADLE,
            "files": ["build.gradle", "build.gradle.kts"],
            "package_patterns": [],
            "confidence": 0.95,
        },
        # 后端 Node
        {
            "type": ProjectType.BACKEND_NODE,
            "files": ["package.json"],
            "package_patterns": ["express", "koa", "nest", "fastify", "hapi"],
            "confidence": 0.80,
        },
        # 前端 Vanilla (只有 package.json 但没有特定框架)
        {
            "type": ProjectType.FRONTEND_VANILLA,
            "files": ["package.json"],
            "package_patterns": [],
            "confidence": 0.60,
        },
    ]

    def __init__(self, project_root: str = "."):
        self.project_root = Path(project_root).resolve()
        self.package_json: Optional[dict] = None
        self.pom_xml_exists = False
        self.build_gradle_exists = False

    def detect(self) -> ProjectInfo:
        """检测项目技术栈"""
        self._scan_project()

        # 按优先级检测
        for rule in self.DETECTION_RULES:
            if self._matches_rule(rule):
                return self._create_project_info(rule)

        return self._create_unknown_info()

    def _scan_project(self):
        """扫描项目文件"""
        # 读取 package.json
        package_json_path = self.project_root / "package.json"
        if package_json_path.exists():
            try:
                import json

                with open(package_json_path, "r", encoding="utf-8") as f:
                    self.package_json = json.load(f)
            except Exception:
                pass

        # 检查 pom.xml
        self.pom_xml_exists = (self.project_root / "pom.xml").exists()

        # 检查 build.gradle
        self.build_gradle_exists = (
            (self.project_root / "build.gradle").exists()
            or (self.project_root / "build.gradle.kts").exists()
        )

    def _matches_rule(self, rule: dict) -> bool:
        """检查是否匹配规则"""
        # 检查必需文件
        for file_name in rule["files"]:
            file_path = self.project_root / file_name
            if not file_path.exists():
                return False

        # 检查 package.json 中的依赖
        if self.package_json and rule.get("package_patterns"):
            deps = {
                **self.package_json.get("dependencies", {}),
                **self.package_json.get("devDependencies", {}),
            }
            package_names = list(deps.keys())

            # 检查是否有匹配的包
            for pattern in rule["package_patterns"]:
                for pkg_name in package_names:
                    if pattern.lower() in pkg_name.lower():
                        return True

            # 如果有 package_patterns 但没匹配到，不匹配
            return False

        return True

    def _create_project_info(self, rule: dict) -> ProjectInfo:
        """创建项目信息"""
        project_type = rule["type"]
        package_json = self.package_json

        # 确定语言
        if project_type in [
            ProjectType.FRONTEND_VUE,
            ProjectType.FRONTEND_REACT,
            ProjectType.FRONTEND_VANILLA,
            ProjectType.BACKEND_NODE,
        ]:
            language = "JavaScript/TypeScript"
            if package_json:
                deps = {
                    **package_json.get("dependencies", {}),
                    **package_json.get("devDependencies", {}),
                }
                if "typescript" in deps or "vue-tsc" in deps:
                    language = "TypeScript"
        elif project_type in [
            ProjectType.BACKEND_JAVA_MAVEN,
            ProjectType.BACKEND_JAVA_GRADLE,
        ]:
            language = "Java"
        else:
            language = "Unknown"

        # 确定框架
        framework = ""
        if project_type == ProjectType.FRONTEND_VUE:
            framework = "Vue 3"
        elif project_type == ProjectType.FRONTEND_REACT:
            framework = "React"
        elif project_type == ProjectType.BACKEND_JAVA_MAVEN:
            framework = "Spring Boot (Maven)"
        elif project_type == ProjectType.BACKEND_JAVA_GRADLE:
            framework = "Spring Boot (Gradle)"
        elif project_type == ProjectType.BACKEND_NODE:
            framework = "Node.js"

        # 确定构建工具
        build_tool = ""
        if project_type in [
            ProjectType.FRONTEND_VUE,
            ProjectType.FRONTEND_REACT,
            ProjectType.FRONTEND_VANILLA,
            ProjectType.BACKEND_NODE,
        ]:
            build_tool = "npm"
            if package_json:
                if "pnpm" in str(package_json):
                    build_tool = "pnpm"
                elif "yarn" in str(package_json):
                    build_tool = "yarn"
        elif project_type == ProjectType.BACKEND_JAVA_MAVEN:
            build_tool = "Maven"
        elif project_type == ProjectType.BACKEND_JAVA_GRADLE:
            build_tool = "Gradle"

        # 检查是否有测试
        has_tests = False
        if package_json:
            deps = {
                **package_json.get("dependencies", {}),
                **package_json.get("devDependencies", {}),
            }
            test_packages = [
                "vitest",
                "jest",
                "mocha",
                "pytest",
                "unittest",
                "junit",
            ]
            has_tests = any(pkg in deps for pkg in test_packages)

        if self.pom_xml_exists or self.build_gradle_exists:
            has_tests = True

        return ProjectInfo(
            type=project_type,
            language=language,
            framework=framework,
            build_tool=build_tool,
            has_tests=has_tests,
            confidence=rule["confidence"],
        )

    def _create_unknown_info(self) -> ProjectInfo:
        """创建未知项目信息"""
        return ProjectInfo(
            type=ProjectType.UNKNOWN,
            language="Unknown",
            framework="Unknown",
            build_tool="Unknown",
            has_tests=False,
            confidence=0.0,
        )

    def get_quality_gate_config(self, project_info: ProjectInfo) -> dict:
        """根据项目类型返回质量门禁配置"""
        if project_info.type == ProjectType.UNKNOWN:
            return {}

        if project_info.type in [
            ProjectType.FRONTEND_VUE,
            ProjectType.FRONTEND_REACT,
            ProjectType.FRONTEND_VANILLA,
        ]:
            return self._get_frontend_config()
        elif project_info.type in [
            ProjectType.BACKEND_JAVA_MAVEN,
            ProjectType.BACKEND_JAVA_GRADLE,
        ]:
            return self._get_java_config()
        elif project_info.type == ProjectType.BACKEND_NODE:
            return self._get_node_config()

        return {}

    def _get_frontend_config(self) -> dict:
        """获取前端项目质量门禁配置"""
        return {
            "type": "frontend",
            "lint_command": "npm run lint",
            "lint_fix_command": "npm run lint:fix",
            "type_check_command": "npm run type-check",
            "test_command": "npm run test:run",
            "build_command": "npm run build",
            "required_scripts": [
                "lint",
                "lint:fix",
                "type-check",
                "test",
                "test:run",
                "build",
            ],
        }

    def _get_java_config(self) -> dict:
        """获取 Java 项目质量门禁配置"""
        build_tool = "mvn" if self.pom_xml_exists else "gradle"
        compile_cmd = f"{build_tool} compile"
        test_cmd = f"{build_tool} test"
        build_cmd = f"{build_tool} package"

        return {
            "type": "backend_java",
            "compile_command": compile_cmd,
            "test_command": test_cmd,
            "build_command": build_cmd,
        }

    def _get_node_config(self) -> dict:
        """获取 Node.js 后端项目质量门禁配置"""
        return {
            "type": "backend_node",
            "lint_command": "npm run lint",
            "lint_fix_command": "npm run lint:fix",
            "test_command": "npm run test",
            "build_command": "npm run build",
        }


def main():
    parser = argparse.ArgumentParser(
        description="Auto-Dev 项目技术栈检测工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s                          # 检测当前目录项目类型
  %(prog)s /path/to/project        # 检测指定目录
  %(prog)s --json                   # JSON 格式输出
  %(prog)s --gate-config            # 输出质量门禁配置
        """,
    )
    parser.add_argument(
        "project_root",
        nargs="?",
        default=".",
        help="项目根目录 (默认: .)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="以 JSON 格式输出",
    )
    parser.add_argument(
        "--gate-config",
        action="store_true",
        help="输出质量门禁配置",
    )
    parser.add_argument(
        "--ci-template",
        action="store_true",
        help="输出 CI 模板配置",
    )

    args = parser.parse_args()

    detector = TechDetector(args.project_root)
    project_info = detector.detect()

    if args.json:
        output = {
            "type": project_info.type.value,
            "language": project_info.language,
            "framework": project_info.framework,
            "build_tool": project_info.build_tool,
            "has_tests": project_info.has_tests,
            "confidence": project_info.confidence,
        }
        print(json.dumps(output, indent=2, ensure_ascii=False))
        return

    # 人类可读输出
    print("\n" + "=" * 50)
    print("  Auto-Dev 项目技术栈检测")
    print("=" * 50)
    print(f"  项目目录: {Path(args.project_root).resolve()}")
    print("-" * 50)
    print(f"  项目类型: {project_info.type.value}")
    print(f"  语言: {project_info.language}")
    print(f"  框架: {project_info.framework}")
    print(f"  构建工具: {project_info.build_tool}")
    print(f"  有测试: {'是' if project_info.has_tests else '否'}")
    print(f"  检测置信度: {project_info.confidence:.0%}")
    print("=" * 50)

    if args.gate_config:
        gate_config = detector.get_quality_gate_config(project_info)
        print("\n推荐的质量门禁配置:")
        print("-" * 50)
        for key, value in gate_config.items():
            print(f"  {key}: {value}")
        print("=" * 50)

    if args.ci_template:
        gate_config = detector.get_quality_gate_config(project_info)
        print("\n推荐的 CI 模板:")
        print("-" * 50)
        if gate_config.get("type") == "frontend":
            print("  模板: auto-dev/templates/github-actions-ci.yml")
        elif gate_config.get("type") == "backend_java":
            print("  模板: auto-dev/templates/github-actions-ci-backend.yml")
        else:
            print("  未知项目类型，无法推荐 CI 模板")
        print("=" * 50)


if __name__ == "__main__":
    main()
