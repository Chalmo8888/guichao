$rootStudio=$PSScriptRoot
$workStudio=Join-Path $rootStudio '01_归潮\工作区\公共工具'
$env:TMP=Join-Path $workStudio 'temp'
$env:TEMP=$env:TMP
$env:TMPDIR=$env:TMP
$env:PYTHONDONTWRITEBYTECODE='1'
$env:PYTHONUTF8='1'
$env:PYTHONPATH=Join-Path $workStudio 'packages'
$env:PIP_CACHE_DIR=Join-Path $workStudio 'pip'
$env:CUDA_CACHE_PATH=Join-Path $workStudio 'CUDA'
$env:CUDA_CACHE_DISABLE='1'
$env:BLENDER_USER_RESOURCES=Join-Path $workStudio 'blender'
$env:BLENDER_USER_CONFIG=Join-Path $workStudio 'blender\config'
$env:BLENDER_USER_SCRIPTS=Join-Path $workStudio 'blender\scripts'
$env:BLENDER_USER_DATAFILES=Join-Path $workStudio 'blender\data'
$env:BLENDER_USER_EXTENSIONS=Join-Path $workStudio 'blender\extensions'
$env:APPDATA=Join-Path $workStudio 'roaming'
$env:LOCALAPPDATA=Join-Path $workStudio 'local'
$env:XDG_CACHE_HOME=Join-Path $workStudio 'cache'
$env:NUMBA_CACHE_DIR=Join-Path $workStudio 'numba'
$env:__GL_SHADER_DISK_CACHE='0'
$env:__GL_SHADER_DISK_CACHE_PATH=Join-Path $workStudio 'gl'
$env:OMP_NUM_THREADS='4'
$env:OPENBLAS_NUM_THREADS='2'
$env:OPENCV_FFMPEG_CAPTURE_OPTIONS='threads;3'
foreach($relative in @('01_归潮\镜头','01_归潮\样片','01_归潮\剧照')){
    $projectFolder = Join-Path $rootStudio $relative
    if(!(Test-Path -LiteralPath $projectFolder)){[IO.Directory]::CreateDirectory($projectFolder) | Out-Null}
}
$blender='C:\Program Files\Blender Foundation\Blender 5.2\blender.exe'
foreach($p in @($env:TEMP,$env:PYTHONPATH,$env:BLENDER_USER_CONFIG,$env:APPDATA,$env:LOCALAPPDATA,$env:XDG_CACHE_HOME,$env:__GL_SHADER_DISK_CACHE_PATH)){if(!(Test-Path -LiteralPath $p)){[IO.Directory]::CreateDirectory($p) | Out-Null}}
