from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
import subprocess
import json
import re
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import os
import sys

app = Flask(__name__)
CORS(app)

# Directory for storing reports
REPORTS_DIR = 'reports'
if not os.path.exists(REPORTS_DIR):
    os.makedirs(REPORTS_DIR)

def log_output(message):
    """Log output to console only"""
    print(message)
    sys.stdout.flush()

def run_nmap_scan(ip):
    """Run nmap scan on the target IP with detailed output"""
    try:
        log_output(f"[NMAP] Starting comprehensive scan on {ip}")
        log_output(f"[NMAP] Command: nmap -sV -sC -O -A --script=vuln -p 1-1000 {ip}")
        
        # Check if nmap is installed
        check_nmap = subprocess.run(['which', 'nmap'], capture_output=True, text=True)
        if check_nmap.returncode != 0:
            log_output("[NMAP] WARNING: Nmap not found! Using mock data...")
            log_output("[NMAP] Install nmap: sudo apt install nmap (Ubuntu) or brew install nmap (Mac)")
            return generate_mock_nmap_output(ip)
        
        log_output("[NMAP] Nmap found, initiating scan...")
        log_output("[NMAP] This may take several minutes...")
        
        # Run comprehensive nmap scan
        process = subprocess.Popen(
            ['nmap', '-sV', '-sC', '-O', '-A', '--script=vuln', '-p', '1-1000', ip],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
            universal_newlines=True
        )
        
        output_lines = []
        # Stream output in real-time
        for line in iter(process.stdout.readline, ''):
            if line:
                log_output(f"[NMAP] {line.rstrip()}")
                output_lines.append(line)
        
        process.wait()
        
        if process.returncode != 0:
            error = process.stderr.read()
            log_output(f"[NMAP] ERROR: {error}")
            log_output("[NMAP] Note: Some scans require sudo/root privileges")
            log_output("[NMAP] Try running: sudo python app.py")
        
        result = ''.join(output_lines)
        log_output(f"[NMAP] Scan completed for {ip}")
        return result if result else generate_mock_nmap_output(ip)
        
    except FileNotFoundError:
        log_output("[NMAP] ERROR: Nmap not installed!")
        log_output("[NMAP] Using mock data for demonstration")
        return generate_mock_nmap_output(ip)
    except Exception as e:
        log_output(f"[NMAP] ERROR: {str(e)}")
        return generate_mock_nmap_output(ip)

