# Launch run_sieve.bat through WMI so it survives the end of the terminal/agent session.
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
$r = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{
    CommandLine      = "cmd.exe /c `"$dir\run_sieve.bat`""
    CurrentDirectory = $dir
}
"ReturnValue=$($r.ReturnValue) PID=$($r.ProcessId)"
