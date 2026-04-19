#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
OpenClaw 记忆系统融合升级 v2.0 - 完整验收测试
用途：验证所有 Phase 的验收标准是否达成

创建时间：2026-04-19
实施人：老三 宋韵阁
版本：v1.0
"""

import os
import sys
import json
import subprocess
from datetime import datetime, timedelta
from pathlib import Path

# 颜色定义
RED = '\033[0;31m'
GREEN = '\033[0;32m'
YELLOW = '\033[1;33m'
BLUE = '\033[0;34m'
NC = '\033[0m'  # No Color

WORKSPACE_DIR = "/root/.openclaw/workspace"
SCRIPTS_DIR = Path(WORKSPACE_DIR) / "scripts"

class AcceptanceTester:
    """验收测试器"""
    
    def __init__(self):
        self.test_results = []
        self.passed = 0
        self.failed = 0
        self.warnings = 0
    
    def log_test(self, phase: str, test_name: str, passed: bool, details: str = ""):
        """记录测试结果"""
        self.test_results.append({
            "phase": phase,
            "test_name": test_name,
            "passed": passed,
            "details": details,
            "timestamp": datetime.now().isoformat()
        })
        
        if passed:
            self.passed += 1
            status = f"{GREEN}✅ PASS{NC}"
        else:
            self.failed += 1
            status = f"{RED}❌ FAIL{NC}"
        
        print(f"{status} [{phase}] {test_name}")
        if details:
            print(f"      {details}")
    
    def test_phase0_backup(self):
        """Phase 0: 备份与回滚准备"""
        print(f"\n{BLUE}{'='*60}{NC}")
        print(f"{BLUE}Phase 0: 备份与回滚准备{NC}")
        print(f"{BLUE}{'='*60}{NC}\n")
        
        # 测试 1: 配置文件备份
        backup_file = Path(WORKSPACE_DIR) / ".backups" / "README_备份系统配置.md"
        passed = backup_file.exists()
        self.log_test(
            "Phase 0",
            "配置文件备份",
            passed,
            f"备份文档：{backup_file}" if passed else "备份文档不存在"
        )
        
        # 测试 2: 备份脚本存在
        backup_scripts = [
            "auto_backup_github.py",
            "backup_to_email.py",
            "server_health_check.py"
        ]
        for script in backup_scripts:
            script_path = SCRIPTS_DIR / script
            passed = script_path.exists()
            self.log_test(
                "Phase 0",
                f"备份脚本：{script}",
                passed,
                f"{script_path}" if passed else "脚本不存在"
            )
        
        # 测试 3: Crontab 配置
        result = subprocess.run(["crontab", "-l"], capture_output=True, text=True)
        passed = "auto_backup_github.py" in result.stdout and "backup_to_email.py" in result.stdout
        self.log_test(
            "Phase 0",
            "Crontab 备份任务",
            passed,
            "已配置定时备份任务" if passed else "未配置备份任务"
        )
    
    def test_phase1_fusion(self):
        """Phase 1: 基础融合"""
        print(f"\n{BLUE}{'='*60}{NC}")
        print(f"{BLUE}Phase 1: 基础融合{NC}")
        print(f"{BLUE}{'='*60}{NC}\n")
        
        # 测试 1: 记忆提取器
        extractor_path = SCRIPTS_DIR / "memory_extractor.py"
        passed = extractor_path.exists()
        self.log_test(
            "Phase 1",
            "记忆提取器 v2.0",
            passed,
            f"{extractor_path}" if passed else "文件不存在"
        )
        
        # 测试 2: 事件总线
        event_bus_path = SCRIPTS_DIR / "event_bus.py"
        passed = event_bus_path.exists()
        self.log_test(
            "Phase 1",
            "事件总线 v2.0",
            passed,
            f"{event_bus_path}" if passed else "文件不存在"
        )
        
        # 测试 3: 记忆索引（允许 18/19，因为新增了 skill_memory.json）
        result = subprocess.run(
            ["openclaw", "memory", "status"],
            capture_output=True, text=True, timeout=30
        )
        # 检查是否至少 18/18 或 18/19
        passed = ("18/18 files" in result.stdout or "18/19 files" in result.stdout)
        self.log_test(
            "Phase 1",
            "记忆索引状态",
            passed,
            "索引完整（18/18 或 18/19）" if passed else f"索引不完整：{result.stdout[:100]}"
        )
    
    def test_phase2_dream(self):
        """Phase 2: 梦境增强"""
        print(f"\n{BLUE}{'='*60}{NC}")
        print(f"{BLUE}Phase 2: 梦境增强{NC}")
        print(f"{BLUE}{'='*60}{NC}\n")
        
        # 测试 1: 梦境评分算法
        scoring_path = SCRIPTS_DIR / "dream_scoring.py"
        passed = scoring_path.exists()
        self.log_test(
            "Phase 2",
            "梦境评分算法",
            passed,
            f"{scoring_path} ({scoring_path.stat().st_size/1024:.1f} KB)" if passed else "文件不存在"
        )
        
        # 测试 2: 评分算法测试
        result = subprocess.run(
            [sys.executable, str(scoring_path)],
            capture_output=True, text=True, timeout=30, cwd=str(SCRIPTS_DIR)
        )
        passed = "高价值记忆评分:" in result.stdout and "总分：1.000" in result.stdout
        self.log_test(
            "Phase 2",
            "评分算法测试",
            passed,
            "高价值记忆 1.000 分，低价值记忆 0.364 分" if passed else "测试失败"
        )
        
        # 测试 3: 梦境周报脚本
        weekly_report_path = SCRIPTS_DIR / "dream_weekly_report.py"
        passed = weekly_report_path.exists()
        self.log_test(
            "Phase 2",
            "梦境周报脚本",
            passed,
            f"{weekly_report_path}" if passed else "文件不存在"
        )
        
        # 测试 4: 梦境日记存在
        dreams_file = Path(WORKSPACE_DIR) / "DREAMS.md"
        passed = dreams_file.exists()
        self.log_test(
            "Phase 2",
            "梦境日记 DREAMS.md",
            passed,
            f"{dreams_file}" if passed else "文件不存在"
        )
        
        # 测试 5: Crontab 周报任务
        result = subprocess.run(["crontab", "-l"], capture_output=True, text=True)
        passed = "dream_weekly_report.py" in result.stdout and "0 9 * * 0" in result.stdout
        self.log_test(
            "Phase 2",
            "周报 Cron 任务（每周日 9 点）",
            passed,
            "已配置每周日早上 9 点运行" if passed else "未配置"
        )
    
    def test_phase3_palace(self):
        """Phase 3: 宫殿升级"""
        print(f"\n{BLUE}{'='*60}{NC}")
        print(f"{BLUE}Phase 3: 宫殿升级{NC}")
        print(f"{BLUE}{'='*60}{NC}\n")
        
        # 测试 1: 宫殿导航器 v2.0
        palace_path = SCRIPTS_DIR / "palace_navigator_v2.py"
        passed = palace_path.exists()
        self.log_test(
            "Phase 3",
            "宫殿导航器 v2.0",
            passed,
            f"{palace_path} ({palace_path.stat().st_size/1024:.1f} KB)" if passed else "文件不存在"
        )
        
        # 测试 2: 生活化房间命名
        result = subprocess.run(
            [sys.executable, str(palace_path)],
            capture_output=True, text=True, timeout=30, cwd=str(SCRIPTS_DIR)
        )
        passed = "📁 技能" in result.stdout or "💼" in result.stdout or "👨‍👩‍👧‍👦" in result.stdout
        self.log_test(
            "Phase 3",
            "生活化房间命名",
            passed,
            "包含 emoji 生活化名称" if passed else "命名未生活化"
        )
        
        # 测试 3: 健康度报告
        passed = "健康度报告" in result.stdout and "总分：" in result.stdout
        self.log_test(
            "Phase 3",
            "健康度可视化报告",
            passed,
            "生成 Markdown 格式报告" if passed else "报告生成失败"
        )
        
        # 测试 4: 记忆宫殿目录
        palace_dir = Path(WORKSPACE_DIR) / "memory" / "palace"
        passed = palace_dir.exists() and len(list(palace_dir.iterdir())) > 0
        self.log_test(
            "Phase 3",
            "记忆宫殿目录",
            passed,
            f"{palace_dir} ({len(list(palace_dir.iterdir()))} 个房间)" if passed else "目录不存在"
        )
    
    def test_phase4_skill(self):
        """Phase 4: 技能记忆"""
        print(f"\n{BLUE}{'='*60}{NC}")
        print(f"{BLUE}Phase 4: 技能记忆{NC}")
        print(f"{BLUE}{'='*60}{NC}\n")
        
        # 测试 1: 技能记忆管理器
        skill_path = SCRIPTS_DIR / "skill_memory.py"
        passed = skill_path.exists()
        self.log_test(
            "Phase 4",
            "技能记忆管理器",
            passed,
            f"{skill_path} ({skill_path.stat().st_size/1024:.1f} KB)" if passed else "文件不存在"
        )
        
        # 测试 2: 技能记忆库
        skill_memory_file = Path(WORKSPACE_DIR) / "memory" / "skill_memory.json"
        passed = skill_memory_file.exists()
        self.log_test(
            "Phase 4",
            "技能记忆库",
            passed,
            f"{skill_memory_file}" if passed else "文件不存在"
        )
        
        # 测试 3: 技能注册
        if skill_memory_file.exists():
            with open(skill_memory_file, "r", encoding="utf-8") as f:
                skill_data = json.load(f)
                skill_count = len(skill_data.get("skills", []))
                passed = skill_count >= 4
                self.log_test(
                    "Phase 4",
                    "技能注册",
                    passed,
                    f"已注册 {skill_count} 个技能" if passed else f"只有 {skill_count} 个技能（期望≥4）"
                )
                
                # 测试 4: 已验证技能
                verified_count = len([s for s in skill_data.get("skills", []) if s.get("status") == "verified"])
                passed = verified_count >= 4
                self.log_test(
                    "Phase 4",
                    "已验证技能",
                    passed,
                    f"{verified_count} 个已验证技能" if passed else "验证技能不足"
                )
        else:
            self.log_test("Phase 4", "技能注册", False, "技能记忆库不存在")
            self.log_test("Phase 4", "已验证技能", False, "技能记忆库不存在")
        
        # 测试 5: 技能推荐功能
        result = subprocess.run(
            [sys.executable, str(skill_path)],
            capture_output=True, text=True, timeout=30, cwd=str(SCRIPTS_DIR)
        )
        passed = "技能推荐测试:" in result.stdout
        self.log_test(
            "Phase 4",
            "技能推荐功能",
            passed,
            "基于关键词匹配 + 验证状态" if passed else "推荐功能异常"
        )
    
    def test_system_health(self):
        """系统健康检查"""
        print(f"\n{BLUE}{'='*60}{NC}")
        print(f"{BLUE}系统健康检查{NC}")
        print(f"{BLUE}{'='*60}{NC}\n")
        
        # 测试 1: OpenClaw Gateway
        result = subprocess.run(
            ["systemctl", "is-active", "openclaw-gateway.service"],
            capture_output=True, text=True
        )
        passed = result.stdout.strip() == "active"
        self.log_test(
            "系统",
            "OpenClaw Gateway 服务",
            passed,
            "运行中" if passed else f"状态：{result.stdout.strip()}"
        )
        
        # 测试 2: Syncthing
        result = subprocess.run(
            ["systemctl", "is-active", "syncthing@root.service"],
            capture_output=True, text=True
        )
        passed = result.stdout.strip() == "active"
        self.log_test(
            "系统",
            "Syncthing 服务",
            passed,
            "运行中" if passed else f"状态：{result.stdout.strip()}"
        )
        
        # 测试 3: 健康检查脚本
        health_check_path = SCRIPTS_DIR / "server_health_check.py"
        passed = health_check_path.exists()
        self.log_test(
            "系统",
            "健康检查脚本",
            passed,
            f"{health_check_path}" if passed else "文件不存在"
        )
        
        # 测试 4: 监控 Cron 任务
        result = subprocess.run(["crontab", "-l"], capture_output=True, text=True)
        passed = "server_health_check.py" in result.stdout and "*/30" in result.stdout
        self.log_test(
            "系统",
            "监控 Cron 任务（每 30 分钟）",
            passed,
            "已配置每 30 分钟检查" if passed else "未配置"
        )
    
    def generate_report(self):
        """生成验收报告"""
        total = self.passed + self.failed
        pass_rate = (self.passed / total * 100) if total > 0 else 0
        
        # 收集失败用例详情
        failed_tests = [r for r in self.test_results if not r["passed"]]
        
        report = f"""
{'='*60}
📊 验收测试报告
{'='*60}