def run_nikto_scan(ip):
    """Run nikto scan on the target IP"""
    try:
        log_output(f"[NIKTO] Starting web vulnerability scan on {ip}")
        log_output(f"[NIKTO] Command: nikto -h http://{ip}")
        
        # Check if nikto is installed
        check_nikto = subprocess.run(['which', 'nikto'], capture_output=True, text=True)
        if check_nikto.returncode != 0:
            log_output("[NIKTO] WARNING: Nikto not found! Using mock data...")
            log_output("[NIKTO] Install nikto: sudo apt install nikto (Ubuntu) or brew install nikto (Mac)")
            return generate_mock_nikto_output(ip)
        
        log_output("[NIKTO] Nikto found, initiating web scan...")
        
        # Run nikto scan
        process = subprocess.Popen(
            ['nikto', '-h', f'http://{ip}', '-Format', 'txt'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
            universal_newlines=True
        )
        
        output_lines = []
        # Stream output in real-time
        for line in iter(process.stdout.readline, ''):
            if line:
                log_output(f"[NIKTO] {line.rstrip()}")
                output_lines.append(line)
        
        process.wait()
        
        result = ''.join(output_lines)
        log_output(f"[NIKTO] Scan completed for {ip}")
        return result if result else generate_mock_nikto_output(ip)
        
    except FileNotFoundError:
        log_output("[NIKTO] ERROR: Nikto not installed!")
        log_output("[NIKTO] Using mock data for demonstration")
        return generate_mock_nikto_output(ip)
    except Exception as e:
        log_output(f"[NIKTO] ERROR: {str(e)}")
        return generate_mock_nikto_output(ip)

def generate_mock_nmap_output(ip):
    """Generate mock nmap output for demonstration"""
    return f"""
Starting Nmap 7.80 ( https://nmap.org )
Nmap scan report for {ip}
Host is up (0.0010s latency).

PORT     STATE SERVICE    VERSION
22/tcp   open  ssh        OpenSSH 8.2p1 Ubuntu 4ubuntu0.5 (Ubuntu Linux; protocol 2.0)
80/tcp   open  http       Apache httpd 2.4.41 ((Ubuntu))
|_http-server-header: Apache/2.4.41 (Ubuntu)
443/tcp  open  ssl/http   nginx 1.18.0 (Ubuntu)
|_http-server-header: nginx/1.18.0 (Ubuntu)
3306/tcp open  mysql      MySQL 5.7.30-0ubuntu0.18.04.1

Service Info: OS: Linux; CPE: cpe:/o:linux:linux_kernel

Host script results:
| ssl-ccs-injection: 
|   VULNERABLE:
|   SSL/TLS MITM vulnerability (CCS Injection)
|     State: VULNERABLE
|     Risk factor: High
|       OpenSSL before 0.9.8za, 1.0.0 before 1.0.0m, and 1.0.1 before 1.0.1h
|       does not properly restrict processing of ChangeCipherSpec messages,
|       which allows man-in-the-middle attackers to trigger use of a zero
|       length master key in certain OpenSSL-to-OpenSSL communications.
|     References:
|       https://cve.mitre.org/cgi-bin/cvename.cgi?name=CVE-2014-0224

OS detection performed.

Nmap done: 1 IP address (1 host up) scanned in 25.42 seconds
"""

def generate_mock_nikto_output(ip):
    """Generate mock nikto output for demonstration"""
    return f"""
- Nikto v2.1.6
---------------------------------------------------------------------------
+ Target IP:          {ip}
+ Target Hostname:    host-{ip.split('.')[-1]}.example.com
+ Target Port:        80
+ Start Time:         {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
---------------------------------------------------------------------------
+ Server: Apache/2.4.41 (Ubuntu)
+ The anti-clickjacking X-Frame-Options header is not present.
+ The X-XSS-Protection header is not defined.
+ The X-Content-Type-Options header is not set.
+ No CGI Directories found (use '-C all' to force check all possible dirs)
+ Apache/2.4.41 appears to be outdated (current is at least Apache/2.4.54).
+ Allowed HTTP Methods: GET, POST, OPTIONS, HEAD 
+ OSVDB-3268: /config/: Directory indexing found.
+ OSVDB-3092: /admin/: This might be interesting...
+ OSVDB-3233: /icons/README: Apache default file found.
+ 7915 requests: 0 error(s) and 8 item(s) reported on remote host
+ End Time:           {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} (45 seconds)
"""

def parse_nmap_output(nmap_output):
    """Parse nmap output to extract useful information"""
    data = {
        'hostname': 'Unknown',
        'os': 'Unknown',
        'ports': [],
        'vulnerabilities': []
    }
    
    log_output("[PARSER] Parsing Nmap output...")
    
    # Extract hostname
    hostname_match = re.search(r'Nmap scan report for (.+?)(?:\s|$)', nmap_output)
    if hostname_match:
        data['hostname'] = hostname_match.group(1).strip()
        log_output(f"[PARSER] Found hostname: {data['hostname']}")
    
    # Extract OS - try multiple patterns
    os_patterns = [
        r'OS details:\s*(.+?)(?:\n|$)',
        r'Running:\s*(.+?)(?:\n|$)',
        r'OS:\s*(.+?)(?:;|\n|$)',
        r'Aggressive OS guesses:\s*(.+?)(?:\(|,|\n)',
    ]
    for pattern in os_patterns:
        os_match = re.search(pattern, nmap_output, re.MULTILINE)
        if os_match:
            data['os'] = os_match.group(1).strip()
            log_output(f"[PARSER] Found OS: {data['os']}")
            break
    
    # Extract ports and services - improved pattern
    log_output("[PARSER] Extracting open ports...")
    port_pattern = r'(\d+)/(tcp|udp)\s+(open|filtered)\s+(\S+)\s*(.+?)(?=\n\d+/|$)'
    port_matches = re.finditer(port_pattern, nmap_output, re.MULTILINE)
    
    for match in port_matches:
        port_info = {
            'port': match.group(1),
            'service': match.group(4),
            'version': match.group(5).strip() if match.group(5) else 'Unknown version',
            'state': match.group(3)
        }
        data['ports'].append(port_info)
        log_output(f"[PARSER] Found open port: {port_info['port']}/{port_info['service']}")
    
    # Extract CVE vulnerabilities
    log_output("[PARSER] Searching for CVE vulnerabilities...")
    cve_pattern = r'(CVE-\d{4}-\d+)'
    cves = set(re.findall(cve_pattern, nmap_output))
    for cve in cves:
        log_output(f"[PARSER] Found CVE: {cve}")
        data['vulnerabilities'].append({
            'name': cve,
            'description': f'Vulnerability {cve} detected',
            'severity': 'High',
            'source': 'Nmap'
        })
    
    # Extract script vulnerabilities - improved detection
    log_output("[PARSER] Searching for script vulnerabilities...")
    vuln_patterns = [
        (r'\|\s+VULNERABLE:\s*\n\|\s+(.+?)(?:\n\|(?!\s+)|$)', 'High'),
        (r'ssl-cert:.+?VULNERABLE', 'Medium'),
        (r'ssl-poodle:.+?VULNERABLE', 'High'),
        (r'ssl-dh-params:.+?WEAK', 'Medium'),
        (r'http-csrf:.+?Vulnerable', 'Medium'),
        (r'http-vuln.+?VULNERABLE', 'High'),
    ]
    
    for pattern, severity in vuln_patterns:
        matches = re.finditer(pattern, nmap_output, re.MULTILINE | re.DOTALL)
        for match in matches:
            vuln_desc = match.group(0).strip()[:200]  # Limit length
            # Extract vulnerability name if present
            name_match = re.search(r'(\w+(?:-\w+)*)', vuln_desc)
            vuln_name = name_match.group(1) if name_match else 'Security Issue'
            
            log_output(f"[PARSER] Found vulnerability: {vuln_name}")
            data['vulnerabilities'].append({
                'name': vuln_name,
                'description': vuln_desc.replace('|', '').replace('\n', ' ').strip(),
                'severity': severity,
                'source': 'Nmap Script'
            })
    
    log_output(f"[PARSER] Parsing complete: {len(data['ports'])} ports, {len(data['vulnerabilities'])} vulnerabilities")
    return data

def parse_nikto_output(nikto_output):
    """Parse nikto output to extract vulnerabilities"""
    vulnerabilities = []
    
    log_output("[PARSER] Parsing Nikto output...")
    
    # Extract each finding line
    lines = nikto_output.split('\n')
    for line in lines:
        line = line.strip()
        
        # Skip header lines and empty lines
        if not line or line.startswith('-') or line.startswith('+'):
            # Check if it's an actual finding (starts with + but has content)
            if line.startswith('+ ') and len(line) > 2:
                finding = line[2:].strip()
                
                # Skip metadata lines
                if any(skip in finding.lower() for skip in ['target ip:', 'target hostname:', 
                                                             'target port:', 'start time:', 
                                                             'end time:', 'server:', 'requests:']):
                    continue
                
                # Determine severity based on keywords
                severity = 'Low'
                if any(word in finding.lower() for word in ['vulnerability', 'exploit', 'injection', 
                                                              'authentication', 'bypass', 'remote code']):
                    severity = 'High'
                elif any(word in finding.lower() for word in ['outdated', 'deprecated', 'disclosure',
                                                                'header', 'misconfiguration']):
                    severity = 'Medium'
                
                log_output(f"[PARSER] Found Nikto issue: {finding[:100]}")
                vulnerabilities.append({
                    'source': 'Nikto',
                    'name': 'Web Vulnerability',
                    'description': finding,
                    'severity': severity
                })
    
    log_output(f"[PARSER] Nikto parsing complete: {len(vulnerabilities)} issues found")
    return vulnerabilities

def get_remediation_steps(vulnerability):
    """Get remediation steps based on vulnerability type"""
    remediation_db = {
        'ssl-ccs-injection': {
            'steps': [
                'Update OpenSSL to the latest stable version',
                'Disable SSLv3 and use only TLS 1.2 or higher',
                'Review and update SSL/TLS configuration',
                'Implement Perfect Forward Secrecy (PFS)'
            ],
            'commands': [
                'sudo apt update && sudo apt upgrade openssl',
                'Edit /etc/ssl/openssl.cnf to disable SSLv3',
                'sudo systemctl restart apache2',
                'Test with: nmap --script ssl-enum-ciphers -p 443 <target>'
            ]
        },
        'outdated_apache': {
            'steps': [
                'Update Apache to the latest stable version',
                'Enable automatic security updates',
                'Review server configuration for security best practices',
                'Implement security headers'
            ],
            'commands': [
                'sudo apt update && sudo apt upgrade apache2',
                'sudo apt install unattended-upgrades',
                'Add security headers to /etc/apache2/conf-available/security.conf',
                'sudo systemctl restart apache2'
            ]
        },
        'missing_headers': {
            'steps': [
                'Configure X-Frame-Options header to prevent clickjacking',
                'Enable X-XSS-Protection header',
                'Set X-Content-Type-Options header',
                'Implement Content Security Policy (CSP)'
            ],
            'commands': [
                'Add to Apache config: Header set X-Frame-Options "SAMEORIGIN"',
                'Add: Header set X-XSS-Protection "1; mode=block"',
                'Add: Header set X-Content-Type-Options "nosniff"',
                'sudo systemctl reload apache2'
            ]
        },
        'directory_indexing': {
            'steps': [
                'Disable directory indexing in web server configuration',
                'Create index files for all directories',
                'Review file permissions',
                'Implement access controls'
            ],
            'commands': [
                'Edit httpd.conf or apache2.conf: Options -Indexes',
                'Create index.html files in all directories',
                'sudo chmod 750 /var/www/html/*',
                'sudo systemctl restart apache2'
            ]
        },
        'default': {
            'steps': [
                'Review the security advisory for the specific vulnerability',
                'Apply vendor-recommended patches immediately',
                'Test the fix in a staging environment',
                'Monitor for similar vulnerabilities'
            ],
            'commands': [
                'Check vendor security bulletins',
                'sudo apt update && sudo apt upgrade',
                'Review system logs for exploitation attempts',
                'Implement monitoring and alerting'
            ]
        }
    }
    
    vuln_desc = vulnerability.get('description', '').lower()
    
    if 'ssl' in vuln_desc or 'tls' in vuln_desc:
        return remediation_db['ssl-ccs-injection']
    elif 'apache' in vuln_desc and 'outdated' in vuln_desc:
        return remediation_db['outdated_apache']
    elif 'x-frame-options' in vuln_desc or 'x-xss-protection' in vuln_desc or 'header' in vuln_desc:
        return remediation_db['missing_headers']
    elif 'directory indexing' in vuln_desc or 'directory listing' in vuln_desc:
        return remediation_db['directory_indexing']
    else:
        return remediation_db['default']

def create_excel_report(scan_results):
    """Create a professionally formatted Excel report"""
    wb = Workbook()
    
    # Remove default sheet
    wb.remove(wb.active)
    
    # Create Summary sheet
    summary_sheet = wb.create_sheet('Summary')
    create_summary_sheet(summary_sheet, scan_results)
    
    # Create Detailed Results sheet
    details_sheet = wb.create_sheet('Detailed Results')
    create_details_sheet(details_sheet, scan_results)
    
    # Create Vulnerabilities sheet
    vuln_sheet = wb.create_sheet('Vulnerabilities')
    create_vulnerabilities_sheet(vuln_sheet, scan_results)
    
    # Create Remediation sheet
    remediation_sheet = wb.create_sheet('Remediation Steps')
    create_remediation_sheet(remediation_sheet, scan_results)
    
    # Save the workbook
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f'security_scan_report_{timestamp}.xlsx'
    filepath = os.path.join(REPORTS_DIR, filename)
    wb.save(filepath)
    
    return filepath

def create_summary_sheet(sheet, scan_results):
    """Create summary sheet with professional formatting"""
    # Define styles
    title_font = Font(name='Arial', size=20, bold=True, color='1F4E78')
    header_font = Font(name='Arial', size=11, bold=True, color='FFFFFF')
    header_fill = PatternFill(start_color='366092', end_color='366092', fill_type='solid')
    label_font = Font(name='Arial', size=10, bold=True)
    border_thin = Border(
        left=Side(style='thin', color='CCCCCC'),
        right=Side(style='thin', color='CCCCCC'),
        top=Side(style='thin', color='CCCCCC'),
        bottom=Side(style='thin', color='CCCCCC')
    )
    
    # Title with merge
    sheet['A1'] = 'Security Scan Report'
    sheet['A1'].font = title_font
    sheet['A1'].alignment = Alignment(horizontal='left', vertical='center')
    sheet.merge_cells('A1:F1')
    sheet.row_dimensions[1].height = 30
    
    # Subtitle
    sheet['A2'] = 'Comprehensive Network Security Assessment'
    sheet['A2'].font = Font(name='Arial', size=10, italic=True, color='666666')
    sheet.merge_cells('A2:F2')
    
    # Report metadata section
    sheet['A4'] = 'Report Information'
    sheet['A4'].font = Font(name='Arial', size=12, bold=True, color='1F4E78')
    
    # Metadata with better formatting
    metadata = [
        ('Scan Date:', datetime.now().strftime('%Y-%m-%d %H:%M:%S')),
        ('Total Targets Scanned:', len(scan_results)),
        ('Total Vulnerabilities Found:', sum(len(result.get('vulnerabilities', [])) for result in scan_results)),
        ('Report Generated By:', 'NetSec Scanner v1.0')
    ]
    
    row = 5
    for label, value in metadata:
        sheet[f'A{row}'] = label
        sheet[f'A{row}'].font = label_font
        sheet[f'B{row}'] = value
        sheet[f'B{row}'].alignment = Alignment(horizontal='left')
        row += 1
    
    # Summary table header
    sheet[f'A{row+1}'] = 'Scan Results Summary'
    sheet[f'A{row+1}'].font = Font(name='Arial', size=12, bold=True, color='1F4E78')
    
    # Table headers with better styling
    headers = ['IP Address', 'Hostname', 'Operating System', 'Open Ports', 'Vulnerabilities', 'Risk Level']
    header_row = row + 3
    
    for col, header in enumerate(headers, start=1):
        cell = sheet.cell(row=header_row, column=col)
        cell.value = header
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        cell.border = border_thin
    
    sheet.row_dimensions[header_row].height = 30
    
    # Summary data with borders and alternating colors
    data_row = header_row + 1
    for idx, result in enumerate(scan_results):
        # Alternating row colors
        if idx % 2 == 0:
            row_fill = PatternFill(start_color='F2F2F2', end_color='F2F2F2', fill_type='solid')
        else:
            row_fill = PatternFill(start_color='FFFFFF', end_color='FFFFFF', fill_type='solid')
        
        # IP Address
        cell = sheet.cell(row=data_row, column=1)
        cell.value = result['ip']
        cell.border = border_thin
        cell.fill = row_fill
        cell.font = Font(name='Courier New', size=10)
        
        # Hostname
        cell = sheet.cell(row=data_row, column=2)
        cell.value = result.get('hostname', 'Unknown')
        cell.border = border_thin
        cell.fill = row_fill
        cell.alignment = Alignment(wrap_text=True)
        
        # OS
        cell = sheet.cell(row=data_row, column=3)
        cell.value = result.get('os', 'Unknown')
        cell.border = border_thin
        cell.fill = row_fill
        cell.alignment = Alignment(wrap_text=True)
        
        # Open Ports
        cell = sheet.cell(row=data_row, column=4)
        cell.value = len(result.get('ports', []))
        cell.border = border_thin
        cell.fill = row_fill
        cell.alignment = Alignment(horizontal='center')
        
        # Vulnerabilities
        vuln_count = len(result.get('vulnerabilities', []))
        cell = sheet.cell(row=data_row, column=5)
        cell.value = vuln_count
        cell.border = border_thin
        cell.fill = row_fill
        cell.alignment = Alignment(horizontal='center')
        
        # Risk level with color coding
        risk_cell = sheet.cell(row=data_row, column=6)
        risk_cell.border = border_thin
        risk_cell.alignment = Alignment(horizontal='center')
        risk_cell.font = Font(name='Arial', size=10, bold=True)
        
        if vuln_count == 0:
            risk_cell.value = 'Low'
            risk_cell.fill = PatternFill(start_color='C6EFCE', end_color='C6EFCE', fill_type='solid')
            risk_cell.font = Font(name='Arial', size=10, bold=True, color='006100')
        elif vuln_count <= 3:
            risk_cell.value = 'Medium'
            risk_cell.fill = PatternFill(start_color='FFEB9C', end_color='FFEB9C', fill_type='solid')
            risk_cell.font = Font(name='Arial', size=10, bold=True, color='9C6500')
        else:
            risk_cell.value = 'High'
            risk_cell.fill = PatternFill(start_color='FFC7CE', end_color='FFC7CE', fill_type='solid')
            risk_cell.font = Font(name='Arial', size=10, bold=True, color='9C0006')
        
        data_row += 1
    
    # Adjust column widths
    column_widths = [18, 30, 35, 12, 15, 12]
    for i, width in enumerate(column_widths, start=1):
        sheet.column_dimensions[get_column_letter(i)].width = width
    
    # Freeze panes
    sheet.freeze_panes = f'A{header_row + 1}'

def create_details_sheet(sheet, scan_results):
    """Create detailed results sheet with professional formatting"""
    header_font = Font(name='Arial', size=11, bold=True, color='FFFFFF')
    header_fill = PatternFill(start_color='366092', end_color='366092', fill_type='solid')
    border_thin = Border(
        left=Side(style='thin', color='CCCCCC'),
        right=Side(style='thin', color='CCCCCC'),
        top=Side(style='thin', color='CCCCCC'),
        bottom=Side(style='thin', color='CCCCCC')
    )
    
    # Title
    sheet['A1'] = 'Detailed Port and Service Information'
    sheet['A1'].font = Font(name='Arial', size=14, bold=True, color='1F4E78')
    sheet.merge_cells('A1:E1')
    sheet.row_dimensions[1].height = 25
    
    # Headers
    headers = ['IP Address', 'Port', 'Service', 'Version', 'State']
    for col, header in enumerate(headers, start=1):
        cell = sheet.cell(row=3, column=col)
        cell.value = header
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center', vertical='center')
        cell.border = border_thin
    
    sheet.row_dimensions[3].height = 25
    
    # Data rows
    row = 4
    for result in scan_results:
        ip = result['ip']
        ports = result.get('ports', [])
        
        if not ports:
            # Show message if no ports found
            cell = sheet.cell(row=row, column=1)
            cell.value = ip
            cell.border = border_thin
            cell.font = Font(name='Courier New', size=10)
            
            cell = sheet.cell(row=row, column=2)
            cell.value = 'No open ports detected'
            cell.border = border_thin
            sheet.merge_cells(f'B{row}:E{row}')
            cell.alignment = Alignment(horizontal='center')
            cell.font = Font(name='Arial', size=10, italic=True, color='999999')
            row += 1
        else:
            for idx, port in enumerate(ports):
                # Alternating colors
                if idx % 2 == 0:
                    row_fill = PatternFill(start_color='F2F2F2', end_color='F2F2F2', fill_type='solid')
                else:
                    row_fill = PatternFill(start_color='FFFFFF', end_color='FFFFFF', fill_type='solid')
                
                # IP Address
                cell = sheet.cell(row=row, column=1)
                cell.value = ip
                cell.border = border_thin
                cell.fill = row_fill
                cell.font = Font(name='Courier New', size=10)
                
                # Port
                cell = sheet.cell(row=row, column=2)
                cell.value = int(port['port'])
                cell.border = border_thin
                cell.fill = row_fill
                cell.alignment = Alignment(horizontal='center')
                cell.font = Font(name='Arial', size=10, bold=True)
                
                # Service
                cell = sheet.cell(row=row, column=3)
                cell.value = port['service']
                cell.border = border_thin
                cell.fill = row_fill
                cell.font = Font(name='Arial', size=10)
                
                # Version
                cell = sheet.cell(row=row, column=4)
                cell.value = port['version']
                cell.border = border_thin
                cell.fill = row_fill
                cell.alignment = Alignment(wrap_text=True)
                
                # State
                cell = sheet.cell(row=row, column=5)
                cell.value = port.get('state', 'Open')
                cell.border = border_thin
                cell.fill = PatternFill(start_color='C6EFCE', end_color='C6EFCE', fill_type='solid')
                cell.font = Font(name='Arial', size=10, bold=True, color='006100')
                cell.alignment = Alignment(horizontal='center')
                
                row += 1
    
    # Adjust column widths
    column_widths = [18, 10, 18, 45, 12]
    for i, width in enumerate(column_widths, start=1):
        sheet.column_dimensions[get_column_letter(i)].width = width
    
    # Freeze panes
    sheet.freeze_panes = 'A4'

def create_vulnerabilities_sheet(sheet, scan_results):
    """Create vulnerabilities sheet with professional formatting"""
    header_font = Font(name='Arial', size=11, bold=True, color='FFFFFF')
    header_fill = PatternFill(start_color='C00000', end_color='C00000', fill_type='solid')
    border_thin = Border(
        left=Side(style='thin', color='CCCCCC'),
        right=Side(style='thin', color='CCCCCC'),
        top=Side(style='thin', color='CCCCCC'),
        bottom=Side(style='thin', color='CCCCCC')
    )
    
    # Title
    sheet['A1'] = 'Detected Vulnerabilities'
    sheet['A1'].font = Font(name='Arial', size=14, bold=True, color='C00000')
    sheet.merge_cells('A1:E1')
    sheet.row_dimensions[1].height = 25
    
    # Headers
    headers = ['IP Address', 'Vulnerability ID/Name', 'Severity', 'Source', 'Description']
    for col, header in enumerate(headers, start=1):
        cell = sheet.cell(row=3, column=col)
        cell.value = header
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        cell.border = border_thin
    
    sheet.row_dimensions[3].height = 30
    
    # Data rows
    row = 4
    total_high = 0
    total_medium = 0
    total_low = 0
    
    for result in scan_results:
        ip = result['ip']
        vulnerabilities = result.get('vulnerabilities', [])
        
        if not vulnerabilities:
            # Show message if no vulnerabilities
            cell = sheet.cell(row=row, column=1)
            cell.value = ip
            cell.border = border_thin
            cell.font = Font(name='Courier New', size=10)
            
            cell = sheet.cell(row=row, column=2)
            cell.value = 'No vulnerabilities detected'
            cell.border = border_thin
            sheet.merge_cells(f'B{row}:E{row}')
            cell.alignment = Alignment(horizontal='center')
            cell.fill = PatternFill(start_color='C6EFCE', end_color='C6EFCE', fill_type='solid')
            cell.font = Font(name='Arial', size=10, bold=True, color='006100')
            row += 1
        else:
            for vuln in vulnerabilities:
                # IP Address
                cell = sheet.cell(row=row, column=1)
                cell.value = ip
                cell.border = border_thin
                cell.font = Font(name='Courier New', size=10)
                
                # Vulnerability Name
                cell = sheet.cell(row=row, column=2)
                cell.value = vuln.get('name', 'Unknown')
                cell.border = border_thin
                cell.font = Font(name='Arial', size=10, bold=True)
                cell.alignment = Alignment(wrap_text=True)
                
                # Severity with color coding
                severity_cell = sheet.cell(row=row, column=3)
                severity = vuln.get('severity', 'Medium')
                severity_cell.value = severity
                severity_cell.border = border_thin
                severity_cell.alignment = Alignment(horizontal='center')
                severity_cell.font = Font(name='Arial', size=10, bold=True)
                
                if severity == 'High':
                    severity_cell.fill = PatternFill(start_color='FFC7CE', end_color='FFC7CE', fill_type='solid')
                    severity_cell.font = Font(name='Arial', size=10, bold=True, color='9C0006')
                    total_high += 1
                elif severity == 'Medium':
                    severity_cell.fill = PatternFill(start_color='FFEB9C', end_color='FFEB9C', fill_type='solid')
                    severity_cell.font = Font(name='Arial', size=10, bold=True, color='9C6500')
                    total_medium += 1
                else:
                    severity_cell.fill = PatternFill(start_color='C6EFCE', end_color='C6EFCE', fill_type='solid')
                    severity_cell.font = Font(name='Arial', size=10, bold=True, color='006100')
                    total_low += 1
                
                # Source
                cell = sheet.cell(row=row, column=4)
                cell.value = vuln.get('source', 'Nmap')
                cell.border = border_thin
                cell.alignment = Alignment(horizontal='center')
                
                # Description
                cell = sheet.cell(row=row, column=5)
                cell.value = vuln.get('description', '')
                cell.border = border_thin
                cell.alignment = Alignment(wrap_text=True, vertical='top')
                
                sheet.row_dimensions[row].height = max(30, len(vuln.get('description', '')) // 3)
                row += 1
    
    # Add summary statistics at the bottom
    row += 2
    sheet[f'A{row}'] = 'Vulnerability Summary'
    sheet[f'A{row}'].font = Font(name='Arial', size=12, bold=True)
    
    row += 1
    summary_data = [
        ('High Severity:', total_high, 'FFC7CE', '9C0006'),
        ('Medium Severity:', total_medium, 'FFEB9C', '9C6500'),
        ('Low Severity:', total_low, 'C6EFCE', '006100'),
        ('Total Vulnerabilities:', total_high + total_medium + total_low, 'E7E6E6', '000000')
    ]
    
    for label, count, bg_color, text_color in summary_data:
        sheet[f'A{row}'] = label
        sheet[f'A{row}'].font = Font(name='Arial', size=10, bold=True)
        sheet[f'B{row}'] = count
        sheet[f'B{row}'].font = Font(name='Arial', size=10, bold=True, color=text_color)
        sheet[f'B{row}'].fill = PatternFill(start_color=bg_color, end_color=bg_color, fill_type='solid')
        sheet[f'B{row}'].alignment = Alignment(horizontal='center')
        row += 1
    
    # Adjust column widths
    column_widths = [18, 30, 12, 12, 70]
    for i, width in enumerate(column_widths, start=1):
        sheet.column_dimensions[get_column_letter(i)].width = width
    
    # Freeze panes
    sheet.freeze_panes = 'A4'

def create_remediation_sheet(sheet, scan_results):
    """Create remediation steps sheet with professional formatting"""
    header_font = Font(name='Arial', size=11, bold=True, color='FFFFFF')
    header_fill = PatternFill(start_color='70AD47', end_color='70AD47', fill_type='solid')
    border_thin = Border(
        left=Side(style='thin', color='CCCCCC'),
        right=Side(style='thin', color='CCCCCC'),
        top=Side(style='thin', color='CCCCCC'),
        bottom=Side(style='thin', color='CCCCCC')
    )
    
    # Title
    sheet['A1'] = 'Remediation Steps and Resolution Commands'
    sheet['A1'].font = Font(name='Arial', size=14, bold=True, color='70AD47')
    sheet.merge_cells('A1:D1')
    sheet.row_dimensions[1].height = 25
    
    # Subtitle
    sheet['A2'] = 'Follow these steps to remediate identified vulnerabilities'
    sheet['A2'].font = Font(name='Arial', size=10, italic=True, color='666666')
    sheet.merge_cells('A2:D2')
    
    # Headers
    headers = ['IP Address', 'Vulnerability', 'Remediation Step', 'Command/Action']
    for col, header in enumerate(headers, start=1):
        cell = sheet.cell(row=4, column=col)
        cell.value = header
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        cell.border = border_thin
    
    sheet.row_dimensions[4].height = 30
    
    # Data rows
    row = 5
    for result in scan_results:
        ip = result['ip']
        for vuln in result.get('vulnerabilities', []):
            remediation = get_remediation_steps(vuln)
            
            max_steps = max(len(remediation['steps']), len(remediation['commands']))
            
            for i in range(max_steps):
                # Background color for grouping
                if i == 0:
                    row_fill = PatternFill(start_color='E2EFDA', end_color='E2EFDA', fill_type='solid')
                else:
                    row_fill = PatternFill(start_color='F8FFF8', end_color='F8FFF8', fill_type='solid')
                
                # IP Address (only show on first row of each vulnerability)
                cell = sheet.cell(row=row, column=1)
                if i == 0:
                    cell.value = ip
                    cell.font = Font(name='Courier New', size=10, bold=True)
                cell.border = border_thin
                cell.fill = row_fill
                
                # Vulnerability (only show on first row)
                cell = sheet.cell(row=row, column=2)
                if i == 0:
                    vuln_name = vuln.get('name', vuln.get('description', 'Unknown'))
                    cell.value = vuln_name
                    cell.font = Font(name='Arial', size=10, bold=True)
                cell.border = border_thin
                cell.fill = row_fill
                cell.alignment = Alignment(wrap_text=True, vertical='top')
                
                # Remediation Step
                cell = sheet.cell(row=row, column=3)
                if i < len(remediation['steps']):
                    cell.value = f"{i+1}. {remediation['steps'][i]}"
                    cell.font = Font(name='Arial', size=10)
                cell.border = border_thin
                cell.fill = row_fill
                cell.alignment = Alignment(wrap_text=True, vertical='top')
                
                # Command
                cell = sheet.cell(row=row, column=4)
                if i < len(remediation['commands']):
                    cell.value = remediation['commands'][i]
                    cell.font = Font(name='Courier New', size=9)
                    cell.fill = PatternFill(start_color='F2F2F2', end_color='F2F2F2', fill_type='solid')
                cell.border = border_thin
                cell.alignment = Alignment(wrap_text=True, vertical='top')
                
                sheet.row_dimensions[row].height = 40
                row += 1
            
            # Add spacing between vulnerabilities
            row += 1
    
    # Add important notes at the bottom
    row += 1
    sheet[f'A{row}'] = 'Important Notes:'
    sheet[f'A{row}'].font = Font(name='Arial', size=12, bold=True, color='C00000')
    
    notes = [
        'Always test remediation steps in a staging environment before applying to production systems',
        'Backup all configurations before making changes',
        'Verify that changes do not break existing functionality',
        'Document all changes made during remediation',
        'Re-scan after applying fixes to verify vulnerabilities are resolved'
    ]
    
    row += 1
    for note in notes:
        sheet[f'A{row}'] = f'• {note}'
        sheet[f'A{row}'].font = Font(name='Arial', size=9, italic=True)
        sheet.merge_cells(f'A{row}:D{row}')
        sheet[f'A{row}'].alignment = Alignment(wrap_text=True)
        row += 1
    
    # Adjust column widths
    column_widths = [18, 28, 50, 55]
    for i, width in enumerate(column_widths, start=1):
        sheet.column_dimensions[get_column_letter(i)].width = width
    
    # Freeze panes
    sheet.freeze_panes = 'A5'

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/scan', methods=['POST'])
def scan():
    data = request.json
    ips = data.get('ips', [])
    
    if not ips:
        return jsonify({'error': 'No IP addresses provided'}), 400
    
    log_output("="*60)
    log_output("SECURITY SCAN INITIATED")
    log_output("="*60)
    log_output(f"Target IPs: {', '.join(ips)}")
    log_output(f"Scan started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    log_output("="*60)
    
    results = []
    
    for idx, ip in enumerate(ips, 1):
        log_output(f"\n{'='*60}")
        log_output(f"SCANNING TARGET {idx}/{len(ips)}: {ip}")
        log_output(f"{'='*60}\n")
        
        # Run nmap scan
        log_output(f"[STEP 1/3] Running Nmap reconnaissance and port scan...")
        nmap_output = run_nmap_scan(ip)
        nmap_data = parse_nmap_output(nmap_output)
        
        # Run nikto scan
        log_output(f"\n[STEP 2/3] Running Nikto web vulnerability scan...")
        nikto_output = run_nikto_scan(ip)
        nikto_vulns = parse_nikto_output(nikto_output)
        
        log_output(f"\n[STEP 3/3] Generating remediation recommendations...")
        
        # Combine results
        scan_result = {
            'ip': ip,
            'hostname': nmap_data['hostname'],
            'os': nmap_data['os'],
            'ports': nmap_data['ports'],
            'vulnerabilities': nmap_data['vulnerabilities'] + nikto_vulns
        }
        
        # Add remediation steps to each vulnerability
        for vuln in scan_result['vulnerabilities']:
            remediation = get_remediation_steps(vuln)
            vuln['remediation_steps'] = remediation['steps']
            vuln['resolution_commands'] = remediation['commands']
        
        results.append(scan_result)
        
        log_output(f"\n{'='*60}")
        log_output(f"SCAN SUMMARY FOR {ip}:")
        log_output(f"  - Hostname: {scan_result['hostname']}")
        log_output(f"  - OS: {scan_result['os']}")
        log_output(f"  - Open Ports: {len(scan_result['ports'])}")
        log_output(f"  - Vulnerabilities: {len(scan_result['vulnerabilities'])}")
        log_output(f"{'='*60}\n")
    
    log_output("\n" + "="*60)
    log_output("ALL SCANS COMPLETED")
    log_output(f"Total targets scanned: {len(results)}")
    log_output(f"Total vulnerabilities found: {sum(len(r['vulnerabilities']) for r in results)}")
    log_output("="*60)
    
    return jsonify({
        'status': 'success',
        'results': results
    })

@app.route('/generate-report', methods=['POST'])
def generate_report():
    data = request.json
    scan_results = data.get('results', [])
    
    if not scan_results:
        return jsonify({'error': 'No scan results provided'}), 400
    
    try:
        filepath = create_excel_report(scan_results)
        filename = os.path.basename(filepath)
        
        return jsonify({
            'status': 'success',
            'filename': filename
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/download/<filename>')
def download_report(filename):
    filepath = os.path.join(REPORTS_DIR, filename)
    if os.path.exists(filepath):
        return send_file(filepath, as_attachment=True)
    else:
        return jsonify({'error': 'File not found'}), 404

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5004)