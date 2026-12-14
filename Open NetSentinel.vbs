Set shell = CreateObject("WScript.Shell")
Set fileSystem = CreateObject("Scripting.FileSystemObject")
projectFolder = fileSystem.GetParentFolderName(WScript.ScriptFullName)
desktopExecutable = projectFolder & "\NetSentinel.exe"
pythonWindowed = projectFolder & "\.venv\Scripts\pythonw.exe"
applicationFile = projectFolder & "\app.py"

If fileSystem.FileExists(desktopExecutable) Then
    shell.Run """" & desktopExecutable & """", 0, False
ElseIf fileSystem.FileExists(pythonWindowed) Then
    shell.Run """" & pythonWindowed & """ """ & applicationFile & """", 0, False
Else
    MsgBox "NetSentinel is not installed yet. Run Install NetSentinel.bat first.", vbExclamation, "NetSentinel"
End If
