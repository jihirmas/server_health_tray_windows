Dim sh, dir
Set sh = CreateObject("WScript.Shell")
dir = Left(WScript.ScriptFullName, InStrRev(WScript.ScriptFullName, "\") - 1)
sh.CurrentDirectory = dir
sh.Run """" & dir & "\venv\Scripts\pythonw.exe"" """ & dir & "\server_health_tray.py""", 0, False