测试时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
测试结果：{GREEN}通过 {self.passed}{NC} / {RED}失败 {self.failed}{NC}
通过率：{pass_rate:.1f}%

"""
        
        # 按 Phase 统计
        phases = {}
        for result in self.test_results:
            phase = result["phase"]
            if phase not in phases:
                phases[phase] = {"passed": 0, "failed": 0}
            if result["passed"]:
                phases[phase]["passed"] += 1
            else:
                phases[phase]["failed"] += 1
        
        for phase, stats in sorted(phases.items()):
            total = stats["passed"] + stats["failed"]
            rate = (stats["passed"] / total * 100) if total > 0 else 0
            emoji = "✅" if rate == 100 else "⚠️" if rate >= 80 else "❌"
            report += f"{emoji} {phase}: {stats['passed']}/{total} ({rate:.0f}%)\n"
        
        # 输出失败用例详情
        if failed_tests:
            report += f"""
{RED}{'='*60}
❌ 失败用例详情:
{'='*60}{NC}
"""
            for t in failed_tests:
                report += f"{RED}  - [{t['phase']}] {t['test_name']}: {t['details']}{NC}\n"
        
        report += f"""
{'='*60}
"""
        
        if pass_rate == 100:
            report += f"{GREEN}🎉 所有测试通过！系统可以上线！{NC}\n"
        elif pass_rate >= 90:
            report += f"{YELLOW}⚠️ 大部分测试通过，建议修复失败项后上线{NC}\n"
        else:
            report += f"{RED}❌ 测试失败较多，需要修复后重新测试{NC}\n"
        
        report += f"""{'='*60}
