Option Explicit

Dim shell, fso, folder, batch
Set shell = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")

folder = fso.GetParentFolderName(WScript.ScriptFullName)
batch = fso.BuildPath(folder, "run_windows.bat")

If Not fso.FileExists(batch) Then
    MsgBox "Nie znaleziono pliku run_windows.bat w folderze aplikacji.", vbCritical, "TOMDOM CORE"
    WScript.Quit 1
End If

shell.CurrentDirectory = folder
shell.Run "cmd.exe /k """ & batch & """", 1, False
