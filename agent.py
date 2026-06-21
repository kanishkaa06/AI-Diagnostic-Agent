from groq import Groq
import os
import subprocess
import json


def run_command(command):
    try:
        result = subprocess.run(command, capture_output=True, text=True, shell=True)
        return result.stdout.strip()
    except TimeoutError:
        print("Command timed out.")
        return None   
    except Exception as e:
        print(f"Error occurred while running command: {e}")
        return None



def get_hostname():
    return run_command("hostname")

def get_os():
    output = run_command('systeminfo | findstr "OS Name"')
    lines = [line.strip() for line in output.splitlines() if "OS Name" in line]
    return lines[0].split(":")[-1].strip() if lines else "unavailable"

def get_network():
    output = run_command('ipconfig | findstr /i "adapter"')
    lines = [line.strip() for line in output.splitlines() if "Wi-Fi" in line]
    return lines[0].replace("adapter", "").replace(":", "").strip() if lines else "unavailable"

def get_Wifi_signal():
    output = run_command("netsh wlan show interfaces | findstr Signal")
    return output.split(":")[-1].strip() if output else "unavailable"

def get_uptime():
    output = run_command('systeminfo | findstr "System Boot Time"')
    lines = [line.strip() for line in output.splitlines() if "System Boot Time" in line]
    return lines[0].split(":", 1)[-1].strip() if lines else "unavailable"

def get_user():
    return run_command("whoami")

def get_recent_errors():
    try:
        output = run_command('powershell "Get-WinEvent -LogName System -MaxEvents 10 | Select-Object -ExpandProperty LevelDisplayName"')
        lines = [line.strip() for line in output.splitlines() if line.strip()]
        return ", ".join(lines[:3]) if lines else "no recent errors"
    except Exception as e:
        return f"error: {e}"

def get_driver_info():
    try:
        output = run_command("wmic path win32_pnpsigneddriver get devicename,driverversion /format:list")
        lines = [line.strip() for line in output.splitlines() if "DeviceName" in line]
        unique = list(dict.fromkeys(lines))
        return "\n".join(unique[:3]) if unique else "unavailable"
    except Exception as e:
        return f"error: {e}"            

def get_cpu():
    output = run_command("wmic cpu get loadpercentage")
    #print("RAW CPU OUTPUT:", repr(output))
    lines = [line.strip() for line in output.splitlines() if line.strip() and line.strip() != "LoadPercentage"]
    return lines[0] + "%" if lines else "unavailable"

def collect_diagnostics():
    print("collecting diagnostics...")    

    report = {"hostname":get_hostname(),
        "os":get_os(), 
        "network":get_network(),
        "wifi_signal":get_Wifi_signal(),
        "uptime":get_uptime(), 
        "user":get_user(), 
        "recent_errors":get_recent_errors(),
        "driver_info":get_driver_info(),
        "cpu":get_cpu()
    }
    return report

def analyse_diagnostics(report):
    client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
    
    prompt = f"""You are an IT support assistant.
Analyse this diagnostic report and in 3-4 lines
tell me what the problem likely is and what to do.

Report: {report}"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "user", "content": prompt}
        ]
    )
    return response.choices[0].message.content

results = collect_diagnostics()
print(json.dumps(results, indent = 2)) 

diagnosis = analyse_diagnostics(results)
print("---AI DIAGNOSIS---")
print(diagnosis)