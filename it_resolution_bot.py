#!/usr/bin/env python3
"""
IT Resolution Bot - Advanced System Diagnostic Tool with AI Integration
For administrative use by IT engineers
"""

import psutil
import platform
import socket
import os
import json
import logging
import requests
import argparse
import time
from datetime import datetime, timedelta
from tabulate import tabulate
import pandas as pd
from sklearn.ensemble import IsolationForest
import numpy as np
import warnings
warnings.filterwarnings('ignore')

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("system_checkup.log"),
        logging.StreamHandler()
    ]
)

class SystemCheckupBot:
    def __init__(self, enable_ai=True, cloud_ai_url=None, cloud_ai_key=None):
        self.system_info = {}
        self.issues = []
        self.recommendations = []
        self.enable_ai = enable_ai
        self.cloud_ai_url = cloud_ai_url
        self.cloud_ai_key = cloud_ai_key
        self.historical_data = self.load_historical_data()
        
    def load_historical_data(self):
        """Load historical system data for trend analysis"""
        try:
            if os.path.exists("historical_data.json"):
                with open("historical_data.json", "r") as f:
                    return json.load(f)
        except:
            pass
        return []
    
    def save_historical_data(self):
        """Save current system data to historical records"""
        try:
            # Keep only the last 30 days of data
            current_data = {
                "timestamp": self.system_info['timestamp'],
                "memory_percent": self.system_info['memory_percent'],
                "cpu_percent": self.system_info['performance']['cpu_percent'],
                "disk_usage": {disk['device']: disk['percent_used'] for disk in self.system_info['disks']}
            }
            
            self.historical_data.append(current_data)
            
            # Keep only data from the last 30 days
            cutoff_date = datetime.now() - timedelta(days=30)
            self.historical_data = [
                data for data in self.historical_data 
                if datetime.fromisoformat(data['timestamp']) > cutoff_date
            ]
            
            with open("historical_data.json", "w") as f:
                json.dump(self.historical_data, f)
        except Exception as e:
            logging.error(f"Failed to save historical data: {str(e)}")
    
    def collect_system_info(self, quick_mode=False):
        """Collect comprehensive system information"""
        logging.info("Starting system diagnostics...")
        
        # Basic system information
        self.system_info['timestamp'] = datetime.now().isoformat()
        self.system_info['platform'] = platform.system()
        self.system_info['platform_release'] = platform.release()
        self.system_info['platform_version'] = platform.version()
        self.system_info['architecture'] = platform.machine()
        self.system_info['hostname'] = socket.gethostname()
        
        try:
            self.system_info['ip_address'] = socket.gethostbyname(socket.gethostname())
        except:
            self.system_info['ip_address'] = "Unable to determine"
        
        # CPU information
        self.system_info['processor'] = platform.processor()
        try:
            self.system_info['cpu_cores_physical'] = psutil.cpu_count(logical=False)
            self.system_info['cpu_cores_logical'] = psutil.cpu_count(logical=True)
        except:
            self.system_info['cpu_cores_physical'] = "Unknown"
            self.system_info['cpu_cores_logical'] = "Unknown"
        
        # Memory information
        try:
            mem = psutil.virtual_memory()
            self.system_info['memory_total'] = self._bytes_to_gb(mem.total)
            self.system_info['memory_available'] = self._bytes_to_gb(mem.available)
            self.system_info['memory_used'] = self._bytes_to_gb(mem.used)
            self.system_info['memory_percent'] = mem.percent
        except:
            self.system_info['memory_total'] = "Unknown"
            self.system_info['memory_available'] = "Unknown"
            self.system_info['memory_used'] = "Unknown"
            self.system_info['memory_percent'] = "Unknown"
        
        # Disk information
        self._get_disk_info()
        
        # Process information (skip in quick mode)
        if not quick_mode:
            self._get_process_info()
        
        # System boot time
        try:
            self.system_info['boot_time'] = datetime.fromtimestamp(psutil.boot_time()).strftime("%Y-%m-%d %H:%M:%S")
        except:
            self.system_info['boot_time'] = "Unknown"
        
        # Performance metrics
        self._get_performance_metrics()
        
        # Network information
        self._get_network_info()
        
        # Security assessment (skip in quick mode)
        if not quick_mode:
            self._get_security_info()
        
        logging.info("System information collection completed")
    
    def _bytes_to_gb(self, bytes):
        """Convert bytes to gigabytes"""
        return round(bytes / (1024 ** 3), 2)
    
    def _get_disk_info(self):
        """Collect disk information"""
        disk_info = []
        try:
            for partition in psutil.disk_partitions():
                try:
                    usage = psutil.disk_usage(partition.mountpoint)
                    disk = {
                        'device': partition.device,
                        'mountpoint': partition.mountpoint,
                        'fstype': partition.fstype,
                        'total_size': self._bytes_to_gb(usage.total),
                        'used': self._bytes_to_gb(usage.used),
                        'free': self._bytes_to_gb(usage.free),
                        'percent_used': usage.percent
                    }
                    disk_info.append(disk)
                except (PermissionError, OSError):
                    # This can happen for protected drives or network drives
                    continue
        except:
            pass
        
        self.system_info['disks'] = disk_info
    
    def _get_process_info(self):
        """Collect information about running processes"""
        processes = []
        try:
            for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent', 'status']):
                try:
                    processes.append(proc.info)
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    pass
            
            # Sort by CPU usage
            processes = sorted(processes, key=lambda x: x['cpu_percent'] or 0, reverse=True)[:10]
        except:
            processes = [{'error': 'Unable to retrieve process information'}]
        
        self.system_info['top_processes'] = processes
    
    def _get_performance_metrics(self):
        """Collect real-time performance metrics"""
        performance = {}
        
        try:
            # CPU usage
            performance['cpu_percent'] = psutil.cpu_percent(interval=1)
            
            # Memory usage
            mem = psutil.virtual_memory()
            performance['memory_percent'] = mem.percent
            
            # Disk I/O
            try:
                disk_io = psutil.disk_io_counters()
                if disk_io:
                    performance['disk_read_bytes'] = self._bytes_to_gb(disk_io.read_bytes)
                    performance['disk_write_bytes'] = self._bytes_to_gb(disk_io.write_bytes)
            except:
                performance['disk_read_bytes'] = "Unknown"
                performance['disk_write_bytes'] = "Unknown"
            
            # Network I/O
            try:
                net_io = psutil.net_io_counters()
                if net_io:
                    performance['net_bytes_sent'] = self._bytes_to_gb(net_io.bytes_sent)
                    performance['net_bytes_recv'] = self._bytes_to_gb(net_io.bytes_recv)
            except:
                performance['net_bytes_sent'] = "Unknown"
                performance['net_bytes_recv'] = "Unknown"
                
        except:
            performance['cpu_percent'] = "Unknown"
            performance['memory_percent'] = "Unknown"
            performance['disk_read_bytes'] = "Unknown"
            performance['disk_write_bytes'] = "Unknown"
            performance['net_bytes_sent'] = "Unknown"
            performance['net_bytes_recv'] = "Unknown"
        
        self.system_info['performance'] = performance
    
    def _get_network_info(self):
        """Collect network information"""
        network_info = {}
        try:
            # Get network interfaces
            interfaces = psutil.net_if_addrs()
            stats = psutil.net_if_stats()
            
            for interface_name, interface_addresses in interfaces.items():
                for address in interface_addresses:
                    if address.family == socket.AF_INET:
                        network_info[interface_name] = {
                            'ip_address': address.address,
                            'netmask': address.netmask,
                            'is_up': stats[interface_name].isup if interface_name in stats else 'Unknown'
                        }
        except:
            network_info = {'error': 'Unable to retrieve network information'}
        
        self.system_info['network_info'] = network_info
    
    def _get_security_info(self):
        """Collect security-related information"""
        security_info = {}
        
        # Check for open ports
        open_ports = []
        try:
            # Check common ports
            common_ports = [21, 22, 23, 25, 53, 80, 110, 135, 139, 143, 443, 445, 993, 995, 1723, 3306, 3389, 5900, 8080]
            for port in common_ports:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(0.5)
                result = sock.connect_ex((self.system_info['ip_address'], port))
                if result == 0:
                    open_ports.append(port)
                sock.close()
        except:
            pass
        
        security_info['open_ports'] = open_ports
        
        # Check user accounts
        users = []
        try:
            for user in psutil.users():
                users.append({
                    'name': user.name,
                    'terminal': user.terminal,
                    'host': user.host,
                    'started': datetime.fromtimestamp(user.started).strftime("%Y-%m-%d %H:%M:%S")
                })
        except:
            pass
        
        security_info['logged_in_users'] = users
        
        # Check for suspicious processes
        suspicious_processes = []
        try:
            suspicious_keywords = ['miner', 'crypto', 'bitcoin', 'eth', 'xmr', 'monero', 'backdoor', 'rootkit']
            for proc in psutil.process_iter(['name']):
                try:
                    proc_name = proc.info['name'].lower()
                    if any(keyword in proc_name for keyword in suspicious_keywords):
                        suspicious_processes.append(proc_name)
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    pass
        except:
            pass
        
        security_info['suspicious_processes'] = suspicious_processes
        self.system_info['security'] = security_info
    
    def analyze_with_ai(self):
        """Use AI techniques to analyze system data"""
        if not self.enable_ai:
            return
            
        logging.info("Running AI-based analysis...")
        
        # Anomaly detection using Isolation Forest
        try:
            # Prepare data for anomaly detection
            features = []
            if isinstance(self.system_info['memory_percent'], (int, float)):
                features.append(self.system_info['memory_percent'])
            if isinstance(self.system_info['performance']['cpu_percent'], (int, float)):
                features.append(self.system_info['performance']['cpu_percent'])
            
            if len(features) >= 2:
                # Use historical data for comparison if available
                historical_features = []
                for data in self.historical_data[-10:]:  # Use last 10 data points
                    if 'memory_percent' in data and 'cpu_percent' in data:
                        historical_features.append([data['memory_percent'], data['cpu_percent']])
                
                if historical_features:
                    # Add current data
                    historical_features.append(features)
                    
                    # Train Isolation Forest
                    clf = IsolationForest(contamination=0.1, random_state=42)
                    clf.fit(historical_features)
                    
                    # Predict anomaly
                    prediction = clf.predict([features])
                    
                    if prediction[0] == -1:
                        self.issues.append("AI detected anomalous system behavior")
                        self.recommendations.append("Investigate recent system changes or potential security issues")
        except Exception as e:
            logging.error(f"AI analysis failed: {str(e)}")
        
        # Predictive analysis for disk failure
        try:
            for disk in self.system_info['disks']:
                usage_trend = []
                for data in self.historical_data[-7:]:  # Last 7 days
                    if 'disk_usage' in data and disk['device'] in data['disk_usage']:
                        usage_trend.append(data['disk_usage'][disk['device']])
                
                if len(usage_trend) >= 3:
                    # Simple linear regression to predict future usage
                    days = list(range(len(usage_trend)))
                    z = np.polyfit(days, usage_trend, 1)
                    p = np.poly1d(z)
                    
                    # Predict usage in 7 days
                    predicted_usage = p(len(usage_trend) + 7)
                    
                    if predicted_usage > 95:
                        self.issues.append(f"Disk {disk['device']} may run out of space soon")
                        self.recommendations.append(f"Consider cleaning up or expanding storage for {disk['device']}")
        except Exception as e:
            logging.error(f"Predictive analysis failed: {str(e)}")
    
    def send_to_cloud_ai(self):
        """Send system data to cloud AI service for analysis"""
        if not self.cloud_ai_url or not self.cloud_ai_key:
            return
            
        try:
            # Prepare data for cloud AI
            payload = {
                "system_info": self.system_info,
                "issues": self.issues,
                "recommendations": self.recommendations,
                "timestamp": datetime.now().isoformat()
            }
            
            headers = {
                "Authorization": f"Bearer {self.cloud_ai_key}",
                "Content-Type": "application/json"
            }
            
            response = requests.post(self.cloud_ai_url, json=payload, headers=headers, timeout=10)
            
            if response.status_code == 200:
                cloud_analysis = response.json()
                if 'insights' in cloud_analysis:
                    self.issues.extend(cloud_analysis.get('insights', []))
                if 'recommendations' in cloud_analysis:
                    self.recommendations.extend(cloud_analysis.get('recommendations', []))
                    
                logging.info("Cloud AI analysis completed successfully")
            else:
                logging.warning(f"Cloud AI service returned status code: {response.status_code}")
                
        except Exception as e:
            logging.error(f"Failed to connect to cloud AI service: {str(e)}")
    
    def analyze_system(self, quick_mode=False):
        """Analyze the collected system data for potential issues"""
        logging.info("Analyzing system for potential issues...")
        
        # Check memory usage
        if isinstance(self.system_info['memory_percent'], (int, float)) and self.system_info['memory_percent'] > 85:
            self.issues.append("High memory usage detected")
            self.recommendations.append("Consider closing unnecessary applications or adding more RAM")
        
        # Check disk space
        for disk in self.system_info['disks']:
            if disk['percent_used'] > 90:
                self.issues.append(f"Disk {disk['device']} is running low on space")
                self.recommendations.append(f"Clean up unnecessary files on {disk['device']} or expand storage")
        
        # Check CPU usage
        if isinstance(self.system_info['performance']['cpu_percent'], (int, float)) and self.system_info['performance']['cpu_percent'] > 90:
            self.issues.append("High CPU usage detected")
            self.recommendations.append("Identify and optimize resource-intensive processes")
        
        # Check system uptime
        try:
            boot_time = datetime.fromtimestamp(psutil.boot_time())
            uptime = datetime.now() - boot_time
            if uptime.days > 30:
                self.issues.append("System has been running for a long time without reboot")
                self.recommendations.append("Consider scheduling a reboot to apply updates and clear temporary issues")
        except:
            pass
        
        # Check security issues (skip in quick mode)
        if not quick_mode:
            if self.system_info['security']['open_ports']:
                suspicious_ports = [21, 23, 135, 139, 445]  # Commonly targeted ports
                for port in self.system_info['security']['open_ports']:
                    if port in suspicious_ports:
                        self.issues.append(f"Suspicious port {port} is open")
                        self.recommendations.append(f"Ensure port {port} is properly secured or closed if not needed")
            
            if self.system_info['security']['suspicious_processes']:
                self.issues.append(f"Suspicious processes detected: {', '.join(self.system_info['security']['suspicious_processes'])}")
                self.recommendations.append("Investigate these processes for potential malware or unauthorized mining")
        
        # Run AI analysis if enabled
        if self.enable_ai:
            self.analyze_with_ai()
            
        # Send to cloud AI if configured
        if self.cloud_ai_url and self.cloud_ai_key:
            self.send_to_cloud_ai()
        
        logging.info("System analysis completed")
    
    def generate_report(self):
        """Generate a comprehensive system report"""
        report = []
        report.append("=" * 60)
        report.append("IT RESOLUTION BOT - SYSTEM DIAGNOSTIC REPORT")
        report.append("=" * 60)
        report.append(f"Generated on: {self.system_info['timestamp']}")
        report.append(f"Hostname: {self.system_info['hostname']}")
        report.append(f"OS: {self.system_info['platform']} {self.system_info['platform_release']}")
        report.append(f"Architecture: {self.system_info['architecture']}")
        report.append("")
        
        # CPU Information
        report.append("CPU INFORMATION:")
        report.append("-" * 40)
        report.append(f"Processor: {self.system_info.get('processor', 'Unknown')}")
        report.append(f"Physical cores: {self.system_info.get('cpu_cores_physical', 'Unknown')}")
        report.append(f"Logical cores: {self.system_info.get('cpu_cores_logical', 'Unknown')}")
        if 'performance' in self.system_info and 'cpu_percent' in self.system_info['performance']:
            report.append(f"Current usage: {self.system_info['performance']['cpu_percent']}%")
        report.append("")
        
        # Memory Information
        report.append("MEMORY INFORMATION:")
        report.append("-" * 40)
        report.append(f"Total: {self.system_info.get('memory_total', 'Unknown')} GB")
        report.append(f"Available: {self.system_info.get('memory_available', 'Unknown')} GB")
        report.append(f"Used: {self.system_info.get('memory_used', 'Unknown')} GB ({self.system_info.get('memory_percent', 'Unknown')}%)")
        report.append("")
        
        # Disk Information
        if self.system_info['disks']:
            report.append("DISK INFORMATION:")
            report.append("-" * 40)
            disk_table = []
            for disk in self.system_info['disks']:
                disk_table.append([
                    disk['device'],
                    disk['mountpoint'],
                    f"{disk['total_size']} GB",
                    f"{disk['used']} GB",
                    f"{disk['free']} GB",
                    f"{disk['percent_used']}%"
                ])
            report.append(tabulate(disk_table, headers=['Device', 'Mountpoint', 'Total', 'Used', 'Free', 'Use %']))
            report.append("")
        
        # Network Information
        if 'network_info' in self.system_info:
            report.append("NETWORK INFORMATION:")
            report.append("-" * 40)
            for interface, info in self.system_info['network_info'].items():
                report.append(f"Interface: {interface}")
                if 'ip_address' in info:
                    report.append(f"  IP Address: {info['ip_address']}")
                if 'is_up' in info:
                    report.append(f"  Status: {'Up' if info['is_up'] else 'Down'}")
            report.append("")
        
        # Security Information
        if 'security' in self.system_info and self.system_info['security']:
            report.append("SECURITY ASSESSMENT:")
            report.append("-" * 40)
            if self.system_info['security']['open_ports']:
                report.append(f"Open ports: {', '.join(map(str, self.system_info['security']['open_ports']))}")
            else:
                report.append("No potentially risky ports open")
                
            if self.system_info['security']['suspicious_processes']:
                report.append(f"Suspicious processes: {', '.join(self.system_info['security']['suspicious_processes'])}")
            else:
                report.append("No suspicious processes detected")
            report.append("")
        
        # Process Information
        if 'top_processes' in self.system_info:
            report.append("TOP PROCESSES (by CPU usage):")
            report.append("-" * 40)
            process_table = []
            for proc in self.system_info['top_processes']:
                if 'pid' in proc:
                    process_table.append([
                        proc['pid'],
                        proc['name'][:30],  # Limit name length
                        f"{proc['cpu_percent']}%" if proc['cpu_percent'] else "0%",
                        f"{proc['memory_percent']}%" if proc['memory_percent'] else "0%",
                        proc['status']
                    ])
            if process_table:
                report.append(tabulate(process_table, headers=['PID', 'Name', 'CPU %', 'Memory %', 'Status']))
            report.append("")
        
        # AI Analysis Section
        if self.enable_ai:
            report.append("AI ANALYSIS:")
            report.append("-" * 40)
            if len(self.historical_data) > 0:
                report.append(f"Historical data points: {len(self.historical_data)}")
                # Calculate trends
                if len(self.historical_data) >= 2:
                    recent_memory = [d['memory_percent'] for d in self.historical_data[-5:] if 'memory_percent' in d]
                    if recent_memory:
                        trend = "increasing" if recent_memory[-1] > recent_memory[0] else "decreasing"
                        report.append(f"Memory usage trend: {trend}")
            else:
                report.append("Insufficient historical data for trend analysis")
            report.append("")
        
        # Issues and Recommendations
        if self.issues:
            report.append("DETECTED ISSUES:")
            report.append("-" * 40)
            for issue in self.issues:
                report.append(f"• {issue}")
            report.append("")
            
            report.append("RECOMMENDATIONS:")
            report.append("-" * 40)
            for recommendation in self.recommendations:
                report.append(f"• {recommendation}")
        else:
            report.append("No critical issues detected. System appears to be running normally.")
        
        report.append("")
        report.append("=" * 60)
        report.append("End of report")
        
        return "\n".join(report)
    
    def save_report(self, filename="system_report.txt"):
        """Save the report to a file"""
        report = self.generate_report()
        with open(filename, 'w') as f:
            f.write(report)
        logging.info(f"Report saved to {filename}")
    
    def display_report(self):
        """Display the report on the console"""
        report = self.generate_report()
        print(report)
    
    def health_check(self):
        """Perform a quick health check and return status"""
        critical_issues = 0
        
        # Check memory usage
        if isinstance(self.system_info['memory_percent'], (int, float)) and self.system_info['memory_percent'] > 85:
            critical_issues += 1
        
        # Check disk space
        for disk in self.system_info['disks']:
            if disk['percent_used'] > 90:
                critical_issues += 1
        
        # Check CPU usage
        if isinstance(self.system_info['performance']['cpu_percent'], (int, float)) and self.system_info['performance']['cpu_percent'] > 90:
            critical_issues += 1
        
        return critical_issues

