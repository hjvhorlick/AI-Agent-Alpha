$WshShell = New-Object -ComObject WScript.Shell
$Shortcut = $WshShell.CreateShortcut('C:\Users\ravit\OneDrive\Desktop\AI Agent Alpha.lnk')
$Shortcut.TargetPath = 'D:\TiTech Prabha Solution\AI Agent Alpha\AI Agent Alpha\AI Agent Alpha-AI---Lite-main\AI Agent Alpha-AI---Lite-main\.venv\Scripts\pythonw.exe'
$Shortcut.Arguments = '"D:\TiTech Prabha Solution\AI Agent Alpha\AI Agent Alpha\AI Agent Alpha-AI---Lite-main\AI Agent Alpha-AI---Lite-main\main.py"'
$Shortcut.WorkingDirectory = 'D:\TiTech Prabha Solution\AI Agent Alpha\AI Agent Alpha\AI Agent Alpha-AI---Lite-main\AI Agent Alpha-AI---Lite-main'
$Shortcut.WindowStyle = 7
$Shortcut.Description = 'Launch AI Agent Alpha'
if ('D:\TiTech Prabha Solution\AI Agent Alpha\AI Agent Alpha\AI Agent Alpha-AI---Lite-main\AI Agent Alpha-AI---Lite-main\assets\Brahma_Lite_Logo.ico') { $Shortcut.IconLocation = 'D:\TiTech Prabha Solution\AI Agent Alpha\AI Agent Alpha\AI Agent Alpha-AI---Lite-main\AI Agent Alpha-AI---Lite-main\assets\Brahma_Lite_Logo.ico,0' }
$Shortcut.Save()