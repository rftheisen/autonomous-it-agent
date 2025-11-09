import requests
import json
import sys
import os
import subprocess
import platform
import psutil
import time
from datetime import datetime
import logging
import re

class AutonomousITAgent:
    def __init__(self, model_name="it-helpdesk-mistral:latest"):
        self.model_name = model_name
        self.base_url = "http://localhost:11434"
        
        # Initialize system info first
        self.system_info = {}  # Initialize empty dict
        
        # Setup logging
        self.setup_logging()
        
        # Agentic capabilities
        self.user_preferences = self.load_user_preferences()
        self.action_history = []
        self.automation_level = self.user_preferences.get('automation_level', 'conservative')
        
        # Now get system info after logging is set up
        self.system_info = self.get_system_info()
        
        print("🤖 AUTONOMOUS IT AGENT INITIALIZED")
        print(f"📊 Model: {model_name}")
        print(f"⚙️  Automation Level: {self.automation_level}")
        print(f"💻 System: {self.system_info['os']} {self.system_info['os_version']}")
        print(f"🔧 CPU Cores: {self.system_info['cpu_count']}")
        print(f"💾 Memory: {self.system_info['memory_gb']} GB")
        print("=" * 60)
    
    def setup_logging(self):
        """Set up detailed logging"""
        logging.basicConfig(
            filename='it_agent_log.txt',
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger(__name__)
    
    def log_action(self, action, details=""):
        """Log actions with timestamp"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        message = f"[{timestamp}] {action}"
        if details:
            message += f" - {details}"
        print(f"📝 {message}")
        self.logger.info(message)
    
    def load_user_preferences(self):
        """Load user preferences for automation level"""
        try:
            with open('agent_preferences.json', 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            # Default preferences
            return {
                'automation_level': 'conservative',  # conservative, moderate, aggressive
                'auto_cleanup_temp': True,
                'auto_restart_services': False,
                'auto_update_drivers': False,
                'max_auto_actions': 3
            }
    
    def save_user_preferences(self):
        """Save user preferences"""
        with open('agent_preferences.json', 'w') as f:
            json.dump(self.user_preferences, f, indent=2)
    
    def get_cpu_info(self):
        """Get detailed CPU information including manufacturer"""
        print("  🔍 Analyzing CPU details...")
        
        try:
            # Get CPU info using wmic (Windows)
            if platform.system() == 'Windows':  # Use platform.system() instead of self.system_info
                result = subprocess.run(
                    ['wmic', 'cpu', 'get', 'name,manufacturer', '/format:csv'],
                    capture_output=True, 
                    text=True, 
                    timeout=5
                )
                
                if result.returncode == 0:
                    lines = result.stdout.strip().split('\n')
                    if len(lines) >= 2:
                        # Parse CSV output
                        headers = lines[1].split(',')
                        data = lines[2].split(',')
                        manufacturer = data[1].strip() if len(data) > 1 else "Unknown"
                        cpu_name = data[2].strip() if len(data) > 2 else "Unknown"
                        
                        print(f"  ✅ CPU Manufacturer: {manufacturer}")
                        print(f"  ✅ CPU Model: {cpu_name}")
                        
                        return {
                            'manufacturer': manufacturer,
                            'model': cpu_name,
                            'architecture': platform.machine()
                        }
        except:
            pass
        
        # Fallback to platform info
        return {
            'manufacturer': 'Unknown',
            'model': 'Unknown', 
            'architecture': platform.machine()
        }
    
    def get_system_info(self):
        """Gather and display system information"""
        print("\n🔍 Gathering system information...")
        
        # Get Windows version more accurately
        try:
            import winreg
            key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows NT\CurrentVersion")
            display_version = winreg.QueryValueEx(key, "DisplayVersion")[0]
            winreg.CloseKey(key)
            
            # Map display version to Windows name
            version_map = {
                "21H2": "Windows 11 21H2",
                "22H2": "Windows 11 22H2", 
                "23H2": "Windows 11 23H2"
            }
            
            os_version = version_map.get(display_version, f"Windows {display_version}")
        except:
            os_version = platform.version()
        
        info = {
            'os': platform.system(),
            'os_version': os_version,
            'architecture': platform.machine(),
            'cpu_count': os.cpu_count(),
            'memory_gb': round(psutil.virtual_memory().total / (1024**3), 2),
            'hostname': platform.node()
        }
        
        # Fix: Display just the constructed OS version, not "Windows Windows"
        print(f"  ✅ OS: {os_version}")
        print(f"  ✅ Architecture: {info['architecture']} (AMD64 = 64-bit x86)")
        
        # Get detailed CPU info
        cpu_info = self.get_cpu_info()
        info['cpu_info'] = cpu_info
        
        print(f"  ✅ CPU Cores: {info['cpu_count']}")
        print(f"  ✅ Memory: {info['memory_gb']} GB")
        print(f"  ✅ Hostname: {info['hostname']}")
        
        # Get connected drives
        connected_drives = self.get_connected_drives()
        info['connected_drives'] = connected_drives
        
        # Get GPU information
        gpu_info = self.get_gpu_info()
        info['gpu_info'] = gpu_info
        
        disk_info = self.get_disk_usage()
        info['disk_usage'] = disk_info
        
        return info
    
    def get_connected_drives(self):
        """Detect all connected storage drives"""
        print("  🔍 Scanning for connected storage drives...")
        
        drives = []
        try:
            if platform.system() == 'Windows':
                # Get all logical drives (C:, D:, E:, etc.)
                result = subprocess.run(
                    ['powershell', '-Command',
                     'Get-WmiObject Win32_LogicalDisk | Where-Object {$_.DriveType -eq 3} | Select-Object DeviceID, VolumeName, Size, FreeSpace, FileSystem | Format-Table -AutoSize'],
                    capture_output=True,
                    text=True,
                    timeout=10
                )
                
                if result.returncode == 0:
                    print("  📋 Connected Drives:")
                    lines = result.stdout.strip().split('\n')
                    
                    # Skip header lines and parse drive info
                    for line in lines[2:]:  # Skip headers
                        if line.strip():
                            parts = line.split()
                            if len(parts) >= 5:
                                drive_letter = parts[0]
                                volume_name = parts[1] if len(parts) > 1 else "Local Disk"
                                size_gb = round(int(parts[2]) / (1024**3), 2) if parts[2].isdigit() else 0
                                free_gb = round(int(parts[3]) / (1024**3), 2) if parts[3].isdigit() else 0
                                filesystem = parts[4] if len(parts) > 4 else "Unknown"
                                
                                usage_percent = round(((size_gb - free_gb) / size_gb) * 100, 1) if size_gb > 0 else 0
                                
                                drive_info = {
                                    'letter': drive_letter,
                                    'name': volume_name,
                                    'total_gb': size_gb,
                                    'free_gb': free_gb,
                                    'used_gb': round(size_gb - free_gb, 2),
                                    'usage_percent': usage_percent,
                                    'filesystem': filesystem
                                }
                                
                                drives.append(drive_info)
                                
                                # Display drive info
                                status = "🟢" if usage_percent < 80 else "🟡" if usage_percent < 90 else "🔴"
                                print(f"    {status} {drive_letter} - {volume_name} ({size_gb} GB total, {usage_percent}% used)")
                
                # Also check for physical drives
                print("  🔍 Checking physical drives...")
                physical_result = subprocess.run(
                    ['powershell', '-Command',
                     'Get-PhysicalDisk | Select-Object FriendlyName, MediaType, Size | Format-Table -AutoSize'],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                
                if physical_result.returncode == 0:
                    physical_lines = physical_result.stdout.strip().split('\n')
                    physical_drives = []
                    
                    for line in physical_lines[2:]:  # Skip headers
                        if line.strip() and len(line.split()) >= 3:
                            parts = line.split()
                            name = ' '.join(parts[:-2]) if len(parts) > 2 else 'Unknown Drive'
                            media_type = parts[-2] if len(parts) >= 2 else 'Unknown'
                            size_bytes = int(parts[-1]) if parts[-1].isdigit() else 0
                            size_gb = round(size_bytes / (1024**3), 2)
                            
                            physical_drives.append({
                                'name': name,
                                'type': media_type,
                                'size_gb': size_gb
                            })
                    
                    if physical_drives:
                        print("  💽 Physical Drives Detected:")
                        for drive in physical_drives:
                            print(f"    • {drive['name']} ({drive['type']}, {drive['size_gb']} GB)")
        
        except Exception as e:
            print(f"  ⚠️  Could not scan drives: {e}")
        
        return drives
    
    def get_gpu_info(self):
        """Detect GPU information"""
        print("  🔍 Detecting graphics processing units...")
        
        gpus = []
        try:
            if platform.system() == 'Windows':
                # Get GPU information using WMI
                result = subprocess.run(
                    ['powershell', '-Command',
                     'Get-WmiObject Win32_VideoController | Select-Object Name, DriverVersion, AdapterRAM, VideoModeDescription | Format-Table -AutoSize'],
                    capture_output=True,
                    text=True,
                    timeout=10
                )
                
                if result.returncode == 0:
                    lines = result.stdout.strip().split('\n')
                    
                    print("  🎮 Graphics Cards Detected:")
                    gpu_count = 0
                    
                    for line in lines[2:]:  # Skip headers
                        if line.strip():
                            parts = line.split()
                            if len(parts) >= 4:
                                gpu_count += 1
                                name = ' '.join(parts[:-3]) if len(parts) > 3 else 'Unknown GPU'
                                driver_version = parts[-3] if len(parts) >= 3 else 'Unknown'
                                ram_bytes = int(parts[-2]) if len(parts) >= 2 and parts[-2].isdigit() else 0
                                ram_gb = round(ram_bytes / (1024**3), 2) if ram_bytes > 0 else 0
                                resolution = parts[-1] if len(parts) >= 1 else 'Unknown'
                                
                                gpu_info = {
                                    'name': name,
                                    'driver_version': driver_version,
                                    'memory_gb': ram_gb,
                                    'resolution': resolution
                                }
                                
                                gpus.append(gpu_info)
                                
                                # Display GPU info
                                print(f"    🎨 GPU {gpu_count}: {name}")
                                if ram_gb > 0:
                                    print(f"       Memory: {ram_gb} GB")
                                if driver_version != 'Unknown':
                                    print(f"       Driver: {driver_version}")
                                if resolution != 'Unknown':
                                    print(f"       Resolution: {resolution}")
                
                # Check for integrated vs dedicated graphics
                if len(gpus) > 1:
                    print("  💡 Multiple GPUs detected - you may have both integrated and dedicated graphics")
                elif len(gpus) == 1:
                    gpu_name = gpus[0]['name'].upper()
                    if 'INTEL' in gpu_name or 'UHD' in gpu_name or 'INTEGRATED' in gpu_name:
                        print("  💡 Integrated graphics detected")
                    else:
                        print("  💡 Dedicated graphics card detected")
                else:
                    print("  ⚠️  No GPUs detected")
        
        except Exception as e:
            print(f"  ⚠️  Could not detect GPU information: {e}")
        
        return gpus
    
    def get_disk_usage(self):
        """Get detailed disk usage information"""
        print("  🔍 Analyzing disk usage...")
        
        try:
            disk = psutil.disk_usage('/')
            disk_capacity_gb = round(disk.total / (1024**3), 2)
            
            info = {
                'total_gb': disk_capacity_gb,
                'used_gb': round(disk.used / (1024**3), 2),
                'free_gb': round(disk.free / (1024**3), 2),
                'percent_used': disk.percent
            }
            
            print(f"  ✅ Disk Total: {info['total_gb']} GB")
            print(f"  ✅ Disk Used: {info['used_gb']} GB ({info['percent_used']}%)")
            print(f"  ✅ Disk Free: {info['free_gb']} GB")
            
            # Get drive type and pass disk capacity
            drive_type = self.get_drive_type(disk_capacity_gb)
            info['drive_type'] = drive_type
            
            if info['percent_used'] > 90:
                print("  ⚠️  WARNING: Disk usage is critically high!")
                if drive_type == 'SSD':
                    print("  💡 SSD tip: Consider moving large files to external storage")
                else:
                    print("  💡 HDD tip: Defragmentation may help, but consider upgrading")
            elif info['percent_used'] > 80:
                print("  ⚠️  WARNING: Disk usage is high")
                if drive_type == 'SSD':
                    print("  💡 SSD tip: Good candidate for storage cleanup")
                else:
                    print("  💡 HDD tip: Defragmentation recommended")
            
            return info
        except Exception as e:
            print(f"  ❌ Could not retrieve disk usage: {e}")
            return {'error': str(e), 'drive_type': 'Unknown'}
    
    def get_drive_type(self, disk_capacity_gb=None):
        """Detect if the system drive is SSD or HDD"""
        print("  🔍 Detecting drive type...")
        
        try:
            if platform.system() == 'Windows':
                # Use PowerShell to detect drive type
                result = subprocess.run(
                    ['powershell', '-Command', 
                     'Get-PhysicalDisk | Where-Object {$_.DeviceId -eq (Get-Disk | Where-Object {$_.IsSystem -eq $true}).Number} | Select-Object -ExpandProperty MediaType'],
                    capture_output=True,
                    text=True,
                    timeout=10
                )
                
                if result.returncode == 0:
                    drive_type = result.stdout.strip()
                    if drive_type == 'SSD':
                        print("  ✅ Drive Type: SSD (Solid State Drive)")
                        print("  💡 SSDs don't need defragmentation and perform better with different optimizations")
                        return 'SSD'
                    elif drive_type == 'HDD':
                        print("  ✅ Drive Type: HDD (Hard Disk Drive)")
                        print("  💡 HDDs benefit from regular defragmentation")
                        return 'HDD'
                    elif 'SSD' in drive_type.upper():
                        print("  ✅ Drive Type: SSD (Solid State Drive)")
                        return 'SSD'
                    elif 'HDD' in drive_type.upper():
                        print("  ✅ Drive Type: HDD (Hard Disk Drive)")
                        return 'HDD'
                
                # Fallback method using disk model
                print("  🔄 Using alternative detection method...")
                result = subprocess.run(
                    ['powershell', '-Command',
                     '(Get-WmiObject Win32_DiskDrive | Where-Object {$_.DeviceID -like "*DRIVE0"}).Model'],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                
                if result.returncode == 0:
                    model = result.stdout.strip().upper()
                    print(f"  📋 Drive Model: {model}")
                    
                    # Common SSD indicators in model names
                    ssd_keywords = ['SSD', 'NVME', 'M.2', 'PCIe', 'SATA-III']
                    hdd_keywords = ['HDD', 'SATA', 'ATA']
                    
                    if any(keyword in model for keyword in ssd_keywords):
                        print("  ✅ Drive Type: SSD (detected from model name)")
                        return 'SSD'
                    elif any(keyword in model for keyword in hdd_keywords):
                        print("  ✅ Drive Type: HDD (detected from model name)")
                        return 'HDD'
                    
                    # Check drive model for known SSD manufacturers
                    ssd_manufacturers = ['SAMSUNG', 'WESTERN', 'CRUCIAL', 'KINGSTON', 'INTEL', 'MICRON']
                    if any(mfg in model for mfg in ssd_manufacturers):
                        # Use the passed disk capacity or get it from psutil
                        if disk_capacity_gb is None:
                            try:
                                disk = psutil.disk_usage('/')
                                disk_capacity_gb = round(disk.total / (1024**3), 2)
                            except:
                                disk_capacity_gb = 0
                        
                        # Additional check for capacity - SSDs are typically smaller capacity for same price
                        if disk_capacity_gb < 2000:  # Less than 2TB
                            print("  ✅ Drive Type: Likely SSD (based on manufacturer and capacity)")
                            return 'SSD'
                    
                    # If we can't determine from model, check if it's a known HDD pattern
                    if 'ST' in model[:2]:  # Seagate pattern
                        print("  ✅ Drive Type: Likely HDD (Seagate drive detected)")
                        return 'HDD'
                    elif 'WD' in model[:2]:  # Western Digital pattern
                        print("  ✅ Drive Type: Likely HDD (Western Digital drive detected)")
                        return 'HDD'
        
        except Exception as e:
            print(f"  ⚠️  Could not determine drive type: {e}")
        
        print("  ❓ Drive Type: Unknown (will use conservative recommendations)")
        return 'Unknown'
    
    def run_system_command(self, command, description, requires_confirmation=True, timeout=30):
        """Safely run system commands with detailed logging"""
        print(f"\n🔧 ACTION: {description}")
        print(f"   Command: {command}")
        print(f"   Timeout: {timeout} seconds")
        
        self.log_action("COMMAND_INITIATED", f"{description} - {command}")
        
        if requires_confirmation:
            print("   ❓ Requires user confirmation")
            response = input("   Execute this command? (y/n): ").strip().lower()
            if response not in ['y', 'yes']:
                print("   ❌ Command cancelled by user")
                self.log_action("COMMAND_CANCELLED", "User declined execution")
                return False
            print("   ✅ User approved execution")
        
        print("   ⚙️  Executing command...")
        start_time = time.time()
        
        try:
            result = subprocess.run(
                command, 
                shell=True, 
                capture_output=True, 
                text=True, 
                timeout=timeout
            )
            
            execution_time = round(time.time() - start_time, 2)
            print(f"   ⏱️  Execution completed in {execution_time} seconds")
            
            if result.returncode == 0:
                print("   ✅ Command executed successfully")
                self.log_action("COMMAND_SUCCESS", f"Executed in {execution_time}s")
                
                if result.stdout.strip():
                    print("   📄 Output:")
                    for line in result.stdout.strip().split('\n'):
                        print(f"      {line}")
                
                return True
            else:
                print("   ❌ Command failed with return code:", result.returncode)
                self.log_action("COMMAND_FAILED", f"Return code: {result.returncode}")
                
                if result.stderr.strip():
                    print("   📄 Error output:")
                    for line in result.stderr.strip().split('\n'):
                        print(f"      {line}")
                
                return False
                
        except subprocess.TimeoutExpired:
            print(f"   ⏰ Command timed out after {timeout} seconds")
            self.log_action("COMMAND_TIMEOUT", f"Exceeded {timeout}s limit")
            return False
        except Exception as e:
            print(f"   ❌ Error executing command: {e}")
            self.log_action("COMMAND_ERROR", str(e))
            return False
    
    def diagnose_internet_connectivity(self):
        """Diagnose internet connectivity with detailed explanations"""
        print("\n🌐 INTERNET CONNECTIVITY DIAGNOSTIC")
        print("=" * 50)
        
        issues = []
        fixes_applied = []
        
        print("📡 Step 1: Testing basic connectivity to Google DNS (8.8.8.8)")
        print("   This checks if your computer can reach the internet at all")
        
        try:
            print("   🔍 Sending ping request...")
            result = subprocess.run(
                ['ping', '-n', '1', '8.8.8.8'] if platform.system() == 'Windows' 
                else ['ping', '-c', '1', '8.8.8.8'], 
                capture_output=True, 
                text=True, 
                timeout=10
            )
            
            if result.returncode == 0:
                print("   ✅ Ping successful - basic connectivity is working")
                print("   📊 Response received from 8.8.8.8")
            else:
                print("   ❌ Ping failed - no internet connectivity detected")
                print(f"   📊 Error code: {result.returncode}")
                issues.append("No internet connectivity detected")
                
                # Try to restart network adapter (Windows)
                if platform.system() == 'Windows':
                    print("\n🔧 Attempting automatic fix: Restart Wi-Fi adapter")
                    print("   This cycles the network interface to refresh the connection")
                    
                    print("   Step 1: Disabling Wi-Fi adapter...")
                    self.run_system_command(
                        'netsh interface set interface "Wi-Fi" admin=disabled',
                        "Disable Wi-Fi network adapter",
                        requires_confirmation=False
                    )
                    
                    print("   ⏳ Waiting 3 seconds for adapter to fully disable...")
                    time.sleep(3)
                    
                    print("   Step 2: Re-enabling Wi-Fi adapter...")
                    success = self.run_system_command(
                        'netsh interface set interface "Wi-Fi" admin=enabled',
                        "Re-enable Wi-Fi network adapter",
                        requires_confirmation=False
                    )
                    
                    if success:
                        print("   ✅ Wi-Fi adapter restarted successfully")
                        fixes_applied.append("Restarted Wi-Fi adapter")
                        
                        print("   🔍 Testing connectivity after fix...")
                        time.sleep(5)  # Wait for connection to establish
                        
                        test_result = subprocess.run(
                            ['ping', '-n', '1', '8.8.8.8'], 
                            capture_output=True, 
                            text=True, 
                            timeout=5
                        )
                        
                        if test_result.returncode == 0:
                            print("   ✅ Internet connectivity restored!")
                        else:
                            print("   ❌ Connectivity still not working after fix")
                    else:
                        print("   ❌ Could not restart Wi-Fi adapter")
        
        except subprocess.TimeoutExpired:
            print("   ⏰ Ping test timed out")
            issues.append("Internet connectivity test timed out")
        except Exception as e:
            print(f"   ❌ Error during connectivity test: {e}")
            issues.append(f"Connectivity test error: {e}")
        
        print("\n📋 DIAGNOSTIC SUMMARY:")
        print(f"   Issues Found: {len(issues)}")
        for issue in issues:
            print(f"   • {issue}")
        
        print(f"   Fixes Applied: {len(fixes_applied)}")
        for fix in fixes_applied:
            print(f"   • {fix}")
        
        return issues, fixes_applied
    
    def diagnose_disk_space(self):
        """Check disk space with detailed analysis"""
        print("\n💾 DISK SPACE DIAGNOSTIC")
        print("=" * 50)
        
        issues = []
        fixes_applied = []
        
        disk_info = self.system_info.get('disk_usage', {})
        
        if 'error' in disk_info:
            print("   ❌ Could not analyze disk space")
            issues.append("Disk analysis failed")
            return issues, fixes_applied
        
        print("📊 Current Disk Usage:")
        print(f"   Total Space: {disk_info['total_gb']} GB")
        print(f"   Used Space: {disk_info['used_gb']} GB")
        print(f"   Free Space: {disk_info['free_gb']} GB")
        print(f"   Usage Percentage: {disk_info['percent_used']}%")
        
        # Analyze usage levels
        if disk_info['percent_used'] > 95:
            print("   🚨 CRITICAL: Disk space is extremely low!")
            print("   💡 Impact: System may become unstable, unable to save files")
            issues.append(f"Critical disk space: {disk_info['percent_used']}% used")
        elif disk_info['percent_used'] > 90:
            print("   ⚠️  WARNING: Disk space is critically low")
            print("   💡 Impact: Limited space for updates and temporary files")
            issues.append(f"Very low disk space: {disk_info['percent_used']}% used")
        elif disk_info['percent_used'] > 80:
            print("   ⚠️  WARNING: Disk space is getting low")
            print("   💡 Impact: Consider cleaning up unnecessary files")
            issues.append(f"Low disk space: {disk_info['percent_used']}% used")
        else:
            print("   ✅ Disk space usage is within normal range")
        
        # Automated cleanup for Windows
        if disk_info['percent_used'] > 85 and platform.system() == 'Windows':
            print("\n🔧 ATTEMPTING AUTOMATIC CLEANUP")
            print("   This will remove temporary files and clear system caches")
            
            success = self.run_system_command(
                'del /q /f /s %TEMP%\\* 2>nul',
                "Clean Windows temporary files",
                requires_confirmation=True
            )
            
            if success:
                fixes_applied.append("Cleaned temporary files")
                print("   📊 Re-checking disk space after cleanup...")
                
                updated_disk = self.get_disk_usage()
                if updated_disk.get('percent_used', 100) < disk_info['percent_used']:
                    improvement = disk_info['percent_used'] - updated_disk['percent_used']
                    print(f"   ✅ Disk space improved by {improvement:.1f}%")
                else:
                    print("   ℹ️  No significant improvement in disk space")
        
        print("\n📋 DIAGNOSTIC SUMMARY:")
        print(f"   Issues Found: {len(issues)}")
        for issue in issues:
            print(f"   • {issue}")
        
        print(f"   Fixes Applied: {len(fixes_applied)}")
        for fix in fixes_applied:
            print(f"   • {fix}")
        
        return issues, fixes_applied
    
    def diagnose_performance(self):
        """Check system performance with detailed analysis"""
        print("\n⚡ SYSTEM PERFORMANCE DIAGNOSTIC")
        print("=" * 50)
        
        issues = []
        fixes_applied = []
        
        print("📊 Analyzing current system performance...")
        
        # CPU Analysis
        print("\n🔍 CPU ANALYSIS:")
        cpu_percent = psutil.cpu_percent(interval=2)
        print(f"   Current CPU Usage: {cpu_percent}%")
        
        if cpu_percent > 90:
            print("   🚨 CRITICAL: CPU usage is extremely high!")
            print("   💡 Impact: System is heavily loaded, may be unresponsive")
            issues.append(f"Critical CPU usage: {cpu_percent}%")
        elif cpu_percent > 80:
            print("   ⚠️  WARNING: CPU usage is very high")
            print("   💡 Impact: System performance may be slow")
            issues.append(f"High CPU usage: {cpu_percent}%")
        elif cpu_percent > 60:
            print("   ⚠️  WARNING: CPU usage is elevated")
            print("   💡 Impact: Some performance impact possible")
            issues.append(f"Elevated CPU usage: {cpu_percent}%")
        else:
            print("   ✅ CPU usage is within normal range")
        
        # Memory Analysis
        print("\n🔍 MEMORY ANALYSIS:")
        memory = psutil.virtual_memory()
        memory_percent = memory.percent
        memory_used_gb = round(memory.used / (1024**3), 2)
        memory_total_gb = round(memory.total / (1024**3), 2)
        
        print(f"   Memory Used: {memory_used_gb} GB / {memory_total_gb} GB")
        print(f"   Memory Usage: {memory_percent}%")
        
        if memory_percent > 95:
            print("   🚨 CRITICAL: Memory usage is extremely high!")
            print("   💡 Impact: System may crash or become unresponsive")
            issues.append(f"Critical memory usage: {memory_percent}%")
        elif memory_percent > 90:
            print("   ⚠️  WARNING: Memory usage is critically high")
            print("   💡 Impact: System performance severely impacted")
            issues.append(f"Very high memory usage: {memory_percent}%")
        elif memory_percent > 80:
            print("   ⚠️  WARNING: Memory usage is high")
            print("   💡 Impact: Some applications may be slow")
            issues.append(f"High memory usage: {memory_percent}%")
        else:
            print("   ✅ Memory usage is within normal range")
        
        print("\n📋 DIAGNOSTIC SUMMARY:")
        print(f"   Issues Found: {len(issues)}")
        for issue in issues:
            print(f"   • {issue}")
        
        print(f"   Fixes Applied: {len(fixes_applied)}")
        for fix in fixes_applied:
            print(f"   • {fix}")
        
        return issues, fixes_applied
    
    def send_message(self, message, stream=False):
        """Send a message to the Ollama model with verbose logging"""
        url = f"{self.base_url}/api/generate"
        
        # Enhanced system context with drive type
        drive_type = self.system_info.get('disk_usage', {}).get('drive_type', 'Unknown')
        
        system_context = f"""You are an expert IT help desk assistant with the ability to run diagnostics and apply fixes.

SYSTEM INFO:
- OS: {self.system_info['os']} {self.system_info['os_version']}
- CPU Cores: {self.system_info['cpu_count']}
- Memory: {self.system_info['memory_gb']} GB
- Disk Usage: {self.system_info.get('disk_usage', {}).get('percent_used', 'Unknown')}%
- Drive Type: {drive_type}

DRIVE-TYPE SPECIFIC ADVICE:
- If drive is SSD: Never recommend defragmentation, focus on TRIM optimization
- If drive is HDD: Defragmentation is beneficial, focus on mechanical optimization
- If drive is Unknown: Give conservative advice that works for both types

You can:
1. Diagnose issues by running system checks
2. Apply automated fixes for common problems
3. Provide step-by-step guidance tailored to drive type
4. Escalate complex issues to human experts

Always prioritize safety and ask for user consent before making changes."""
        
        prompt = f"{system_context}\n\nUser: {message}\nAssistant:"
        
        payload = {
            "model": self.model_name,
            "prompt": prompt,
            "stream": stream,
            "options": {
                "temperature": 0.7,
                "top_p": 0.9,
                "top_k": 40,
                "num_predict": 512
            }
        }
        
        print(f"\n🤖 AI ANALYSIS:")
        print("   Sending query to Mistral 7B model...")
        print(f"   Model: {self.model_name}")
        print(f"   Prompt length: {len(prompt)} characters")
        
        try:
            response = requests.post(url, json=payload)
            response.raise_for_status()
            
            if stream:
                print("   Receiving streaming response...")
                full_response = ""
                for line in response.iter_lines():
                    if line:
                        chunk = json.loads(line.decode('utf-8'))
                        if 'response' in chunk:
                            print(chunk['response'], end='', flush=True)
                            full_response += chunk['response']
                        if chunk.get('done', False):
                            break
                print()
                print("   ✅ AI response completed")
                return full_response
            else:
                result = response.json()
                return result.get('response', '')
                
        except requests.exceptions.RequestException as e:
            print(f"   ❌ Error communicating with Ollama: {e}")
            return None
    
    def handle_issue(self, issue_type, user_input):
        """Handle specific types of issues with automated diagnostics and fixes"""
        print(f"\n🎯 DETECTED ISSUE TYPE: {issue_type.upper()}")
        print("   Analyzing user input for keywords and patterns...")
        
        if "internet" in user_input.lower() or "connect" in user_input.lower() or "wifi" in user_input.lower():
            print("   🔍 Identified: Internet/Network connectivity issue")
            self.diagnose_internet_connectivity()
            
        elif "slow" in user_input.lower() or "performance" in user_input.lower() or "lag" in user_input.lower():
            print("   🔍 Identified: System performance issue")
            self.diagnose_performance()
            
        elif "disk" in user_input.lower() or "space" in user_input.lower() or "storage" in user_input.lower():
            print("   🔍 Identified: Disk space issue")
            self.diagnose_disk_space()
        else:
            print("   🔍 Issue type: General inquiry - proceeding with AI analysis")
    
    def classify_user_intent(self, user_input):
        """Classify user intent: information, action_request, or confirmation"""
        intent_patterns = {
            'action_request': [
                r'please\s+(do|run|execute|perform|fix|clean|optimize)',
                r'can\s+you\s+(do|run|execute|perform|fix|clean|optimize)',
                r'i\s+want\s+you\s+to',
                r'go\s+ahead\s+and',
                r'automatically\s+',
                r'just\s+do\s+it',
                r'fix\s+it',
                r'clean\s+up',
                r'optimize\s+my',
                r'run\s+maintenance'
            ],
            'confirmation': [
                r'yes',
                r'okay',
                r'sure',
                r'go\s+ahead',
                r'proceed',
                r'confirm',
                r'approve'
            ],
            'information': [
                r'what\s+(is|are|should)',
                r'how\s+(do|can|to)',
                r'explain',
                r'tell\s+me',
                r'show\s+me'
            ]
        }
        
        user_lower = user_input.lower()
        
        for intent, patterns in intent_patterns.items():
            for pattern in patterns:
                if re.search(pattern, user_lower):
                    return intent
        
        # Default to information if no clear intent
        return 'information'
    
    def plan_actions(self, user_input):
        """Plan a sequence of actions based on user request"""
        print("\n🎯 PLANNING ACTIONS...")
        actions = []
        
        # Parse user request and create action plan
        if "clean" in user_input.lower() and "temp" in user_input.lower():
            actions.append({
                'type': 'cleanup_temp',
                'description': 'Clean temporary files and system cache',
                'command': 'del /q /f /s %TEMP%\\* 2>nul',
                'requires_confirmation': self.automation_level == 'conservative',
                'risk_level': 'low'
            })
            
        if "optimize" in user_input.lower() and "disk" in user_input.lower():
            drive_type = self.system_info.get('disk_usage', {}).get('drive_type', 'Unknown')
            if drive_type == 'HDD':
                actions.append({
                    'type': 'defragment',
                    'description': 'Defragment hard drive for better performance',
                    'command': 'defrag C: /O',
                    'requires_confirmation': True,
                    'risk_level': 'medium'
                })
        
        if "restart" in user_input.lower() and "network" in user_input.lower():
            actions.append({
                'type': 'restart_network',
                'description': 'Restart network adapters to refresh connectivity',
                'command': 'netsh interface set interface "Wi-Fi" admin=disabled && timeout /t 3 && netsh interface set interface "Wi-Fi" admin=enabled',
                'requires_confirmation': self.automation_level == 'conservative',
                'risk_level': 'low'
            })
        
        if "update" in user_input.lower():
            actions.append({
                'type': 'check_updates',
                'description': 'Check for Windows updates',
                'command': 'powershell -Command "Get-WindowsUpdate"',
                'requires_confirmation': False,
                'risk_level': 'low'
            })
        
        return actions
    
    def execute_action_plan(self, actions):
        """Execute a planned sequence of actions"""
        print(f"\n⚡ EXECUTING ACTION PLAN ({len(actions)} actions)")
        print("=" * 50)
        
        completed_actions = []
        failed_actions = []
        
        for i, action in enumerate(actions, 1):
            print(f"\n🔧 Action {i}/{len(actions)}: {action['description']}")
            print(f"   Type: {action['type']}")
            print(f"   Risk Level: {action['risk_level']}")
            
            if action['requires_confirmation']:
                response = input("   Execute this action? (y/n): ").strip().lower()
                if response not in ['y', 'yes']:
                    print("   ⏭️  Action skipped by user")
                    continue
            
            print("   ⚙️  Executing...")
            success = self.run_system_command(
                action['command'],
                action['description'],
                requires_confirmation=False
            )
            
            if success:
                completed_actions.append(action['description'])
                self.action_history.append({
                    'timestamp': datetime.now().isoformat(),
                    'action': action['description'],
                    'status': 'completed',
                    'risk_level': action['risk_level']
                })
            else:
                failed_actions.append(action['description'])
                self.action_history.append({
                    'timestamp': datetime.now().isoformat(),
                    'action': action['description'],
                    'status': 'failed',
                    'risk_level': action['risk_level']
                })
        
        print("\n📊 ACTION PLAN SUMMARY:")
        print(f"   ✅ Completed: {len(completed_actions)}")
        for action in completed_actions:
            print(f"      • {action}")
        
        if failed_actions:
            print(f"   ❌ Failed: {len(failed_actions)}")
            for action in failed_actions:
                print(f"      • {action}")
        
        return len(completed_actions), len(failed_actions)
    
    def set_automation_level(self, level):
        """Set the automation level"""
        valid_levels = ['conservative', 'moderate', 'aggressive']
        if level in valid_levels:
            self.automation_level = level
            self.user_preferences['automation_level'] = level
            self.save_user_preferences()
            print(f"⚙️  Automation level set to: {level}")
            
            if level == 'conservative':
                print("   ℹ️  Will ask for confirmation before most actions")
            elif level == 'moderate':
                print("   ℹ️  Will automatically perform safe actions")
            elif level == 'aggressive':
                print("   ℹ️  Will perform most actions automatically")
        else:
            print(f"❌ Invalid level. Choose from: {', '.join(valid_levels)}")
    
    def show_automation_menu(self):
        """Show automation settings menu"""
        print("\n⚙️  AUTOMATION SETTINGS")
        print("=" * 30)
        print(f"Current Level: {self.automation_level}")
        print("\nAvailable Levels:")
        print("• conservative - Ask before most actions")
        print("• moderate - Auto-perform safe actions")
        print("• aggressive - Auto-perform most actions")
        print("\nCommands:")
        print("• 'set conservative' - Most cautious approach")
        print("• 'set moderate' - Balanced automation")
        print("• 'set aggressive' - Maximum automation")
        print("• 'show history' - View recent actions")
    
    def interactive_chat(self):
        """Enhanced interactive chat with agentic capabilities"""
        print("\n🤖 AUTONOMOUS IT HELP DESK AGENT")
        print("=" * 60)
        print("I can:")
        print("• 🔍 Diagnose system issues automatically")
        print("• 🔧 Execute fixes and optimizations")
        print("• 📊 Provide detailed system analysis")
        print("• ⚙️  Learn your automation preferences")
        print("\nCommands:")
        print("• 'quit' - Exit the agent")
        print("• 'system' - Show detailed system information")
        print("• 'automation' - Configure automation settings")
        print("• 'history' - Show recent actions")
        print("• 'do [action]' - Execute specific actions")
        print("\nTry saying things like:")
        print("• 'Please clean up my temporary files'")
        print("• 'Optimize my system performance'")
        print("• 'Fix my internet connection'")
        print("=" * 60)
        
        session_start = datetime.now()
        interactions = 0
        
        while True:
            user_input = input("\n👤 USER INPUT: ").strip()
            interactions += 1
            
            print(f"\n🔄 INTERACTION #{interactions}")
            print(f"   Timestamp: {datetime.now().strftime('%H:%M:%S')}")
            
            # Handle special commands
            if user_input.lower() in ['quit', 'exit', 'bye']:
                session_duration = datetime.now() - session_start
                print("\n👋 SESSION SUMMARY:")
                print(f"   Duration: {session_duration}")
                print(f"   Interactions: {interactions}")
                print(f"   Actions Taken: {len(self.action_history)}")
                print("   Preferences saved automatically")
                break
            
            if user_input.lower() == 'system':
                self.show_system_info()
                continue
            
            if user_input.lower() == 'automation':
                self.show_automation_menu()
                continue
            
            if user_input.lower() == 'history':
                self.show_action_history()
                continue
            
            if user_input.lower().startswith('set '):
                level = user_input.lower().split('set ')[1].strip()
                self.set_automation_level(level)
                continue
            
            if not user_input:
                print("   ⚠️  Empty input detected")
                continue
            
            # Classify user intent
            intent = self.classify_user_intent(user_input)
            print(f"   🎯 Detected Intent: {intent.upper()}")
            
            if intent == 'action_request':
                print("   🚀 ACTION REQUEST DETECTED - Planning execution...")
                
                # Plan and execute actions
                actions = self.plan_actions(user_input)
                
                if actions:
                    completed, failed = self.execute_action_plan(actions)
                    print(f"\n✅ Successfully completed {completed} actions")
                    
                    if failed > 0:
                        print(f"⚠️  {failed} actions failed - check logs for details")
                else:
                    print("   ❓ No specific actions identified from your request")
                    print("   💡 Try being more specific (e.g., 'clean temp files', 'optimize disk')")
                    
            elif intent == 'confirmation':
                print("   ✅ CONFIRMATION RECEIVED")
                # Handle confirmations for pending actions
                
            else:
                # Information request - provide analysis
                print("   🔍 INFORMATION REQUEST - Analyzing...")
                self.handle_issue("auto", user_input)
                
                # Get AI response
                print("\n🤖 AI ASSISTANT RESPONSE:")
                response = self.send_message(user_input, stream=True)
                
                if response is None:
                    print("❌ Error occurred. Please check your Ollama setup.")
                    break
            
            self.log_action("INTERACTION_COMPLETED", f"Intent: {intent} - {user_input[:50]}...")
    
    def show_system_info(self):
        """Show comprehensive system information"""
        print("\n💻 SYSTEM INFORMATION")
        print("=" * 40)
        
        print(f"OS: {self.system_info['os_version']}")
        print(f"Architecture: {self.system_info['architecture']}")
        print(f"CPU Cores: {self.system_info['cpu_count']}")
        print(f"Memory: {self.system_info['memory_gb']} GB")
        print(f"Hostname: {self.system_info['hostname']}")
        
        # Disk info
        disk_info = self.system_info.get('disk_usage', {})
        if disk_info:
            print("\n💾 System Drive:")
            print(f"  Total: {disk_info.get('total_gb', 'Unknown')} GB")
            print(f"  Used: {disk_info.get('used_gb', 'Unknown')} GB")
            print(f"  Free: {disk_info.get('free_gb', 'Unknown')} GB")
            print(f"  Usage: {disk_info.get('percent_used', 'Unknown')}%")
            print(f"  Type: {disk_info.get('drive_type', 'Unknown')}")
        
        # Connected drives
        drives = self.system_info.get('connected_drives', [])
        if drives:
            print("\n💽 Connected Drives:")
            for drive in drives[:5]:  # Show first 5 drives
                status = "🟢" if drive.get('usage_percent', 0) < 80 else "🟡" if drive.get('usage_percent', 0) < 90 else "🔴"
                print(f"  {status} {drive.get('letter', 'Unknown')}: {drive.get('name', 'Unknown')} ({drive.get('total_gb', 0):.0f} GB)")
        
        # GPU info
        gpus = self.system_info.get('gpu_info', [])
        if gpus:
            print("\n🎮 Graphics:")
            for i, gpu in enumerate(gpus):
                print(f"  GPU {i+1}: {gpu.get('name', 'Unknown')}")
                if gpu.get('memory_gb', 0) > 0:
                    print(f"    Memory: {gpu['memory_gb']:.1f} GB")
    
    def show_action_history(self):
        """Show recent action history"""
        print("\n📋 RECENT ACTION HISTORY")
        print("=" * 30)
        
        if not self.action_history:
            print("No actions taken yet in this session")
            return
        
        for i, action in enumerate(self.action_history[-10:], 1):  # Last 10 actions
            timestamp = datetime.fromisoformat(action['timestamp']).strftime("%H:%M:%S")
            status_icon = "✅" if action['status'] == 'completed' else "❌"
            risk_icon = "🟢" if action['risk_level'] == 'low' else "🟡" if action['risk_level'] == 'medium' else "🔴"
            
            print(f"{i}. [{timestamp}] {status_icon} {action['action']}")
            print(f"   Risk Level: {risk_icon} {action['risk_level']}")

def main():
    print("🚀 Starting Autonomous IT Help Desk Agent...")
    
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        print("🧪 Running diagnostic tests...")
        agent = AutonomousITAgent()
        print("   ✅ Agent initialization test passed!")
        
    else:
        agent = AutonomousITAgent()
        agent.interactive_chat()

if __name__ == "__main__":
    main()