def parse_arguments():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(description='IT Resolution Bot - System Diagnostic Tool')
    parser.add_argument('--quick', action='store_true', help='Run quick diagnostics (skip intensive checks)')
    parser.add_argument('--full', action='store_true', help='Run full system analysis (default)')
    parser.add_argument('--health', action='store_true', help='Run basic health check only')
    parser.add_argument('--quiet', action='store_true', help='Run silently without display')
    parser.add_argument('--output', type=str, help='Specify output file for report')
    return parser.parse_args()

def main():
    """Main function to run the IT Resolution Bot"""
    args = parse_arguments()
    
    # Configure AI settings (set to None to disable cloud AI)
    cloud_ai_url = None  # Set your cloud AI endpoint URL here
    cloud_ai_key = None  # Set your cloud AI API key here
    
    bot = SystemCheckupBot(enable_ai=True, cloud_ai_url=cloud_ai_url, cloud_ai_key=cloud_ai_key)
    
    try:
        # Determine mode
        quick_mode = args.quick
        health_mode = args.health
        
        # Collect system information
        bot.collect_system_info(quick_mode=quick_mode)
        
        # Analyze the system
        bot.analyze_system(quick_mode=quick_mode)
        
        # Save historical data for trend analysis
        bot.save_historical_data()
        
        # Handle health check mode
        if health_mode:
            issues = bot.health_check()
            if issues == 0:
                print("SYSTEM HEALTH: OK - No critical issues detected")
            else:
                print(f"SYSTEM HEALTH: WARNING - {issues} critical issue(s) detected")
            return
        
        # Display the report unless in quiet mode
        if not args.quiet:
            bot.display_report()
        
        # Save the report to a file
        output_file = args.output if args.output else "system_report.txt"
        bot.save_report(output_file)
        
    except Exception as e:
        logging.error(f"Error during system checkup: {str(e)}")
        if not args.quiet:
            print(f"An error occurred: {str(e)}. Check the log file for details.")

if __name__ == "__main__":
    main()