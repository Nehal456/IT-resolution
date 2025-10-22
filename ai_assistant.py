#!/usr/bin/env python3
"""
AI-Powered IT Resolution Assistant
Integrated with OpenAI API for intelligent system issue resolution
"""

import json
import openai
import psutil
import platform
import socket
from datetime import datetime
import requests
import os
from typing import Dict, List, Any
import logging

class AIResolutionAssistant:
    def __init__(self, api_key=None):
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')
        self.system_info = {}
        self.issues = []
        self.recommendations = []
        
        # Configure logging
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger("AI-Assistant")
    
    def collect_system_info(self):
        """Collect comprehensive system information"""
        try:
            self.system_info = {
                'timestamp': datetime.now().isoformat(),
                'hostname': socket.gethostname(),
                'os': f"{platform.system()} {platform.release()}",
                'os_version': platform.version(),
                'architecture': platform.machine(),
                'processor': platform.processor(),
                'cpu_cores': psutil.cpu_count(logical=True),
                'cpu_usage': psutil.cpu_percent(interval=1),
                'memory_total': self._bytes_to_gb(psutil.virtual_memory().total),
                'memory_used': self._bytes_to_gb(psutil.virtual_memory().used),
                'memory_percent': psutil.virtual_memory().percent,
                'disk_total': self._bytes_to_gb(psutil.disk_usage('/').total),
                'disk_used': self._bytes_to_gb(psutil.disk_usage('/').used),
                'disk_percent': psutil.disk_usage('/').percent,
                'boot_time': datetime.fromtimestamp(psutil.boot_time()).strftime("%Y-%m-%d %H:%M:%S"),
                'network_interfaces': self._get_network_info()
            }
        except Exception as e:
            self.logger.error(f"Error collecting system info: {e}")
    
    def _bytes_to_gb(self, bytes):
        """Convert bytes to gigabytes"""
        return round(bytes / (1024 ** 3), 2)
    
    def _get_network_info(self):
        """Get network interface information"""
        network_info = {}
        try:
            interfaces = psutil.net_if_addrs()
            for interface, addrs in interfaces.items():
                for addr in addrs:
                    if addr.family == socket.AF_INET:
                        network_info[interface] = {
                            'ip': addr.address,
                            'netmask': addr.netmask
                        }
        except:
            pass
        return network_info
    
    def detect_issues(self):
        """Automatically detect system issues"""
        self.issues = []
        
        # Memory issues
        if self.system_info['memory_percent'] > 85:
            self.issues.append({
                'type': 'memory',
                'severity': 'high',
                'message': f'High memory usage: {self.system_info["memory_percent"]}%',
                'metrics': {
                    'used': self.system_info['memory_used'],
                    'total': self.system_info['memory_total'],
                    'percentage': self.system_info['memory_percent']
                }
            })
        
        # Disk issues
        if self.system_info['disk_percent'] > 90:
            self.issues.append({
                'type': 'disk',
                'severity': 'high',
                'message': f'Low disk space: {self.system_info["disk_percent"]}% used',
                'metrics': {
                    'used': self.system_info['disk_used'],
                    'total': self.system_info['disk_total'],
                    'percentage': self.system_info['disk_percent']
                }
            })
        
        # CPU issues
        if self.system_info['cpu_usage'] > 90:
            self.issues.append({
                'type': 'cpu',
                'severity': 'high',
                'message': f'High CPU usage: {self.system_info["cpu_usage"]}%',
                'metrics': {
                    'usage': self.system_info['cpu_usage'],
                    'cores': self.system_info['cpu_cores']
                }
            })
        
        # Process-based issues
        self._check_process_issues()
        
        return self.issues
    
    def _check_process_issues(self):
        """Check for process-related issues"""
        try:
            # Check for resource-intensive processes
            for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
                try:
                    if proc.info['cpu_percent'] and proc.info['cpu_percent'] > 50:
                        self.issues.append({
                            'type': 'process',
                            'severity': 'medium',
                            'message': f'High CPU process: {proc.info["name"]} ({proc.info["cpu_percent"]}%)',
                            'process': proc.info['name'],
                            'pid': proc.info['pid'],
                            'cpu_usage': proc.info['cpu_percent']
                        })
                    
                    if proc.info['memory_percent'] and proc.info['memory_percent'] > 10:
                        self.issues.append({
                            'type': 'process',
                            'severity': 'medium',
                            'message': f'High memory process: {proc.info["name"]} ({proc.info["memory_percent"]}%)',
                            'process': proc.info['name'],
                            'pid': proc.info['pid'],
                            'memory_usage': proc.info['memory_percent']
                        })
                except:
                    continue
        except:
            pass
    
    def get_ai_recommendations(self, issue):
        """Get AI-powered recommendations for a specific issue"""
        if not self.api_key:
            return self._get_fallback_recommendations(issue)
        
        try:
            openai.api_key = self.api_key
            
            prompt = self._create_ai_prompt(issue)
            
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are an expert IT support specialist. Provide concise, actionable recommendations for system issues."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.7
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            self.logger.error(f"AI API error: {e}")
            return self._get_fallback_recommendations(issue)
    
    def _create_ai_prompt(self, issue):
        """Create prompt for AI analysis"""
        system_context = f"""
        System Information:
        - OS: {self.system_info['os']}
        - CPU: {self.system_info['processor']} ({self.system_info['cpu_cores']} cores)
        - Memory: {self.system_info['memory_used']}GB/{self.system_info['memory_total']}GB ({self.system_info['memory_percent']}%)
        - Disk: {self.system_info['disk_used']}GB/{self.system_info['disk_total']}GB ({self.system_info['disk_percent']}%)
        - Boot Time: {self.system_info['boot_time']}
        """
        
        issue_context = f"""
        Issue detected:
        - Type: {issue['type']}
        - Severity: {issue['severity']}
        - Message: {issue['message']}
        - Metrics: {json.dumps(issue.get('metrics', {}), indent=2)}
        """
        
        prompt = f"""
        As an IT expert, analyze this system issue and provide specific, actionable recommendations.
        
        {system_context}
        
        {issue_context}
        
        Please provide:
        1. Immediate steps to resolve the issue
        2. Commands or tools to use (Windows-specific)
        3. Preventive measures
        4. Monitoring suggestions
        
        Format the response clearly with bullet points.
        """
        
        return prompt
    
    def _get_fallback_recommendations(self, issue):
        """Fallback recommendations when AI is unavailable"""
        recommendations = {
            'memory': {
                'high': """
🔧 **Immediate Actions:**
• Close unnecessary applications and browser tabs
• Check for memory leaks in Task Manager
• Restart the system to clear memory cache

🛠️ **Tools & Commands:**
• Use Task Manager (Ctrl+Shift+Esc) to identify memory-hogging processes
• Run: `resmon` to open Resource Monitor
• Check: `wmic memorychip get capacity` to verify RAM

🛡️ **Prevention:**
• Increase virtual memory/page file size
• Consider adding more RAM
• Use memory optimization tools

📊 **Monitoring:**
• Set up Performance Monitor alerts for memory usage
• Use Windows Reliability Monitor to track issues
                """
            },
            'disk': {
                'high': """
🔧 **Immediate Actions:**
• Run Disk Cleanup (cleanmgr)
• Delete temporary files (%temp%)
• Uninstall unused programs

🛠️ **Tools & Commands:**
• Run: `cleanmgr` for Disk Cleanup
• Use: `treesize` or WinDirStat for space analysis
• Check: `wmic diskdrive get size` for disk capacity

🛡️ **Prevention:**
• Enable Storage Sense
• Regularly clean download folders
• Use cloud storage for large files

📊 **Monitoring:**
• Set up disk space alerts
• Use File History for backups
                """
            },
            'cpu': {
                'high': """
🔧 **Immediate Actions:**
• Identify and end high-CPU processes in Task Manager
• Check for background updates
• Restart the system

🛠️ **Tools & Commands:**
• Use Task Manager → Performance tab
• Run: `perfmon /res` for detailed analysis
• Check: `wmic cpu get loadpercentage`

🛡️ **Prevention:**
• Update drivers and BIOS
• Check for malware
• Optimize startup programs

📊 **Monitoring:**
• Set up CPU usage alerts
• Use Performance Monitor for tracking
                """
            },
            'process': {
                'medium': """
🔧 **Immediate Actions:**
• Investigate the process in Task Manager
• Check if it's a legitimate system process
• Consider ending the process if unnecessary

🛠️ **Tools & Commands:**
• Use Process Explorer for detailed analysis
• Run: `tasklist /svc` to see services
• Check online process databases

🛡️ **Prevention:**
• Keep software updated
• Use antivirus software
• Monitor startup programs

📊 **Monitoring:**
• Use Resource Monitor for real-time tracking
• Set up process-specific alerts
                """
            }
        }
        
        return recommendations.get(issue['type'], {}).get(issue['severity'], "No specific recommendations available.")
    
    def generate_comprehensive_report(self):
        """Generate comprehensive AI-powered report"""
        self.collect_system_info()
        self.detect_issues()
        
        report = {
            'system_info': self.system_info,
            'issues': self.issues,
            'ai_recommendations': [],
            'timestamp': datetime.now().isoformat()
        }
        
        # Get AI recommendations for each issue
        for issue in self.issues:
            recommendation = self.get_ai_recommendations(issue)
            report['ai_recommendations'].append({
                'issue': issue['message'],
                'recommendation': recommendation
            })
        
        return report
    
    def display_interactive_report(self):
        """Display interactive AI-powered report"""
        print(f"\n{'='*80}")
        print(f"           🤖 AI-POWERED IT RESOLUTION ASSISTANT")
        print(f"{'='*80}")
        
        self.collect_system_info()
        self.detect_issues()
        
        # System Overview
        print(f"📊 SYSTEM OVERVIEW:")
        print(f"   🖥️  {self.system_info['os']}")
        print(f"   ⚡ CPU: {self.system_info['cpu_usage']}% | Cores: {self.system_info['cpu_cores']}")
        print(f"   💾 Memory: {self.system_info['memory_percent']}%")
        print(f"   💿 Disk: {self.system_info['disk_percent']}%")
        print(f"{'-'*80}")
        
        # Issues
        if self.issues:
            print(f"🚨 DETECTED ISSUES:")
            for i, issue in enumerate(self.issues, 1):
                severity_emoji = "🔴" if issue['severity'] == 'high' else "🟡"
                print(f"   {i}. {severity_emoji} {issue['message']}")
            print(f"{'-'*80}")
            
            # AI Recommendations
            print(f"💡 AI-POWERED RECOMMENDATIONS:")
            for i, issue in enumerate(self.issues, 1):
                print(f"\n   🔹 Issue {i}: {issue['message']}")
                recommendation = self.get_ai_recommendations(issue)
                print(f"   🎯 Recommendation:\n{recommendation}")
                print(f"   {'─'*60}")
                
        else:
            print(f"✅ No critical issues detected!")
            print(f"   Your system appears to be running optimally.")
        
        print(f"{'='*80}")
        print(f"Scan completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*80}")

def main():
    """Main function"""
    print("🤖 Starting AI-Powered IT Resolution Assistant...")
    print("🔍 Analyzing system and generating intelligent recommendations...")
    
    # Get API key from environment or user input
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        print("ℹ️  No OpenAI API key found. Using fallback recommendations.")
        print("   Set OPENAI_API_KEY environment variable for AI-powered suggestions.")
    
    assistant = AIResolutionAssistant(api_key=api_key)
    assistant.display_interactive_report()
    
    # Save report to file
    try:
        report = assistant.generate_comprehensive_report()
        with open('ai_resolution_report.json', 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        print("📁 AI report saved as 'ai_resolution_report.json'")
    except Exception as e:
        print(f"⚠️  Could not save report file: {e}")

if __name__ == "__main__":
    main()