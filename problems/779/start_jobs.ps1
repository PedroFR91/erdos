# Starts run_jobs.bat through WMI so the jobs are not children of the current
# terminal/agent session and survive if that session is closed or restarted.
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
$r = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{
    CommandLine      = "cmd.exe /c `"$dir\run_jobs.bat`""
    CurrentDirectory = $dir
}
"ReturnValue=$($r.ReturnValue) PID=$($r.ProcessId)"