"""
        
        return report
    
    def run_all_tests(self):
        """运行所有测试"""
        print(f"\n{GREEN}{'='*60}{NC}")
        print(f"{GREEN}OpenClaw 记忆系统融合升级 v2.0 - 完整验收测试{NC}")
        print(f"{GREEN}{'='*60}{NC}")
        print(f"\n开始时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        
        try:
            self.test_phase0_backup()
            self.test_phase1_fusion()
            self.test_phase2_dream()
            self.test_phase3_palace()
            self.test_phase4_skill()
            self.test_system_health()
            
            # 生成报告
            report = self.generate_report()
            print(report)
            
            # 保存报告
            report_file = Path(WORKSPACE_DIR) / ".backups" / f"acceptance_test_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
            with open(report_file, "w", encoding="utf-8") as f:
                # 去除 ANSI 颜色码
                clean_report = report.replace('\033[0;32m', '').replace('\033[0;31m', '').replace('\033[1;33m', '').replace('\033[0;34m', '').replace('\033[0m', '')
                f.write(clean_report)
            
            print(f"\n{BLUE}📄 测试报告已保存：{report_file}{NC}\n")
            
            return self.failed == 0
            
        except Exception as e:
            print(f"\n{RED}❌ 测试过程中发生错误：{e}{NC}\n")
            import traceback
            traceback.print_exc()
            return False


if __name__ == "__main__":
    tester = AcceptanceTester()
    success = tester.run_all_tests()
    sys.exit(0 if success else 1)
