param([Parameter(Mandatory=$true)][string]$Blender,[switch]$Execute)
Set-Location $PSScriptRoot
$argsList = @('tools/render_queue.py','--jobs','config/opening_jobs.json','--profile','preview','--blender',$Blender)
if($Execute){$argsList += '--execute'}
& python @argsList
exit $LASTEXITCODE
