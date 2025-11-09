#!/usr/bin/env python3
"""
Network Connectivity Monitor

This script continuously pings 8.8.8.8 and 1.1.1.1 and generates alerts
when at least 2 pings fail in a monitoring cycle.
"""

import subprocess
import time
import datetime
import logging
import sys
import platform
from typing import List, Tuple

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('ping_monitor.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

class PingMonitor:
    def __init__(self, targets: List[str] = None, ping_interval: int = 5, failure_threshold: int = 2):
        """
        Initialize the ping monitor.
        
        Args:
            targets: List of IP addresses to ping (default: ['8.8.8.8', '1.1.1.1'])
            ping_interval: Time in seconds between ping cycles
            failure_threshold: Number of failed pings to trigger an alert
        """
        self.targets = targets or ['8.8.8.8', '1.1.1.1']
        self.ping_interval = ping_interval
        self.failure_threshold = failure_threshold
        self.consecutive_failures = 0
        self.alert_active = False
        
        # Determine ping command based on OS
        self.ping_cmd = self._get_ping_command()
        
        logger.info(f"Initialized ping monitor for targets: {self.targets}")
        logger.info(f"Ping interval: {ping_interval}s, Failure threshold: {failure_threshold}")
    
    def _get_ping_command(self) -> List[str]:
        """Get the appropriate ping command for the current OS."""
        system = platform.system().lower()
        
        if system == "windows":
            # Windows ping: ping -n 1 -w 3000 <target>
            return ["ping", "-n", "1", "-w", "3000"]
        else:
            # Unix-like systems: ping -c 1 -W 3 <target>
            return ["ping", "-c", "1", "-W", "3"]
    
    def ping_target(self, target: str) -> bool:
        """
        Ping a single target and return success status.
        
        Args:
            target: IP address to ping
            
        Returns:
            True if ping successful, False otherwise
        """
        try:
            cmd = self.ping_cmd + [target]
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=10
            )
            
            success = result.returncode == 0
            
            if success:
                logger.debug(f"✓ Ping to {target} successful")
            else:
                logger.warning(f"✗ Ping to {target} failed")
                
            return success
            
        except subprocess.TimeoutExpired:
            logger.error(f"✗ Ping to {target} timed out")
            return False
        except Exception as e:
            logger.error(f"✗ Error pinging {target}: {e}")
            return False
    
    def ping_all_targets(self) -> Tuple[int, int]:
        """
        Ping all targets and return success/failure counts.
        
        Returns:
            Tuple of (successful_pings, failed_pings)
        """
        successful = 0
        failed = 0
        
        for target in self.targets:
            if self.ping_target(target):
                successful += 1
            else:
                failed += 1
        
        return successful, failed
    
    def generate_alert(self, failed_count: int, total_count: int):
        """Generate an alert for network connectivity issues."""
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        alert_msg = (
            f"🚨 NETWORK CONNECTIVITY ALERT 🚨\n"
            f"Time: {timestamp}\n"
            f"Failed pings: {failed_count}/{total_count}\n"
            f"Targets: {', '.join(self.targets)}\n"
            f"Consecutive failure cycles: {self.consecutive_failures}\n"
            f"{'=' * 50}"
        )
        
        logger.error(alert_msg)
        
        # You can extend this to send emails, SMS, or other notifications
        # For example:
        # self.send_email_alert(alert_msg)
        # self.send_slack_notification(alert_msg)
    
    def clear_alert(self):
        """Clear the alert when connectivity is restored."""
        if self.alert_active:
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            recovery_msg = (
                f"✅ NETWORK CONNECTIVITY RESTORED ✅\n"
                f"Time: {timestamp}\n"
                f"All targets are now reachable\n"
                f"{'=' * 50}"
            )
            logger.info(recovery_msg)
            self.alert_active = False
            self.consecutive_failures = 0
    
    def run_monitoring_cycle(self):
        """Run a single monitoring cycle."""
        successful, failed = self.ping_all_targets()
        total = len(self.targets)
        
        logger.info(f"Ping results: {successful} successful, {failed} failed out of {total} targets")
        
        if failed >= self.failure_threshold:
            self.consecutive_failures += 1
            
            if not self.alert_active:
                self.alert_active = True
                self.generate_alert(failed, total)
            else:
                logger.warning(f"Alert still active - consecutive failures: {self.consecutive_failures}")
        else:
            if self.alert_active:
                self.clear_alert()
            else:
                self.consecutive_failures = 0
    
    def start_monitoring(self):
        """Start continuous monitoring."""
        logger.info("Starting continuous ping monitoring...")
        logger.info("Press Ctrl+C to stop monitoring")
        
        try:
            while True:
                self.run_monitoring_cycle()
                time.sleep(self.ping_interval)
                
        except KeyboardInterrupt:
            logger.info("Monitoring stopped by user")
        except Exception as e:
            logger.error(f"Monitoring error: {e}")
        finally:
            logger.info("Ping monitoring terminated")

def main():
    """Main function to run the ping monitor."""
    print("Network Connectivity Monitor")
    print("=" * 40)
    
    # You can customize these parameters
    targets = ['8.8.8.8', '1.1.1.1']  # Google DNS and Cloudflare DNS
    ping_interval = 5  # seconds between ping cycles
    failure_threshold = 2  # number of failed pings to trigger alert
    
    monitor = PingMonitor(
        targets=targets,
        ping_interval=ping_interval,
        failure_threshold=failure_threshold
    )
    
    monitor.start_monitoring()

if __name__ == "__main__":
    main()
