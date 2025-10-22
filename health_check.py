#!/usr/bin/env python3
"""
Enhanced Update Detection System for IT Resolution Bot
Comprehensive system update checking across all sources
"""

import psutil
import platform
import socket
import os
import json
import logging
import requests
from datetime import datetime, timedelta
import winreg
import subprocess
import re
import win32com.client
import xml.etree.ElementTree as ET
from typing import List, Dict, Any

class AdvancedUpdateChecker:
    def __init__(self):
        self.update_sources = {
            'windows': [],
            'drivers': [],
            'software': [],
            'security': [],
            'optional': []
        }
        self.system_info = {}
        
    def _bytes_to_gb(self, bytes):
        """Convert bytes to gigabytes"""
        return round(bytes / (1024 ** 3), 2)
    
    def collect_system_info(self):
        """Collect comprehensive system information"""
        try:
            self.system_info = {
                'timestamp': datetime.now().isoformat(),
                'hostname': socket.gethostname(),
                'os_name': platform.system(),
                'os_version': platform.version(),
                'os_release': platform.release(),
                'architecture': platform.machine(),
                'processor': platform.processor(),
                'cpu_cores': psutil.cpu_count(logical=True),
                'cpu_physical_cores': psutil.cpu_count(logical=False),
                'cpu_usage': psutil.cpu_percent(interval=1),
                'memory_total': self._bytes_to_gb(psutil.virtual_memory().total),
                'memory_used': self._bytes_to_gb(psutil.virtual_memory().used),
                'memory_percent': psutil.virtual_memory().percent,
                'disk_total': self._bytes_to_gb(psutil.disk_usage('/').total),
                'disk_used': self._bytes_to_gb(psutil.disk_usage('/').used),
                'disk_percent': psutil.disk_usage('/').percent
            }
        except Exception as e:
            print(f"Error collecting system info: {e}")
    
    def check_windows_update_service(self):
        """Check Windows Update service status"""
        try:
            for service in psutil.win_service_iter():
                if 'wuauserv' in service.name().lower():
                    return service.status() == 'running'
        except:
            return False
        return False
    
    def get_windows_update_history(self):
        """Get Windows Update history using COM interface"""
        updates = []
        try:
            update_session = win32com.client.Dispatch("Microsoft.Update.Session")
            update_searcher = update_session.CreateUpdateSearcher()
            
            # Search for all updates
            search_result = update_searcher.Search("IsInstalled=1")
            
            for update in search_result.Updates:
                updates.append({
                    'title': update.Title,
                    'description': update.Description,
                    'kb_number': self._extract_kb_number(update.Title),
                    'installation_date': str(update.LastDeploymentChangeTime) if update.LastDeploymentChangeTime else 'Unknown',
                    'type': 'Security' if update.IsSecurity else 'Optional'
                })
                
        except Exception as e:
            print(f"Windows Update history error: {e}")
            
        return updates
    
    def _extract_kb_number(self, title):
        """Extract KB number from update title"""
        match = re.search(r'KB\d+', title)
        return match.group(0) if match else 'N/A'
    
    def check_available_windows_updates(self):
        """Check for available Windows updates"""
        available_updates = []
        try:
            update_session = win32com.client.Dispatch("Microsoft.Update.Session")
            update_searcher = update_session.CreateUpdateSearcher()
            
            # Check for available updates
            search_result = update_searcher.Search("IsInstalled=0 and IsHidden=0")
            
            for update in search_result.Updates:
                available_updates.append({
                    'title': update.Title,
                    'size': self._bytes_to_gb(update.MaxDownloadSize) if update.MaxDownloadSize else 'Unknown',
                    'priority': 'High' if update.IsSecurity else 'Optional',
                    'kb_number': self._extract_kb_number(update.Title)
                })
                
        except Exception as e:
            print(f"Available updates check error: {e}")
            
        return available_updates
    
    def check_driver_updates(self):
        """Check for driver updates using multiple methods"""
        driver_updates = []
        
        # Method 1: Check using WMIC
        try:
            result = subprocess.run([
                'wmic', 'path', 'win32_pnpsigneddriver', 
                'get', 'DeviceName,DriverVersion,DriverDate,InfName', '/format:csv'
            ], capture_output=True, text=True, timeout=15)
            
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                for line in lines[1:]:  # Skip header
                    if line.strip():
                        parts = line.split(',')
                        if len(parts) >= 4:
                            driver_updates.append({
                                'device': parts[0],
                                'version': parts[1],
                                'date': parts[2],
                                'inf_file': parts[3],
                                'source': 'WMIC'
                            })
        except:
            pass
        
        # Method 2: Check device manager info
        try:
            result = subprocess.run([
                'powershell', 
                'Get-WmiObject Win32_PnPSignedDriver | Select-Object DeviceName, DriverVersion, Manufacturer | ConvertTo-Json'
            ], capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0:
                drivers = json.loads(result.stdout)
                for driver in drivers:
                    driver_updates.append({
                        'device': driver.get('DeviceName', 'N/A'),
                        'version': driver.get('DriverVersion', 'N/A'),
                        'manufacturer': driver.get('Manufacturer', 'N/A'),
                        'source': 'PowerShell'
                    })
        except:
            pass
            
        return driver_updates
    
    def check_software_updates(self):
        """Check for software updates from various sources"""
        software_list = []
        
        # Check installed programs from registry
        try:
            # 64-bit programs
            reg_paths = [
                r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall",
                r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"
            ]
            
            for reg_path in reg_paths:
                try:
                    reg = winreg.ConnectRegistry(None, winreg.HKEY_LOCAL_MACHINE)
                    key = winreg.OpenKey(reg, reg_path)
                    
                    for i in range(winreg.QueryInfoKey(key)[0]):
                        try:
                            subkey_name = winreg.EnumKey(key, i)
                            subkey = winreg.OpenKey(key, subkey_name)
                            
                            name = winreg.QueryValueEx(subkey, "DisplayName")[0]
                            version = winreg.QueryValueEx(subkey, "DisplayVersion")[0] if winreg.QueryValueEx(subkey, "DisplayVersion") else "N/A"
                            publisher = winreg.QueryValueEx(subkey, "Publisher")[0] if winreg.QueryValueEx(subkey, "Publisher") else "N/A"
                            
                            software_list.append({
                                'name': name,
                                'version': version,
                                'publisher': publisher,
                                'source': 'Registry'
                            })
                            
                            winreg.CloseKey(subkey)
                        except:
                            continue
                            
                    winreg.CloseKey(key)
                except:
                    continue
                    
        except Exception as e:
            print(f"Software registry check error: {e}")
        
        # Check running processes for common software
        common_software = [
            'chrome', 'firefox', 'python', 'java', 'node', 'vscode', 
            'git', 'docker', 'postman', 'slack', 'teams', 'zoom',
            'adobe', 'office', 'word', 'excel', 'powerpoint'
        ]
        
        try:
            for proc in psutil.process_iter(['name']):
                proc_name = proc.info['name'].lower()
                for software in common_software:
                    if software in proc_name:
                        software_list.append({
                            'name': proc_name,
                            'version': 'Running',
                            'publisher': 'Process',
                            'source': 'Process Monitor'
                        })
                        break
        except:
            pass
            
        return software_list
    
    def check_security_updates(self):
        """Check for security-related updates"""
        security_updates = []
        
        # Check Windows Defender status
        try:
            result = subprocess.run([
                'powershell', 
                'Get-MpComputerStatus | Select-Object AntivirusEnabled, AntispywareEnabled, RealTimeProtectionEnabled | ConvertTo-Json'
            ], capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0:
                defender_status = json.loads(result.stdout)
                security_updates.append({
                    'type': 'Windows Defender',
                    'status': 'Enabled' if defender_status['AntivirusEnabled'] else 'Disabled',
                    'details': 'Real-time protection: ' + ('Enabled' if defender_status['RealTimeProtectionEnabled'] else 'Disabled')
                })
        except:
            pass
        
        # Check firewall status
        try:
            result = subprocess.run([
                'netsh', 'advfirewall', 'show', 'allprofiles', 'state'
            ], capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0:
                firewall_output = result.stdout
                security_updates.append({
                    'type': 'Firewall',
                    'status': 'Enabled' if 'ON' in firewall_output else 'Disabled',
                    'details': firewall_output[:100] + '...'
                })
        except:
            pass
            
        return security_updates
    
    def check_network_updates(self):
        """Check network-related updates and configurations"""
        network_info = []
        
        try:
            # Check network interfaces
            interfaces = psutil.net_if_addrs()
            for interface, addrs in interfaces.items():
                for addr in addrs:
                    if addr.family == socket.AF_INET:
                        network_info.append({
                            'interface': interface,
                            'ip_address': addr.address,
                            'netmask': addr.netmask,
                            'type': 'IPv4'
                        })
        except:
            pass
            
        return network_info
    
    def comprehensive_update_scan(self):
        """Perform comprehensive update scan across all sources"""
        print("🔍 Scanning for updates across all system components...")
        print("⏳ This may take a few moments...")
        
        self.collect_system_info()
        
        results = {
            'system_info': self.system_info,
            'windows_updates': {
                'available': self.check_available_windows_updates(),
                'history': self.get_windows_update_history()[:10],  # Last 10 updates
                'service_status': self.check_windows_update_service()
            },
            'driver_updates': self.check_driver_updates()[:15],  # First 15 drivers
            'software_inventory': self.check_software_updates()[:20],  # First 20 software
            'security_status': self.check_security_updates(),
            'network_info': self.check_network_updates(),
            'scan_timestamp': datetime.now().isoformat()
        }
        
        return results
    
    def display_comprehensive_report(self, results):
        """Display comprehensive update report"""
        print(f"\n{'='*80}")
        print(f"           🤖 COMPREHENSIVE SYSTEM UPDATE REPORT")
        print(f"{'='*80}")
        
        # System Overview
        print(f"📊 SYSTEM OVERVIEW:")
        print(f"   Hostname: {results['system_info']['hostname']}")
        print(f"   OS: {results['system_info']['os_name']} {results['system_info']['os_release']}")
        print(f"   CPU: {results['system_info']['cpu_usage']}% | Cores: {results['system_info']['cpu_cores']}")
        print(f"   Memory: {results['system_info']['memory_percent']}% used")
        print(f"   Disk: {results['system_info']['disk_percent']}% used")
        print(f"{'-'*80}")
        
        # Windows Updates
        print(f"🔄 WINDOWS UPDATES:")
        print(f"   Update Service: {'✅ Running' if results['windows_updates']['service_status'] else '❌ Stopped'}")
        print(f"   Available Updates: {len(results['windows_updates']['available'])}")
        
        for update in results['windows_updates']['available'][:5]:  # Show first 5
            print(f"     • {update['title']} ({update['kb_number']}) - {update['priority']}")
        
        if len(results['windows_updates']['available']) > 5:
            print(f"     ... and {len(results['windows_updates']['available']) - 5} more")
        print(f"{'-'*80}")
        
        # Driver Information
        print(f"🎮 DRIVERS:")
        print(f"   Total drivers detected: {len(results['driver_updates'])}")
        unique_drivers = {}
        for driver in results['driver_updates']:
            if driver['device'] not in unique_drivers:
                unique_drivers[driver['device']] = driver
        
        for driver in list(unique_drivers.values())[:5]:  # Show first 5 unique
            print(f"     • {driver['device']} (v{driver['version']})")
        print(f"{'-'*80}")
        
        # Software Inventory
        print(f"📦 SOFTWARE INVENTORY:")
        print(f"   Installed programs: {len(results['software_inventory'])}")
        
        for software in results['software_inventory'][:5]:  # Show first 5
            print(f"     • {software['name']} (v{software['version']})")
        
        if len(results['software_inventory']) > 5:
            print(f"     ... and {len(results['software_inventory']) - 5} more")
        print(f"{'-'*80}")
        
        # Security Status
        print(f"🔒 SECURITY STATUS:")
        for security in results['security_status']:
            status_emoji = "✅" if 'Enabled' in security['status'] else "⚠️"
            print(f"     {status_emoji} {security['type']}: {security['status']}")
        print(f"{'-'*80}")
        
        # Recommendations
        print(f"💡 RECOMMENDATIONS:")
        if not results['windows_updates']['service_status']:
            print("   • Start Windows Update service")
        if len(results['windows_updates']['available']) > 0:
            print("   • Install available Windows updates")
        if len(results['driver_updates']) > 50:  # Arbitrary threshold
            print("   • Consider checking for driver updates")
        
        print(f"{'='*80}")
        print(f"Scan completed at: {results['scan_timestamp']}")
        print(f"{'='*80}")
        
        return results

def main():
    """Main function"""
    print("🤖 Starting Comprehensive System Update Scan...")
    
    checker = AdvancedUpdateChecker()
    results = checker.comprehensive_update_scan()
    checker.display_comprehensive_report(results)
    
    # Save results to file
    try:
        with open('update_report.json', 'w') as f:
            json.dump(results, f, indent=2)
        print("📁 Report saved as 'update_report.json'")
    except:
        print("⚠️  Could not save report file")
    
    return results

if __name__ == "__main__":
    main()