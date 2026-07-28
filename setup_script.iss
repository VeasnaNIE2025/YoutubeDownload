; Inno Setup Script សម្រាប់បង្កើត Windows Installer (.exe setup wizard)
; ទាញយក Inno Setup (https://jrsoftware.org/isdl.php) ដើម្បី Build setup.exe នេះ

[Setup]
AppName=YouTube Video Downloader
AppVersion=1.0
DefaultDirName={autopf}\YouTubeDownloader
DefaultGroupName=YouTube Downloader
UninstallDisplayIcon={app}\YouTubeDownloader.exe
Compression=lzma2
SolidCompression=yes
OutputDir=setup_out
OutputBaseFilename=YouTubeDownloader_Setup

[Files]
Source: "dist\YouTubeDownloader.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "README.md"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\YouTube Video Downloader"; Filename: "{app}\YouTubeDownloader.exe"
Name: "{autodesktop}\YouTube Downloader"; Filename: "{app}\YouTubeDownloader.exe"

[Run]
Filename: "{app}\YouTubeDownloader.exe"; Description: "បើកដំណើរការ YouTube Downloader ឥឡូវនេះ"; Flags: postinstall nowait skipifsilent
